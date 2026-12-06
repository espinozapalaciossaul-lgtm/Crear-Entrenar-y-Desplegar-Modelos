// Exportación con el serializador oficial de TensorFlow.js, sin convertir capas a mano.
const tf = require('@tensorflow/tfjs');
const fs = require('fs');
const path = require('path');
(async () => {
  const transfer = JSON.parse(fs.readFileSync(path.join(__dirname,'artifacts/js_transfer.json')));
  const model = tf.sequential();
  model.add(tf.layers.dense({inputShape:[4],units:12,activation:'relu',name:'oculta'}));
  model.add(tf.layers.dense({units:1,name:'salida'}));
  model.setWeights(transfer.weights.map(w=>tf.tensor(w.values,w.shape,'float32')));
  let saved;
  await model.save(tf.io.withSaveHandler(async artifacts=>{
    saved=artifacts;
    fs.mkdirSync(path.join(__dirname,'web/modelo'),{recursive:true});
    fs.writeFileSync(path.join(__dirname,'web/modelo/weights.bin'),Buffer.from(artifacts.weightData));
    fs.writeFileSync(path.join(__dirname,'web/modelo/model.json'),JSON.stringify({
      format:'layers-model',generatedBy:'TensorFlow.js',
      modelTopology:artifacts.modelTopology,
      weightsManifest:[{paths:['weights.bin'],weights:artifacts.weightSpecs}]
    }));
    return {modelArtifactsInfo:{dateSaved:new Date(),modelTopologyType:'JSON'}};
  }));
  const reload=await tf.loadLayersModel(tf.io.fromMemory(saved));
  const differences=[];
  for(const fixture of transfer.fixtures){
    const result=reload.predict(tf.tensor2d([fixture.input]));
    differences.push(Math.abs((await result.data())[0]-fixture.expected));
    result.dispose();
  }
  const max=Math.max(...differences);
  if(max>1e-4) throw new Error('Falla de equivalencia JS: '+max);
  fs.writeFileSync(path.join(__dirname,'artifacts/paridad_web.json'),
    JSON.stringify({fixtures:differences.length,max_diferencia_dias:max,estado:'APROBADO'},null,2));
  const visual=JSON.parse(fs.readFileSync(path.join(__dirname,'artifacts/image_js_transfer.json')));
  const imageModel=tf.sequential();
  imageModel.add(tf.layers.conv2d({inputShape:[224,224,3],filters:4,kernelSize:3,strides:4,activation:'relu',name:'bordes'}));
  imageModel.add(tf.layers.globalMaxPooling2d({dataFormat:'channelsLast'}));
  imageModel.add(tf.layers.dense({units:2,activation:'softmax',name:'clases'}));
  imageModel.setWeights(visual.weights.map(w=>tf.tensor(w.values,w.shape,'float32')));
  await imageModel.save(tf.io.withSaveHandler(async a=>{
    fs.mkdirSync(path.join(__dirname,'web/visual'),{recursive:true});
    fs.writeFileSync(path.join(__dirname,'web/visual/weights.bin'),Buffer.from(a.weightData));
    fs.writeFileSync(path.join(__dirname,'web/visual/model.json'),JSON.stringify({
      format:'layers-model',generatedBy:'TensorFlow.js',
      modelTopology:a.modelTopology,weightsManifest:[{paths:['weights.bin'],weights:a.weightSpecs}]
    }));
    return {modelArtifactsInfo:{dateSaved:new Date(),modelTopologyType:'JSON'}};
  }));
  console.log('Exportación y recarga TF.js verificadas:',max);
})();
