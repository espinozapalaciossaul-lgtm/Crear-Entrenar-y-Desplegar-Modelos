"""Generación mecánica de notebook, diagramas e informe nativo desde el contenido revisado."""
import json
import re
import sys
import subprocess
from pathlib import Path
import nbformat as nbf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parent
ART=ROOT/"artifacts"

def box(ax,x,y,w,h,text):
    p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.06",
                     linewidth=1,edgecolor="#a4b3c4",facecolor="#f4f7fb")
    ax.add_patch(p)
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=14,color="#172c46",
            linespacing=1.25)

def arrow(ax,a,b,label=None):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=13,
                                 color="#52667e",linewidth=1.15))
    if label:
        ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.12,label,ha="center",
                fontsize=13.5,color="#344963",bbox={"facecolor":"white","edgecolor":"none","pad":2})

def diagram(name,title,width,height,draw):
    fig,ax=plt.subplots(figsize=(width,height))
    ax.set(xlim=(0,width),ylim=(0,height))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(.1,height-.23,title,fontsize=14,fontweight="bold",color="#172c46",va="top")
    draw(ax)
    fig.tight_layout(pad=.5)
    fig.savefig(ART/f"{name}.png",dpi=180,bbox_inches="tight",facecolor="white")
    plt.close(fig)

def diagrams():
    def arch(ax):
        box(ax,.2,3.1,2.6,.9,"CSV sintético / historial\nfuturo autorizado")
        box(ax,3.5,3.1,2.6,.9,"Python · TensorFlow\nentrenar y validar")
        box(ax,6.8,3.1,2.6,.9,"Artefactos versionados\nKeras · JS · Lite")
        arrow(ax,(2.8,3.55),(3.5,3.55))
        arrow(ax,(6.1,3.55),(6.8,3.55))
        box(ax,.2,1.15,2.6,1,"Operador / ciudadano\nregistro y consulta\n(API de demostración)")
        box(ax,3.5,1.15,2.6,1,"FastAPI\nestados + inferencia\ncontrol de acceso demo")
        box(ax,6.8,1.15,2.6,1,"SQLite\nexpediente · eventos\nbandeja · feedback")
        arrow(ax,(2.8,1.65),(3.5,1.65))
        arrow(ax,(6.1,1.65),(6.8,1.65))
        arrow(ax,(8.1,3.1),(4.8,2.15),"Keras")
        ax.text(.2,.42,"Web: gestión mediante API y demostraciones locales con TensorFlow.js y biblioteca TM.",
                fontsize=13.5,color="#536379")
    diagram("arquitectura","Arquitectura propuesta y superficies implementadas",9.8,4.8,arch)
    def states(ax):
        for x,text in [(.2,"recibido"),(3.35,"en_revision"),(6.5,"resuelto")]:
            box(ax,x,2.2,2.2,.7,text)
        arrow(ax,(2.4,2.55),(3.35,2.55))
        arrow(ax,(5.55,2.55),(6.5,2.55))
        box(ax,3.35,.65,2.2,.7,"observado")
        box(ax,6.5,.65,2.2,.7,"subsanado")
        arrow(ax,(4.45,2.2),(4.45,1.35))
        arrow(ax,(5.55,1),(6.5,1))
        arrow(ax,(7.6,1.35),(5.55,2.2))
        ax.text(.2,.12,"Cada cambio permitido crea un evento y una alerta interna en la misma transacción.",
                fontsize=13.5,color="#536379")
    diagram("estados","Flujo del expediente: resolución o subsanación",9.1,3.7,states)
    def data(ax):
        box(ax,.2,1.4,2.9,2.2,"EXPEDIENTE\nid · token_hash · tipo\nfeatures · plazo\nestimación · prioridad\nestado · creado")
        box(ax,4.1,2.9,2.6,1,"EVENTO\nexpediente_id (FK)\nestado · motivo · actor")
        box(ax,4.1,1.5,2.6,1,"NOTIFICACIÓN\nexpediente_id (FK)\nmensaje · canal · entrega")
        box(ax,4.1,.1,2.6,1,"FEEDBACK\nexpediente_id (FK)\npuntuación · comentario")
        arrow(ax,(3.1,2.9),(4.1,3.4),"1 : N")
        arrow(ax,(3.1,2.1),(4.1,2),"1 : N")
        arrow(ax,(3.1,1.45),(4.1,.7),"1 : N")
    diagram("datos","Esquema persistente del prototipo",7,4.5,data)

