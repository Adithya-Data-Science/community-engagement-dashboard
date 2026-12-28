/** Pure, dependency-free inference. Inputs are 64 grayscale pixels, 0-16. */
export function validate(pixels) {
  return Array.isArray(pixels) && pixels.length === 64 &&
    pixels.every(x => Number.isFinite(x) && x >= 0 && x <= 16) &&
    pixels.some(x => x > 0);
}
export function classify(pixels, model) {
  if (!validate(pixels)) return {accepted:false, reason:"Draw a digit or choose an example."};
  let a = pixels.map(v => v / 16);
  for (let i=0; i<model.layers.length; i++) {
    const layer = model.layers[i];
    a = layer.weights.map((weights,j) => {
      let z = 0;
      for (let k=0; k<weights.length; k++) z += a[k] * weights[k];
      z = z * (model.type === "int8" ? layer.scales[j] : 1) + layer.bias[j];
      return i < model.layers.length-1 ? Math.max(0,z) : z;
    });
  }
  const mx=Math.max(...a), exp=a.map(v=>Math.exp(v-mx)), total=exp.reduce((s,v)=>s+v,0);
  const probabilities=exp.map(v=>v/total), top=probabilities.indexOf(Math.max(...probabilities));
  const confidence=probabilities[top];
  return {prediction:model.classes[top], confidence, probabilities,accepted:confidence>=model.threshold,
    reason:confidence>=model.threshold?"Meets confidence threshold; user confirmation still required.":"Low confidence; ask user to confirm or enter manually."};
}
