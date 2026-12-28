"""Train, validate, quantize, and evaluate a small offline digit recognizer."""
from __future__ import annotations
import argparse
import csv
import json
import platform
from pathlib import Path
from time import perf_counter_ns
import numpy as np
import sklearn
from sklearn.datasets import load_digits
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
GATES = {"accuracy": .95, "macro_f1": .95, "accepted_accuracy": .98,
         "coverage": .80, "json_bytes": 16000, "python_p95_ms": 10,
         "noise_accuracy": .90, "shift_accuracy": .85, "blank_rejected": True}

def dump(path, obj, pretty=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2 if pretty else None,
                               separators=None if pretty else (',', ':'))+'\n', encoding='utf-8')

def probabilities(x, artifact):
    x = np.atleast_2d(np.asarray(x, dtype=float)) / 16.0
    for i,layer in enumerate(artifact["layers"]):
        w=np.asarray(layer["weights"],dtype=float)
        if artifact["type"] == "int8":
            w *= np.asarray(layer["scales"])[:,None]
        x=x@w.T+np.asarray(layer["bias"])
        if i<len(artifact["layers"])-1: x=np.maximum(x,0)
    z=x-x.max(axis=1,keepdims=True)
    ex=np.exp(z)
    return ex/ex.sum(axis=1,keepdims=True)

def export(model, quantized):
    params=(list(zip([w.T for w in model.coefs_],model.intercepts_))
            if hasattr(model,"coefs_") else [(model.coef_,model.intercept_)])
    obj={"version":1,"type":"int8" if quantized else "float32",
         "classes":model.classes_.astype(int).tolist(),"layers":[]}
    for w,bias in params:
        layer={"bias":bias.astype(np.float32).tolist()}
        if quantized:
            scales=np.maximum(np.max(np.abs(w),axis=1)/127,1e-12)
            layer["scales"]=scales.tolist()
            layer["weights"]=np.rint(w/scales[:,None]).clip(-127,127).astype(np.int8).tolist()
        else:
            layer["weights"]=w.astype(np.float32).tolist()
        obj["layers"].append(layer)
    return obj

def selective(p, y, threshold):
    accept = p.max(axis=1) >= threshold
    return {"coverage": float(accept.mean()),
            "accepted_accuracy": float((p.argmax(axis=1)[accept] == y[accept]).mean()) if accept.any() else None,
            "accepted_n": int(accept.sum())}

def choose_threshold(p, y):
    # Predefined grid; maximize coverage subject to validation acceptance accuracy.
    candidates = [{"threshold": float(t), **selective(p, y, t)} for t in np.arange(.5,.991,.01)]
    good = [c for c in candidates if c["accepted_accuracy"] is not None and c["accepted_accuracy"] >= GATES["accepted_accuracy"] and c["coverage"] >= GATES["coverage"]]
    if good:
        return max(good, key=lambda c: (c["coverage"],-c["threshold"])), True
    # Explicit fallback: no feasible gate, best accuracy above coverage floor.
    eligible = [c for c in candidates if c["coverage"] >= GATES["coverage"]]
    return max(eligible or candidates, key=lambda c:(c["accepted_accuracy"] or 0,c["coverage"])), False

def metrics(p, y):
    pred = p.argmax(axis=1)
    return {"accuracy":float(accuracy_score(y,pred)),
            "balanced_accuracy":float(balanced_accuracy_score(y,pred)),
            "macro_f1":float(f1_score(y,pred,average="macro",zero_division=0))}

def p95_ms(artifact, x):
    # Python reference implementation includes weight reconstruction and softmax, not disk I/O.
    for row in x[:50]: probabilities(row,artifact)
    samples = []
    for _ in range(3):
        for row in x:
            start = perf_counter_ns()
            probabilities(row,artifact)
            samples.append((perf_counter_ns()-start)/1e6)
    return float(np.median(samples)), float(np.percentile(samples,95))

