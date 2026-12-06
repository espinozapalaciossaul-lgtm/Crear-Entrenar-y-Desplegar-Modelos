"""API académica HT-03: SQLite, trazabilidad, estados y bandeja ciudadana.
No exponer en Internet sin OIDC, TLS, límites de acceso y revisión de seguridad.
"""
import os
import json
import sqlite3
import secrets
import hashlib
import hmac
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager
from typing import Literal
import numpy as np
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Yau | Prototipo académico",version="1.0")
TRANSITIONS = {"recibido":{"en_revision"}, "en_revision":{"observado","resuelto"},
               "observado":{"subsanado"}, "subsanado":{"en_revision"}, "resuelto":set()}
_model = None

def now():
    return datetime.now(timezone.utc).isoformat()

@contextmanager
def db():
    con=sqlite3.connect(os.environ.get("YAU_DB", str(ROOT/"data"/"demo.sqlite")))
    con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS expediente(
      id TEXT PRIMARY KEY, token_hash TEXT NOT NULL, tipo TEXT NOT NULL,
      features TEXT NOT NULL, plazo REAL NOT NULL, estimacion REAL NOT NULL,
      prioridad TEXT NOT NULL, estado TEXT NOT NULL, creado TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS evento(
      id INTEGER PRIMARY KEY AUTOINCREMENT, expediente_id TEXT NOT NULL REFERENCES expediente(id),
      estado TEXT NOT NULL, motivo TEXT NOT NULL, actor TEXT NOT NULL, creado TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS notificacion(
      id INTEGER PRIMARY KEY AUTOINCREMENT, expediente_id TEXT NOT NULL REFERENCES expediente(id),
      mensaje TEXT NOT NULL, canal TEXT NOT NULL, entrega TEXT NOT NULL, creado TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS feedback(
      id INTEGER PRIMARY KEY AUTOINCREMENT, expediente_id TEXT NOT NULL REFERENCES expediente(id),
      puntuacion INTEGER NOT NULL, comentario TEXT NOT NULL, creado TEXT NOT NULL);
    """)
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def operator(x_operator_token: str = Header(default="")):
    expected=os.environ.get("YAU_OPERATOR_TOKEN")
    if not expected:
        raise HTTPException(503,"Defina YAU_OPERATOR_TOKEN para habilitar operaciones.")
    if not hmac.compare_digest(x_operator_token.encode(),expected.encode()):
        raise HTTPException(401,"Credencial de operador inválida.")
    return "operador_demo"

def verify(row, token):
    if not row or not hmac.compare_digest(row["token_hash"],hashlib.sha256(token.encode()).hexdigest()):
        raise HTTPException(404,"Expediente no encontrado o acceso no autorizado.")

class Entrada(BaseModel):
    model_config=ConfigDict(extra="forbid")
    tipo: Literal["licencia","certificado","reclamo","acceso_informacion"]
    carga_area: int=Field(ge=0,le=80)
    folios: int=Field(ge=1,le=50)
    complejidad: int=Field(ge=1,le=3)
    dias_transcurridos: int=Field(ge=0,le=20)
    plazo_restante: float=Field(ge=0,le=365)

class Cambio(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True,extra="forbid")
    estado: Literal["en_revision","observado","subsanado","resuelto"]
    motivo: str=Field(min_length=5,max_length=500)

class Opinion(BaseModel):
    puntuacion: int=Field(ge=1,le=5)
    comentario: str=Field(default="",max_length=500)

class CV(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True,extra="forbid")
    requisitos_puesto: str=Field(min_length=5,max_length=3000)
    competencias_cv_anonimo: str=Field(min_length=5,max_length=3000)

def predict(e):
    global _model
    import tensorflow as tf
    if _model is None:
        _model=tf.keras.models.load_model(ROOT/"artifacts"/"priorizador.keras",compile=False)
    meta=json.loads((ROOT/"artifacts"/"metadata.json").read_text())
    values=np.array([[getattr(e,f) for f in meta["features"]]],dtype="float32")
    normalized=(values-np.array(meta["mean"],dtype="float32"))/np.array(meta["std"],dtype="float32")
    return max(.0,float(_model(normalized).numpy().ravel()[0]))

def event(con, identifier, state, reason, actor):
    con.execute("INSERT INTO evento(expediente_id,estado,motivo,actor,creado) VALUES(?,?,?,?,?)",
                (identifier,state,reason,actor,now()))
    # Bandeja interna real del prototipo; no implica entrega por correo o SMS.
    con.execute("""INSERT INTO notificacion(expediente_id,mensaje,canal,entrega,creado)
                   VALUES(?,?,?,?,?)""",(identifier,f"Su expediente cambió a: {state}.",
                                         "bandeja_interna","disponible",now()))

@app.get("/health")
def health():
    return {"status":"ok","origen":"academico_sintetico","correo_sms":"no_integrados"}

@app.post("/expedientes",status_code=201)
def create(e: Entrada, actor=Depends(operator)):
    estimate=predict(e)
    priority="revisar_alta" if estimate > e.plazo_restante else "ordinaria"
    identifier="EXP-"+secrets.token_hex(6).upper()
    token=secrets.token_urlsafe(24)
    with db() as con:
        con.execute("INSERT INTO expediente VALUES(?,?,?,?,?,?,?,?,?)",
                    (identifier,hashlib.sha256(token.encode()).hexdigest(),e.tipo,
                     json.dumps(e.model_dump()),e.plazo_restante,estimate,priority,"recibido",now()))
        event(con,identifier,"recibido","Registro de expediente",actor)
    return {"id":identifier,"token_seguimiento":token,"estado":"recibido",
            "dias_estimados":estimate,"prioridad_sugerida":priority,
            "aviso":"Sugerencia sintética; no altera derechos, plazos legales ni orden obligatorio."}

@app.get("/expedientes/{identifier}")
def tracking(identifier:str,x_tracking_token:str=Header(default="")):
    with db() as con:
        row=con.execute("SELECT * FROM expediente WHERE id=?",(identifier,)).fetchone()
        verify(row,x_tracking_token)
        events=con.execute("SELECT estado,motivo,creado FROM evento WHERE expediente_id=? ORDER BY id",
                           (identifier,)).fetchall()
        return {"id":identifier,"estado":row["estado"],"historial":[dict(x) for x in events]}

@app.patch("/expedientes/{identifier}/estado")
def update(identifier:str,c:Cambio,actor=Depends(operator)):
    with db() as con:
        # Bloqueo para que dos operadores no validen la misma transición a la vez.
        con.execute("BEGIN IMMEDIATE")
        row=con.execute("SELECT * FROM expediente WHERE id=?",(identifier,)).fetchone()
        if not row:
            raise HTTPException(404,"Expediente inexistente.")
        if c.estado not in TRANSITIONS[row["estado"]]:
            raise HTTPException(409,"Transición no permitida.")
        con.execute("UPDATE expediente SET estado=? WHERE id=?",(c.estado,identifier))
        event(con,identifier,c.estado,c.motivo,actor)
    return {"id":identifier,"estado":c.estado}

@app.get("/expedientes/{identifier}/alertas")
def alerts(identifier:str,x_tracking_token:str=Header(default="")):
    with db() as con:
        row=con.execute("SELECT * FROM expediente WHERE id=?",(identifier,)).fetchone()
        verify(row,x_tracking_token)
        items=con.execute("""SELECT id,mensaje,canal,entrega,creado FROM notificacion
                            WHERE expediente_id=? ORDER BY id""",(identifier,)).fetchall()
    return {"alertas":[dict(x) for x in items],"actualizacion":"consultar cada 5 segundos; no push"}

@app.post("/expedientes/{identifier}/feedback",status_code=201)
def feedback(identifier:str,opinion:Opinion,x_tracking_token:str=Header(default="")):
    with db() as con:
        verify(con.execute("SELECT * FROM expediente WHERE id=?",(identifier,)).fetchone(),x_tracking_token)
        con.execute("INSERT INTO feedback(expediente_id,puntuacion,comentario,creado) VALUES(?,?,?,?)",
                    (identifier,opinion.puntuacion,opinion.comentario,now()))
    return {"registrado":True,"aviso":"No escribir datos sensibles en el comentario."}

@app.post("/curriculos/similitud")
def cv_similarity(c:CV,actor=Depends(operator)):
    # Comparación textual auxiliar. No almacena CV, no decide contratación.
    vectorizer=TfidfVectorizer(lowercase=True,strip_accents="unicode",ngram_range=(1,2))
    try:
        matrix=vectorizer.fit_transform([c.requisitos_puesto,c.competencias_cv_anonimo])
    except ValueError:
        raise HTTPException(422,"Los textos deben contener palabras comparables.")
    value=float(cosine_similarity(matrix[0],matrix[1])[0,0])
    return {"similitud_textual":round(value,4),"decision":"revision_humana_obligatoria",
            "limite":"No mide idoneidad ni valida títulos. No usar nombre, sexo, edad, foto o DNI."}

app.mount("/", StaticFiles(directory=ROOT/"web", html=True), name="web")