def fill_metrics():
    result=json.loads((ART/"resultados.json").read_text(encoding="utf-8"))
    parity=json.loads((ART/"paridad_web.json").read_text(encoding="utf-8"))
    tests=(ART/"pruebas.txt").read_text(encoding="utf-8")
    summary=re.search(r"(\d+ passed[^\n]*)",tests)
    if not summary or "FAILED" in tests:
        raise RuntimeError("No se pueden emitir entregables con pruebas fallidas.")
    replacements={}
    for label,key in [("BASE","baseline_media"),("SIMPLE","regresion_simple"),("RED","red_neuronal")]:
        for metric,out in [("MAE_dias","MAE"),("RMSE_dias","RMSE"),("R2","R2")]:
            replacements[f"{out}_{label}"]=f"{result[key][metric]:.3f}"
    replacements.update({
        "PARIDAD_JS":f'{parity["max_diferencia_dias"]:.8f}',
        "ACCURACY_VISUAL":f'{result["visual_local"]["accuracy_sintetica"]*100:.1f} %',
        "TEST_RESULT":summary.group(1),
        "BYTES_FLOAT":str(result["lite"]["float"]["bytes"]),
        "BYTES_INT8":str(result["lite"]["int8"]["bytes"]),
        "MAX_FLOAT":f'{result["lite"]["float"]["max_diferencia_dias"]:.8f}',
        "MAX_INT8":f'{result["lite"]["int8"]["max_diferencia_dias"]:.5f}'})
    for key in ["TP","FP","FN","TN"]:
        replacements[key]=str(result["riesgo_demo"][key])
    for key in ["precision","recall","F1"]:
        replacements[key.upper()]=f'{100*result["riesgo_demo"][key]:.2f} %'
    path=ROOT/"informe-proyecto-final.md"
    text=path.read_text(encoding="utf-8")
    text=re.sub(r"\*\*\d+ passed[^*]+\*\*","**"+replacements["TEST_RESULT"]+"**",text)
    for key,value in replacements.items():
        text=text.replace("{{"+key+"}}",value)
    if re.search(r"\{\{[A-Z_]+\}\}",text):
        raise RuntimeError("Métrica no resuelta.")
    path.write_text(text,encoding="utf-8")
    return text

