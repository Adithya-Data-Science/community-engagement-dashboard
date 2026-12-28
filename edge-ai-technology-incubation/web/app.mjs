import {classify} from './inference.mjs';
const $=id=>document.getElementById(id), grid=$('pixel-grid');
let pixels=Array(64).fill(0), buttons=[], drawing=false, paint=16;
function updateCell(i){const gray=Math.round(pixels[i]/16*255);buttons[i].style.background='rgb('+gray+','+gray+','+gray+')';buttons[i].setAttribute('aria-pressed',String(pixels[i]>0));}
function setPixels(v){pixels=v.slice();buttons.forEach((_,i)=>updateCell(i));}
for(let i=0;i<64;i++){const b=document.createElement('button');b.className='pixel';b.type='button';b.setAttribute('aria-label','Row '+(Math.floor(i/8)+1)+' column '+(i%8+1));
 b.addEventListener('pointerdown',e=>{e.preventDefault();drawing=true;paint=pixels[i]>0?0:16;pixels[i]=paint;updateCell(i)});
 b.addEventListener('pointerenter',()=>{if(drawing){pixels[i]=paint;updateCell(i)}});
 b.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();pixels[i]=pixels[i]>0?0:16;updateCell(i)}});
 buttons.push(b);grid.appendChild(b);}
window.addEventListener('pointerup',()=>drawing=false);window.addEventListener('pointercancel',()=>drawing=false);
grid.addEventListener('pointermove',e=>{if(!drawing)return; const b=document.elementFromPoint(e.clientX,e.clientY),i=buttons.indexOf(b);if(i>=0){pixels[i]=paint;updateCell(i)}});
setPixels(pixels);
$('run').disabled=true;
for(let i=0;i<10;i++){const o=document.createElement('option');o.value=String(i);o.textContent=String(i);$('manual').append(o)}
$('manual').addEventListener('change',()=>{$('confirm').disabled=$('manual').value===''});
$('confirm').addEventListener('click',()=>{if($('manual').value!=='')$('confirmed').textContent='Confirmed digit: '+$('manual').value+' (session only)'});

$('clear').addEventListener('click',()=>{setPixels(Array(64).fill(0));$('sample').value='';$('prediction').textContent='—';$('decision').textContent='Ready for input';$('decision').className='status';$('confidence').textContent='Confidence: —';$('probabilities').replaceChildren();$('manual').value='';$('confirm').disabled=true;$('confirmed').textContent=''});
try{
 const [model,examples,metrics]=await Promise.all(['model.json','examples.json','metrics.json'].map(async path=>{const r=await fetch(path);if(!r.ok)throw new Error(path);return r.json()}));
 const selected=metrics.models.at(-1),pct=x=>(100*x).toFixed(1)+'%';
 $('accuracy').textContent=pct(selected.accuracy);$('size').textContent=(selected.json_bytes/1024).toFixed(1)+' KiB';$('shift').textContent=pct(metrics.stress_tests.one_pixel_right_shift_accuracy);
 $('recommendation').textContent=metrics.recommendation+' — independent device validation required.';
 for(const [name,ok] of Object.entries(metrics.gates)){const item=document.createElement('div');item.className=ok?'gate':'gate fail';item.textContent=(ok?'PASS':'NOT MET')+' · '+name.replaceAll('_',' ');$('gates').append(item)}
 examples.forEach((e,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent='Digit '+e.label; $('sample').append(option)});
 $('sample').addEventListener('change',()=>{if($('sample').value!=='')setPixels(examples[Number($('sample').value)].pixels)});
 $('run').disabled=false;$('run').addEventListener('click',()=>{
   const r=classify(pixels,model);$('confirmed').textContent='';$('manual').value=r.accepted?String(r.prediction):'';$('confirm').disabled=$('manual').value==='';$('prediction').textContent=r.prediction??'—';$('decision').textContent=r.reason;$('decision').className='status'+(r.accepted?'':' warn');
   $('confidence').textContent=r.confidence===undefined?'Confidence: —':'Model confidence: '+pct(r.confidence)+' · threshold '+pct(model.threshold);
   $('probabilities').replaceChildren();
   r.probabilities?.forEach((value,i)=>{const row=document.createElement('div');row.className='prob';const label=document.createElement('span');label.textContent=model.classes[i];const bar=document.createElement('div');bar.className='bar';const fill=document.createElement('div');fill.style.width=pct(value);bar.append(fill);const num=document.createElement('span');num.textContent=pct(value);row.append(label,bar,num);$('probabilities').append(row)});
 });
}catch(e){$('decision').textContent='Could not load model files. Serve this folder with python -m http.server.';$('decision').className='status warn'}
