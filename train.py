"""HT-01/02/03: datos sintéticos, regresión, red neuronal, exportaciones y OpenCV.
Ejecutar con Python 3.11. No contiene datos de personas ni métricas municipales.
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import tensorflow as tf
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ART = ROOT / "artifacts"
FEATURES = ["carga_area", "folios", "complejidad", "dias_transcurridos"]

def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")

def make_data(n=1800):
    rng = np.random.default_rng(528)
    # Fecha: punto de observación. Un expediente por fila y sin identificadores personales.
    x = np.column_stack([rng.integers(0, 81, n), rng.integers(1, 51, n),
                         rng.integers(1, 4, n), rng.integers(0, 21, n)]).astype("float32")
    y = np.maximum(.25, 2 + .18*x[:,0] + .1*x[:,1] + 2.3*x[:,2]
                   - .6*x[:,3] + rng.normal(0, 1.4, n)).astype("float32")
    df = pd.DataFrame(x, columns=FEATURES)
    df.insert(0, "id_sintetico", [f"SYN-{i:05d}" for i in range(n)])
    df["fecha_observacion"] = pd.date_range("2023-01-01", periods=n, freq="12h").astype(str)
    df["dias_restantes"] = y
    df["origen"] = "SINTETICO_NO_MUNICIPAL"
    return df

def batches_train(model, x, y, xv, yv, epochs, rate):
    # Entrenamiento con GradientTape: evita crear pools de tf.data en equipos pequeños.
    optimizer = tf.keras.optimizers.Adam(rate)
    rng = np.random.default_rng(528)
    history = {"loss": [], "val_loss": []}
    best, weights, patience = float("inf"), None, 0
    for epoch in range(epochs):
        for ids in np.array_split(rng.permutation(len(x)), max(1, len(x)//64)):
            with tf.GradientTape() as tape:
                pred = tf.squeeze(model(x[ids], training=True), axis=1)
                loss = tf.reduce_mean(tf.square(pred-y[ids]))
            grads = tape.gradient(loss, model.trainable_variables)
            optimizer.apply_gradients(zip(grads, model.trainable_variables))
        train_loss = float(np.mean((model(x).numpy().ravel()-y)**2))
        val_loss = float(np.mean((model(xv).numpy().ravel()-yv)**2))
        history["loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        if val_loss < best-1e-5:
            best, weights, patience = val_loss, model.get_weights(), 0
        else:
            patience += 1
        if patience >= 22:
            break
    model.set_weights(weights)
    return history

def metrics(y, pred):
    return {"MAE_dias": float(mean_absolute_error(y, pred)),
            "RMSE_dias": float(np.sqrt(mean_squared_error(y, pred))),
            "R2": float(r2_score(y, pred))}

class Serving(tf.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    @tf.function(input_signature=[tf.TensorSpec([1, 4], tf.float32, name="entrada")])
    def __call__(self, x):
        return self.model(x)

def export_lite(model, train_x, test_x):
    from tensorflow.python.framework.convert_to_constants import convert_variables_to_constants_v2
    module = Serving(model)
    concrete = module.__call__.get_concrete_function()
    frozen = convert_variables_to_constants_v2(concrete)
    converter = tf.lite.TFLiteConverter.from_concrete_functions([frozen])
    floating = converter.convert()
    (ART/"riesgo_float.tflite").write_bytes(floating)
    converter = tf.lite.TFLiteConverter.from_concrete_functions([frozen])
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = lambda: ([row[None].astype("float32")] for row in train_x[:200])
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8
    quantized = converter.convert()
    (ART/"riesgo_int8.tflite").write_bytes(quantized)
    parity = {}
    for name, contents in [("float", floating), ("int8", quantized)]:
        interpreter = tf.lite.Interpreter(model_content=contents, num_threads=1)
        interpreter.allocate_tensors()
        ii, oo = interpreter.get_input_details()[0], interpreter.get_output_details()[0]
        preds = []
        for row in test_x[:100]:
            v = row[None].astype("float32")
            if ii["dtype"] == np.int8:
                s, z = ii["quantization"]
                v = np.clip(np.round(v/s+z), -128, 127).astype("int8")
            interpreter.set_tensor(ii["index"], v)
            interpreter.invoke()
            out = interpreter.get_tensor(oo["index"]).astype("float32")
            if oo["dtype"] == np.int8:
                s, z = oo["quantization"]
                out = (out-z)*s
            preds.append(float(out.ravel()[0]))
        ref = model(test_x[:100]).numpy().ravel()
        parity[name] = {"bytes": len(contents),
                        "max_diferencia_dias": float(np.max(np.abs(ref-preds))),
                        "MAE_conversion_dias": float(np.mean(np.abs(ref-preds)))}
    tiny = ROOT/"tinyml"
    tiny.mkdir(exist_ok=True)
    values = ", ".join(f"0x{x:02x}" for x in quantized)
    (tiny/"model_data.h").write_text(
        "#pragma once\nalignas(16) const unsigned char g_model[] = {" + values +
        "};\nconst unsigned int g_model_len = sizeof(g_model);\n")
    return parity

def generate_documents():
    """HO-08: captura sintética, métrica de nitidez y binarización; no hace OCR."""
    out = DATA/"imagenes"
    for label in ["legible", "borroso"]:
        (out/label).mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(528)
    results = []
    for i in range(40):
        image = np.full((300, 420, 3), 255, dtype=np.uint8)
        cv2.putText(image, "EXPEDIENTE DE PRUEBA", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, .65, (15,15,15), 2)
        for j in range(6):
            cv2.putText(image, f"Campo {j}: referencia SYN-{i:03d}",
                        (20+int(rng.integers(0,8)), 80+j*28),
                        cv2.FONT_HERSHEY_SIMPLEX, .48, (20,20,20), 1)
        for label, im in [("legible", image), ("borroso", cv2.GaussianBlur(image,(19,19),5))]:
            path = out/label/f"doc_{i:03d}.png"
            cv2.imwrite(str(path), im)
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            binary = cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                           cv2.THRESH_BINARY,31,11)
            if i == 0:
                cv2.imwrite(str(ART/f"documento_{label}_procesado.png"),binary)
            results.append({"imagen":str(path.relative_to(ROOT)), "clase_sintetica":label,
                            "varianza_laplaciano":sharp,
                            "advertencia": "REVISAR" if sharp < 80 else "NITIDEZ_APARENTE"})
    pd.DataFrame(results).to_csv(ART/"calidad_imagen.csv",index=False)
    return {"imagenes_sinteticas":len(results), "umbral_demo":80,
            "nota":"Nitidez no demuestra autenticidad, completitud ni legibilidad semántica."}

def train_image_demo():
    """Clasificador local con el contrato de entrada de @teachablemachine/image.
    No fue entrenado en la interfaz de Teachable Machine. No lo presenta como tal.
    """
    x, y, train_ids, test_ids = [], [], [], []
    for label_id, label in enumerate(["legible", "borroso"]):
        for i, path in enumerate(sorted((DATA/"imagenes"/label).glob("*.png"))):
            image = cv2.cvtColor(cv2.imread(str(path)),cv2.COLOR_BGR2RGB)
            h,w=image.shape[:2]
            # Mismo recorte central cuadrado que la biblioteca TM.
            edge=min(h,w)
            image=image[(h-edge)//2:(h+edge)//2,(w-edge)//2:(w+edge)//2]
            image=cv2.resize(image,(224,224)).astype("float32")/127.5-1
            x.append(image)
            y.append(label_id)
            (train_ids if i < 30 else test_ids).append(len(y)-1)
    x=np.array(x)
    y=np.array(y,dtype="int32")
    model=tf.keras.Sequential([tf.keras.Input((224,224,3)),
                               tf.keras.layers.Conv2D(4,3,strides=4,activation="relu",name="bordes"),
                               tf.keras.layers.GlobalMaxPooling2D(),
                               tf.keras.layers.Dense(2,activation="softmax",name="clases")])
    optimizer=tf.keras.optimizers.Adam(.01)
    for epoch in range(70):
        for ids in np.array_split(np.array(train_ids),4):
            with tf.GradientTape() as tape:
                pred=model(x[ids],training=True)
                loss=tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(y[ids],pred))
            optimizer.apply_gradients(zip(tape.gradient(loss,model.trainable_variables),model.trainable_variables))
    pred=model(x[test_ids]).numpy()
    score=float(np.mean(np.argmax(pred,axis=1)==y[test_ids]))
    model.save(ART/"clasificador_visual_local.keras")
    save_json(ART/"image_js_transfer.json",
              {"weights":[{"shape":list(w.shape),"values":w.ravel().tolist()} for w in model.get_weights()],
               "origen":"entrenamiento_local_NO_interfaz_Teachable_Machine"})
    metadata={"tfjsVersion":"4.22.0","tmVersion":"2.4.10","packageVersion":"0.8.5",
              "packageName":"@teachablemachine/image","modelName":"Sintético local, no TM web",
              "labels":["legible","borroso"],"imageSize":224}
    save_json(ROOT/"web"/"visual"/"metadata.json",metadata)
    return {"accuracy_sintetica":score,"train":60,"test":20,
            "origen":"Entrenado localmente. Se integra con la biblioteca oficial TM; no con su interfaz web.",
            "limitacion":"Prueba de compatibilidad; no valida documentos reales."}

def main():
    for p in [DATA, ART, ROOT/"web"]:
        p.mkdir(exist_ok=True)
    tf.keras.utils.set_random_seed(528)
    df = make_data()
    assert not df.isna().any().any()
    assert not df["id_sintetico"].duplicated().any()
    df.to_csv(DATA/"tramites_sinteticos.csv",index=False)
    # Corte cronológico 60/20/20. Todos los ajustes se hacen SOLO en entrenamiento.
    train, val, test = df.iloc[:1080], df.iloc[1080:1440], df.iloc[1440:]
    mean = train[FEATURES].to_numpy().mean(axis=0).astype("float32")
    std = train[FEATURES].to_numpy().std(axis=0).astype("float32")
    xs = [(d[FEATURES].to_numpy(dtype="float32")-mean)/std for d in [train,val,test]]
    ys = [d["dias_restantes"].to_numpy(dtype="float32") for d in [train,val,test]]
    simple = tf.keras.Sequential([tf.keras.Input((1,)),tf.keras.layers.Dense(1)])
    hs = batches_train(simple,xs[0][:,:1],ys[0],xs[1][:,:1],ys[1],160,.02)
    network = tf.keras.Sequential([tf.keras.Input((4,)),
                                   tf.keras.layers.Dense(12,activation="relu",name="oculta"),
                                   tf.keras.layers.Dense(1,name="salida")])
    hn = batches_train(network,xs[0],ys[0],xs[1],ys[1],200,.008)
    network.save(ART/"priorizador.keras")
    simple.save(ART/"regresion_simple.keras")
    network.export(ART/"saved_model",verbose=False)
    metadata = {"origen":"SINTETICO_NO_MUNICIPAL","version":"demo-528-v1",
                "features":FEATURES,"mean":mean.tolist(),"std":std.tolist(),
                "output":"dias_restantes_estimados","unidades":"días simulados; no plazos legales",
                "range_min":[0,1,1,0],"range_max":[80,50,3,20],
                "splits":{"train":1080,"validation":360,"test":360},
                "data_sha256":hashlib.sha256((DATA/"tramites_sinteticos.csv").read_bytes()).hexdigest()}
    save_json(ART/"metadata.json",metadata)
    save_json(ROOT/"web"/"metadata.json",metadata)
    (ROOT/"tinyml").mkdir(exist_ok=True)
    (ROOT/"tinyml"/"normalizacion.h").write_text(
        "#pragma once\nconst float FEATURE_MEAN[4] = {" +
        ", ".join(f"{v:.9f}f" for v in mean) + "};\nconst float FEATURE_STD[4] = {" +
        ", ".join(f"{v:.9f}f" for v in std) + "};\n")
    pred = network(xs[2]).numpy().ravel()
    # Riesgo de incumplir una ventana de demostración de 15 días simulados.
    risk_true = ys[2] > np.maximum(0,15-test["dias_transcurridos"].to_numpy())
    risk_pred = pred > np.maximum(0,15-test["dias_transcurridos"].to_numpy())
    tp = int(np.sum(risk_pred & risk_true))
    fp = int(np.sum(risk_pred & ~risk_true))
    fn = int(np.sum(~risk_pred & risk_true))
    tn = int(np.sum(~risk_pred & ~risk_true))
    image_result=generate_documents()
    outcome = {"advertencia":"Experimento sintético. NO mide impacto en Yau.",
               "baseline_media":metrics(ys[2],np.full(len(test),ys[0].mean())),
               "regresion_simple":metrics(ys[2],simple(xs[2][:,:1]).numpy().ravel()),
               "red_neuronal":metrics(ys[2],pred),
               "riesgo_demo":{"TP":tp,"FP":fp,"FN":fn,"TN":tn,
                              "precision":tp/max(1,tp+fp),"recall":tp/max(1,tp+fn),
                              "F1":2*tp/max(1,2*tp+fp+fn)},
               "epochs":{"simple":len(hs["loss"]),"red":len(hn["loss"])},
               "lite":export_lite(network,xs[0],xs[2]),
               "opencv":image_result,"visual_local":train_image_demo()}
    save_json(ART/"resultados.json",outcome)
    save_json(ART/"history.json",{"simple":hs,"red":hn})
    export = {"weights":[{"shape":list(w.shape),"values":w.ravel().tolist()}
                         for w in network.get_weights()],
              "fixtures":[{"input":x.tolist(),"expected":float(y)} for x,y in zip(xs[2][:8],pred[:8])]}
    save_json(ART/"js_transfer.json",export)
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":14})
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    ax[0].plot(hn["loss"],label="Entrenamiento",color="#163b65")
    ax[0].plot(hn["val_loss"],label="Validación",color="#9c5b27")
    ax[0].set(xlabel="Época",ylabel="MSE (días²)",title="Aprendizaje en datos sintéticos")
    ax[0].legend(frameon=False)
    ax[1].scatter(ys[2],pred,s=9,alpha=.5,color="#163b65")
    ax[1].plot([0,35],[0,35],color="#777777",linewidth=1)
    ax[1].set(xlabel="Días restantes sintéticos",ylabel="Predicción",title="Prueba reservada: 360 expedientes")
    for a in ax:
        a.spines[["top","right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ART/"evaluacion.png",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.5,3.7))
    carga=test["carga_area"].to_numpy()
    ax.scatter(carga,ys[2],s=10,alpha=.25,color="#637589",label="Prueba sintética")
    order=np.argsort(carga)
    ax.plot(carga[order],simple(xs[2][:,:1]).numpy().ravel()[order],
            color="#163b65",linewidth=2,label="Regresión lineal simple")
    ax.set(xlabel="Carga del área (expedientes sintéticos)",ylabel="Días restantes simulados",
           title="HO-04 · Relación carga-tiempo: línea base educativa")
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ART/"regresion_simple.png",dpi=170)
    plt.close(fig)
    print(json.dumps(outcome,indent=2,ensure_ascii=False))

if __name__ == "__main__":
    main()