def notebook():
    cells=[]
    md=lambda text:cells.append(nbf.v4.new_markdown_cell(text))
    code=lambda text:cells.append(nbf.v4.new_code_cell(text))
    md("""# Proyecto final PIAD-528 · Municipalidad de Yau

**Estudiante:** Saul Espinoza Palacios. **Origen:** datos e imágenes sintéticos.
Este cuaderno complementa el proyecto local para las tareas y operaciones del cuadro programa.
No prueba mejoras reales municipales. Fue preparado y su código se verificó en Python local;
no se afirma haberlo ejecutado dentro de una cuenta Colab autenticada.

## Complemento opcional: cuenta y entorno Colab
Inicia sesión con tu propia cuenta Google, sube este notebook a Colab y guarda una copia en Drive.
La cuenta y aceptación de condiciones son personales. Recorre las celdas de texto y código;
usa CPU y ejecuta en orden. Guarda tus evidencias si el docente solicita la sesión real.
Documentación: https://research.google.com/colaboratory/faq.html
""")
    md("## Dependencias\nInstalar antes de importar TensorFlow. Si Colab pide reiniciar, reinicia y continúa. "
       "El entorno validado localmente utiliza Python 3.11 y TensorFlow 2.20 CPU.")
    code("""import sys, subprocess
deps = ["tensorflow==2.20.0", "numpy>=2.1,<3", "pandas>=2.2,<4",
        "scikit-learn>=1.5,<2", "matplotlib>=3.9,<4", "opencv-python-headless>=4.10,<6",
        "fastapi>=0.115,<1", "httpx>=0.27,<1", "pytest>=8,<10"]
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *deps])""")
    code("""import os, sys, subprocess
from pathlib import Path
os.environ["TF_NUM_INTEROP_THREADS"]="1"
os.environ["TF_NUM_INTRAOP_THREADS"]="1"
import tensorflow as tf
print("Python:",sys.version)
print("TensorFlow:",tf.__version__)
print("Dispositivos:",tf.config.list_physical_devices())
ROOT=Path.cwd()/"proyecto-final-yau"
ROOT.mkdir(exist_ok=True)
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
for name in ["data","artifacts","web","tinyml"]:
    Path(name).mkdir(exist_ok=True)
print("Directorio de trabajo:",Path.cwd())""")
    md("""## Complemento opcional: archivos y recursos Colab
Las celdas siguientes escriben código legible en el runtime. No descargan un repositorio oculto.
`train.py` crea y vuelve a leer el CSV; el cuaderno muestra su perfil y resultados.
No uses datos personales reales ni conectes un Drive institucional sin autorización.
""")
    sources=["train.py","api.py","test_api.py","vision.py","lite_infer.py","export_web.cjs","package.json"]
    for name in sources:
        md("### Archivo ejecutable: `"+name+"`")
        code("%%writefile "+name+"\n"+(ROOT/name).read_text(encoding="utf-8"))
    code("%%writefile tinyml/priorizador.ino\n"+(ROOT/"tinyml/priorizador.ino").read_text(encoding="utf-8"))
    md("""## HT-02 · HO-03 y HO-04: entrenar red y regresión simple
El corte es cronológico 60/20/20. La normalización se ajusta solo con entrenamiento.
La prueba está reservada. Las etiquetas y todos los plazos son simulados.
La ejecución genera modelos, métricas, curvas y 80 imágenes sintéticas.
""")
    code("""subprocess.check_call([sys.executable,"train.py"])
import json, pandas as pd
df=pd.read_csv("data/tramites_sinteticos.csv")
display(df.head())
display(df.describe(include="all"))
print("Filas y columnas:",df.shape)
print("Faltantes:",int(df.isna().sum().sum()))
print("IDs duplicados:",int(df.id_sintetico.duplicated().sum()))
result=json.loads(Path("artifacts/resultados.json").read_text(encoding="utf-8"))
display(result)
from IPython.display import Image,display
display(Image(filename="artifacts/regresion_simple.png"))
display(Image(filename="artifacts/evaluacion.png"))""")
    md("""### Carga opcional de un archivo de práctica
No modifica el entrenamiento. Permite demostrar el recurso de carga de Colab.
Activa la opción únicamente con un CSV de práctica no sensible y comprueba su estructura.
""")
    code("""CARGAR_CSV_PROPIO=False
if CARGAR_CSV_PROPIO:
    from google.colab import files
    uploaded=files.upload()
    for filename in uploaded:
        if filename.lower().endswith(".csv"):
            display(pd.read_csv(filename).head())""")
    md("""## HT-03 · HO-05: Teachable Machine
La carpeta `data/imagenes` incluye clases `legible` y `borroso`.
El clasificador local es compatible con la biblioteca oficial TM, pero **no se entrenó en su interfaz web**.
Para demostrar la plataforma: abrir https://teachablemachine.withgoogle.com/, proyecto de imágenes estándar,
crear ambas clases, entrenar con `doc_000` a `doc_029` de cada clase y reservar `doc_030` a `doc_039`.
Exportar a TensorFlow.js e importar la URL en la vista web. No publicar documentos personales.
La exactitud sintética no demuestra autenticidad ni calidad de documentos reales.

## HT-03 · HO-06 y HO-07: exportar e integrar
Se conservan Keras, SavedModel y metadatos. El script Node transfiere arquitectura/pesos,
serializa con TensorFlow.js, recarga y verifica ocho predicciones.
Documentación: https://www.tensorflow.org/js/guide/conversion
""")
    code("""import shutil
if not shutil.which("node") or not shutil.which("npm"):
    raise RuntimeError("Instala Node.js y npm en el runtime o ejecuta export_web.cjs en tu equipo.")
subprocess.check_call(["npm","install","--no-audit","--no-fund"])
subprocess.check_call(["node","export_web.cjs"])
display(json.loads(Path("artifacts/paridad_web.json").read_text(encoding="utf-8")))""")
    md("""## HT-04 · HO-08: aplicación OpenCV
Ejecuta la herramienta y compara las capturas nítida y borrosa. El umbral 80 es una hipótesis;
la binarización y la nitidez no son OCR ni autenticación.
Documentación: https://docs.opencv.org/4.13.0/d7/d4d/tutorial_py_thresholding.html
""")
    code("""subprocess.check_call([sys.executable,"vision.py","data/imagenes/legible/doc_000.png",
                       "--salida","artifacts/vision_colab.png"])
display(pd.read_csv("artifacts/calidad_imagen.csv").groupby("clase_sintetica").varianza_laplaciano.mean())
display(Image(filename="artifacts/vision_colab.png"))""")
    md("""## HT-04 · HO-09 y HO-10: Lite y TinyML
La inferencia int8 cuantiza/des-cuantiza con los parámetros del intérprete.
El header C y el sketch están preparados; **no se ha probado la placa física**.
La arena de 16 KiB debe medirse en hardware. Consulta:
https://www.tensorflow.org/api_docs/python/tf/lite/TFLiteConverter
https://developers.google.com/edge/litert/microcontrollers/overview
""")
    code("""subprocess.check_call([sys.executable,"lite_infer.py"])
display(result["lite"])
print("Archivos TinyML:",[str(p) for p in Path("tinyml").iterdir()])""")
    md("""## API: estados, trazabilidad y alertas
La prueba siguiente ejecuta el proceso persistente en una base temporal.
Comprueba rutas protegidas, estados válidos, seis eventos/avisos, feedback y similitud curricular.
Las alertas son bandeja interna, no correo o SMS. El modelo no decide una resolución.
""")
    code("""subprocess.check_call([sys.executable,"-m","pytest","-q"])
from fastapi.testclient import TestClient
import secrets
os.environ["YAU_OPERATOR_TOKEN"]=secrets.token_urlsafe(32)
os.environ["YAU_DB"]=str(Path("data")/"demostracion_colab.sqlite")
from api import app
client=TestClient(app)
body={"tipo":"licencia","carga_area":35,"folios":12,"complejidad":2,
      "dias_transcurridos":3,"plazo_restante":8}
auth={"x-operator-token":os.environ["YAU_OPERATOR_TOKEN"]}
response=client.post("/expedientes",json=body,headers=auth)
response.raise_for_status()
exp=response.json()
identifier=exp["id"]
headers={"x-tracking-token":exp["token_seguimiento"]}
for state in ["en_revision","observado","subsanado","en_revision","resuelto"]:
    r=client.patch(f"/expedientes/{identifier}/estado",
        json={"estado":state,"motivo":"Demostración supervisada"},headers=auth)
    r.raise_for_status()
display(client.get(f"/expedientes/{identifier}",headers=headers).json())
display(client.get(f"/expedientes/{identifier}/alertas",headers=headers).json())
# El token no se imprime ni se incorpora al informe.
""")
    md("""## Descargar resultados y preparar la sustentación
El ZIP contiene artefactos y código, no una plataforma municipal productiva.
No incluye la base de demostración ni credenciales. El cuaderno no abre un servidor público.
Para usar la gestión web inicia la API y abre su página desde el paquete completo.
Completa las evidencias personales de Colab y las externas que solicite el docente.
""")
    code("""import zipfile
archive=Path("Resultados_Yau_Colab.zip")
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
    for folder in ["artifacts","tinyml","web","data"]:
        for file in Path(folder).rglob("*"):
            if file.is_file() and file.suffix not in [".sqlite",".db"]: z.write(file)
    for file in ["train.py","api.py","vision.py","lite_infer.py","test_api.py","export_web.cjs","package.json"]:
        z.write(file)
print("Archivo preparado:",archive)
try:
    from google.colab import files
    files.download(str(archive))
except ImportError:
    print("Fuera de Colab: descarga el ZIP desde tu explorador de archivos.")
""")
    # Todos los fuentes y la interfaz se incluyen en el notebook de forma legible.
    index=next(i for i,c in enumerate(cells) if c.cell_type=="markdown" and c.source.startswith("## HT-02"))
    cells.insert(index,nbf.v4.new_code_cell("%%writefile web/index.html\n"+(ROOT/"web/index.html").read_text(encoding="utf-8")))
    # El ejemplo se genera durante entrenamiento: copiarlo tras entrenar.
    for c in cells:
        if c.cell_type=="code" and 'subprocess.check_call([sys.executable,"train.py"])' in c.source:
            c.source += '\nimport shutil\nshutil.copy("data/imagenes/legible/doc_000.png","web/ejemplo.png")'
    nb=nbf.v4.new_notebook(cells=cells,metadata={
        "kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
        "language_info":{"name":"python","version":"3.11"},
        "colab":{"name":"Proyecto_Final_Yau_Colab.ipynb","provenance":[]}})
    nbf.validate(nb)
    nbf.write(nb,ROOT/"Proyecto_Final_Yau_Colab.ipynb")