def wilson(k,n,z=1.96):
    p = k/n
    center=(p+z*z/(2*n))/(1+z*z/n)
    half=z*np.sqrt((p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
    return [float(center-half),float(center+half)]

def shift(X, dy=0, dx=0):
    images=np.asarray(X).reshape(-1,8,8)
    out=np.zeros_like(images)
    ys=slice(max(0,dy), min(8,8+dy)); xs=slice(max(0,dx), min(8,8+dx))
    out[:,ys,xs]=images[:,slice(max(0,-dy),min(8,8-dy)),slice(max(0,-dx),min(8,8-dx))]
    return out.reshape(-1,64)

def valid_input(pixels):
    a=np.asarray(pixels,dtype=float)
    return a.shape == (64,) and bool(np.isfinite(a).all()) and bool(((a>=0)&(a<=16)).all()) and bool(a.sum()>0)

def run(root=ROOT):
    X,y = load_digits(return_X_y=True)
    idx=np.arange(len(y))
    train,hold=train_test_split(idx,test_size=.4,random_state=SEED,stratify=y)
    val,test=train_test_split(hold,test_size=.5,random_state=SEED,stratify=y[hold])
    assert len(set(train)&set(val))==0 and len(set(train)&set(test))==0 and len(set(val)&set(test))==0
    # Hyperparameter selection uses validation only; test is reserved for final evaluation.
    tuning=[]
    shifted_val=shift(X[val],dx=1)
    augmentations=[(0,0)]*3+[(0,-1),(0,1),(-1,0),(1,0)]
    tx=np.concatenate([shift(X[train],dy,dx) for dy,dx in augmentations])
    ty=np.tile(y[train],len(augmentations))
    # Compare validation-only candidate scores (70% clean F1, 30% shift accuracy).
    candidates=[]
    for C in [.1,1,3,10]:
        candidates.append(("logistic_C"+str(C), LogisticRegression(C=C,max_iter=3000,random_state=SEED).fit(X[train]/16,y[train])))
        candidates.append(("aug_logistic_C"+str(C), LogisticRegression(C=C,max_iter=3000,random_state=SEED).fit(tx/16,ty)))
    for n in [32,48]:
        candidates.append(("aug_mlp_"+str(n),MLPClassifier(hidden_layer_sizes=(n,),max_iter=300,
            random_state=SEED,tol=1e-4,n_iter_no_change=20).fit(tx/16,ty)))
    for name,model in candidates:
        p=model.predict_proba(X[val]/16)
        clean=float(f1_score(y[val],p.argmax(1),average="macro"))
        shifted=float(accuracy_score(y[val],model.predict(shifted_val/16)))
        tuning.append((.7*clean+.3*shifted,name,model,clean,shifted))
    score,selected_name,lr,_,_=max(tuning,key=lambda row:row[0])
    float_model,int_model=export(lr,False),export(lr,True)
    threshold_info,validation_pass=choose_threshold(probabilities(X[val],int_model),y[val])
    int_model["threshold"]=threshold_info["threshold"]
    float_model["threshold"]=threshold_info["threshold"]
    dump(root/"web/model.json",int_model)
    dump(root/"results/float-model.json",float_model)
    dummy=DummyClassifier(strategy="most_frequent").fit(X[train],y[train])
    baseline=dummy.predict_proba(X[test])
    pf=probabilities(X[test],float_model)
    pq=probabilities(X[test],int_model)
    rows=[]
    for name,p,model,path in [("Majority baseline",baseline,None,None),("Selected float32",pf,float_model,root/"results/float-model.json"),("Selected int8 weights",pq,int_model,root/"web/model.json")]:
        row={"model":name,**metrics(p,y[test]),"json_bytes":path.stat().st_size if path else None}
        if model:
            med,tail=p95_ms(model,X[test])
            row.update({"python_median_ms":med,"python_p95_ms":tail})
            row.update(selective(p,y[test],model["threshold"]))
        rows.append(row)
    rng=np.random.default_rng(SEED)
    noisy=np.clip(X[test]+rng.normal(0,2,X[test].shape),0,16)
    shifted=shift(X[test],dx=1)
    crit=rows[-1]
    stress={"gaussian_noise_sigma_2_accuracy":metrics(probabilities(noisy,int_model),y[test])["accuracy"],
            "one_pixel_right_shift_accuracy":metrics(probabilities(shifted,int_model),y[test])["accuracy"],
            "blank_rejected_by_input_guard":not valid_input(np.zeros(64))}
    gates={k:crit[k]>=GATES[k] for k in ["accuracy","macro_f1","accepted_accuracy","coverage"]}
    gates.update({"json_bytes":crit["json_bytes"]<=GATES["json_bytes"],
                  "python_p95_ms":crit["python_p95_ms"]<=GATES["python_p95_ms"],
                  "noise_accuracy":stress["gaussian_noise_sigma_2_accuracy"]>=GATES["noise_accuracy"],
                  "shift_accuracy":stress["one_pixel_right_shift_accuracy"]>=GATES["shift_accuracy"],
                  "blank_rejected":stress["blank_rejected_by_input_guard"]})
    correct=int((pq.argmax(1)==y[test]).sum())
    cm=confusion_matrix(y[test],pq.argmax(1),labels=range(10)).tolist()
    result={"dataset":"sklearn.datasets.load_digits (UCI Optical Recognition of Handwritten Digits test-set copy)",
            "seed":SEED,"split":{"train":len(train),"validation":len(val),"test":len(test)},
            "validation_tuning":[{"candidate":n,"validation_score":s,"macro_f1":f,"shift_accuracy":sh} for s,n,_,f,sh in tuning],
            "selected_candidate":selected_name,"test_status":"Exploratory rerun: initial test metrics were inspected before deciding to add shift augmentation; new independent device data is required.","threshold_validation":threshold_info,"validation_gate_pass":validation_pass,
            "models":rows,"accuracy_95pct_wilson_interval":wilson(correct,len(test)),
            "stress_tests":stress,"gates":gates,"gate_targets":GATES,
            "recommendation":"advance to restricted device pilot" if all(gates.values()) else "conditional iteration; fix failed gates before device pilot",
            "accuracy_difference_int8_minus_float":float(crit["accuracy"]-rows[1]["accuracy"]),
            "payload_reduction_pct":float(100*(1-crit["json_bytes"]/rows[1]["json_bytes"])),
            "confusion_matrix":cm,
            "environment":{"python":platform.python_version(),"numpy":np.__version__,"sklearn":sklearn.__version__,"platform":platform.platform(),"cpu":platform.machine()}}
    dump(root/"results/metrics.json",result,True)
    with (root/"results/model-comparison.csv").open("w",newline="") as f:
        fields=list(dict.fromkeys(k for row in rows for k in row))
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    with (root/"results/confusion-matrix.csv").open("w",newline="") as f:
        writer=csv.writer(f);writer.writerow(["true/predicted",*range(10)]);writer.writerows([[i,*r] for i,r in enumerate(cm)])
    # Held-out examples demonstrate inference, not a separate validation dataset.
    examples=[]
    for label in range(10):
        i=test[np.flatnonzero(y[test]==label)[0]]
        p=probabilities(X[i],int_model)[0]
        examples.append({"label":int(label),"pixels":X[i].astype(int).tolist(),"expected_prediction":int(p.argmax()),"expected_confidence":float(p.max())})
    dump(root/"web/examples.json",examples)
    dump(root/"web/metrics.json",result)
    print(json.dumps({"models":rows,"stress":stress,"gates":gates,"decision":result["recommendation"]},indent=2))
    return result

if __name__ == "__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--output-root",type=Path,default=ROOT)
    run(ap.parse_args().output_root)
