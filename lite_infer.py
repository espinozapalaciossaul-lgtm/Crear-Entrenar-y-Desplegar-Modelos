"""HO-09: inferencia int8 desde cuatro valores originales; usa metadatos compartidos."""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL","2")
import json
from pathlib import Path
import numpy as np
import tensorflow as tf

def infer(values):
    root=Path(__file__).resolve().parent
    meta=json.loads((root/"artifacts/metadata.json").read_text())
    raw=np.array(values,dtype="float32")
    if raw.shape!=(4,) or not np.isfinite(raw).all():
        raise ValueError("Se requieren cuatro números finitos.")
    if np.any(raw < meta["range_min"]) or np.any(raw > meta["range_max"]):
        raise ValueError("Datos fuera del rango del experimento.")
    x=((raw-meta["mean"])/meta["std"])[None].astype("float32")
    model=tf.lite.Interpreter(model_path=str(root/"artifacts/riesgo_int8.tflite"),num_threads=1)
    model.allocate_tensors()
    ii,oo=model.get_input_details()[0],model.get_output_details()[0]
    s,z=ii["quantization"]
    v=np.clip(np.round(x/s+z),-128,127).astype("int8")
    model.set_tensor(ii["index"],v)
    model.invoke()
    s,z=oo["quantization"]
    pred=float((model.get_tensor(oo["index"]).astype("float32").ravel()[0]-z)*s)
    return max(0,pred)

if __name__=="__main__":
    print({"ejemplo_sintetico":[35,12,2,3],"dias_estimados":infer([35,12,2,3])})