def document(text):
    # Las fuentes usan notas nativas con la URL completa visible y clicable.
    notes={}
    def cite(match):
        label,url=match.group(1),match.group(2)
        if url not in notes:
            notes[url]=(f"u{len(notes)+1}",label)
        key,_=notes[url]
        return f"{label}[^{key}]"
    wordtext=re.sub(r"(?<!!)\[([^\]]+)\]\((https?://[^)]+)\)",cite,text)
    for url,(key,label) in notes.items():
        wordtext+=f"\n\n[^{key}]: {label}. URL: <{url}>"
    temp=ROOT/"_word_source.md"
    temp.write_text(wordtext,encoding="utf-8")
    out=ROOT/"Informe_Proyecto_Final_Yau.docx"
    subprocess.run(["pandoc",str(temp),"-o",str(out),"--resource-path",str(ROOT)],check=True,cwd=ROOT)
    doc=Document(out)
    for s in doc.sections:
        s.page_width=Cm(21)
        s.page_height=Cm(29.7)
        s.top_margin=Cm(2)
        s.bottom_margin=Cm(2)
        s.left_margin=Cm(2.1)
        s.right_margin=Cm(2.1)
        s.gutter=Cm(0)
        s.header_distance=Cm(.8)
        s.footer_distance=Cm(.8)
        h=s.header.paragraphs[0]
        h.text="SENATI  |  Taller de Desarrollo de Aplicaciones con Machine Learning"
        h.style=doc.styles["Normal"]
        for r in h.runs:
            r.font.size=Pt(9)
            r.font.color.rgb=RGBColor.from_string("536379")
        f=s.footer.paragraphs[0]
        f.text="PIAD-528  ·  Caso académico Yau"
        f.add_run("\t")
        field=OxmlElement("w:fldSimple")
        field.set(qn("w:instr"),"PAGE")
        f._p.append(field)
        f.paragraph_format.tab_stops.add_tab_stop(Cm(15))
        for r in f.runs:
            r.font.size=Pt(9)
    for name in ["Normal","Body Text","First Paragraph","Compact"]:
        if name in doc.styles:
            st=doc.styles[name]
            st.font.name="Calibri"
            st.font.size=Pt(10.5)
            st.paragraph_format.space_after=Pt(6)
            st.paragraph_format.line_spacing=1.12
    for level,size in [(1,22),(2,16),(3,13),(4,11.5)]:
        st=doc.styles[f"Heading {level}"]
        st.font.name="Calibri"
        st.font.size=Pt(size)
        st.font.bold=True
        st.font.color.rgb=RGBColor.from_string("172C46")
        st.paragraph_format.space_before=Pt(12)
        st.paragraph_format.space_after=Pt(6)
        st.paragraph_format.keep_with_next=True
    for name in ["Footnote Text"]:
        if name in doc.styles:
            doc.styles[name].font.size=Pt(9)
            doc.styles[name].font.name="Calibri"
    for p in doc.paragraphs:
        if p.text=="Resumen ejecutivo":
            p.paragraph_format.page_break_before=True
        if p.style.name in ["Source Code","Verbatim Char"]:
            p.paragraph_format.space_after=Pt(2)
            for r in p.runs:
                r.font.name="Consolas"
                r.font.size=Pt(9)
        for r in p.runs:
            # Limitar gráficos al ancho útil real para evitar el recorte de pandoc.
            for d in r._r.findall(".//"+qn("wp:extent")):
                cx=int(d.get("cx"))
                cy=int(d.get("cy"))
                maxcx=int(Cm(16.7))
                if cx>maxcx:
                    factor=maxcx/cx
                    d.set("cx",str(maxcx));d.set("cy",str(int(cy*factor)))
                    for ext in r._r.findall(".//"+qn("a:ext")):
                        if ext.get("cx") and ext.get("cy"):
                            ext.set("cx",str(maxcx));ext.set("cy",str(int(cy*factor)))
    for table in doc.tables:
        table.autofit=False
        count=len(table.columns)
        widths=[16.7/count]*count
        if count==3:
            widths=[4.0,5.8,6.9]
        if count==4:
            widths=[3.7,4.5,4.3,4.2]
        for row in table.rows:
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for i,cell in enumerate(row.cells):
                cell.width=Cm(widths[i])
                for p in cell.paragraphs:
                    p.paragraph_format.space_after=Pt(4)
                    p.paragraph_format.space_before=Pt(3)
                    p.paragraph_format.line_spacing=1.05
                    for run in p.runs:
                        run.font.name="Calibri"
                        run.font.size=Pt(9)
        header=table.rows[0]
        pr=header._tr.get_or_add_trPr()
        repeat=OxmlElement("w:tblHeader")
        pr.append(repeat)
        for cell in header.cells:
            shading=OxmlElement("w:shd")
            shading.set(qn("w:val"),"clear")
            shading.set(qn("w:fill"),"E8EEF6")
            cell._tc.get_or_add_tcPr().append(shading)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.bold=True
    doc.core_properties.title="Sistema automatizado de gestión documental y apoyo a la evaluación de currículos"
    doc.core_properties.author="Saul Espinoza Palacios"
    doc.core_properties.subject="Trabajo final PIAD-528 · Caso académico Municipalidad Provincial de Yau"
    doc.save(out)
    temp.unlink()

if __name__=="__main__":
    diagrams()
    text=fill_metrics()
    notebook()
    document(text)
    print("Generados: diagramas, informe Word y notebook autocontenido.")
