import os
import json
import numpy as np
import pytest
from fastapi.testclient import TestClient
from api import app, ROOT

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv("YAU_DB",str(tmp_path/"test.sqlite"))
    monkeypatch.setenv("YAU_OPERATOR_TOKEN","token-exclusivo-pruebas")
    return TestClient(app)

AUTH={"x-operator-token":"token-exclusivo-pruebas"}
EXAMPLE={"tipo":"licencia","carga_area":35,"folios":12,"complejidad":2,
         "dias_transcurridos":3,"plazo_restante":8}

def create(client):
    r=client.post("/expedientes",json=EXAMPLE,headers=AUTH)
    assert r.status_code==201
    d=r.json()
    return d,{"x-tracking-token":d["token_seguimiento"]}

def test_health(client):
    assert client.get("/health").json()["correo_sms"]=="no_integrados"

def test_web_is_served_with_api(client):
    response=client.get("/")
    assert response.status_code==200
    assert 'id="registro"' in response.text
    assert client.get("/metadata.json").status_code==200

def test_auth(client):
    assert client.post("/expedientes",json=EXAMPLE).status_code==401

def test_validation(client):
    assert client.post("/expedientes",json={**EXAMPLE,"folios":-1},headers=AUTH).status_code==422
    assert client.post("/expedientes",json={**EXAMPLE,"dni":"123"},headers=AUTH).status_code==422

def test_tracking_protection(client):
    d,h=create(client)
    assert client.get(f"/expedientes/{d['id']}").status_code==404
    assert client.get(f"/expedientes/{d['id']}",headers=h).json()["estado"]=="recibido"

def test_transition_and_alerts(client):
    d,h=create(client)
    url=f"/expedientes/{d['id']}"
    assert client.patch(url+"/estado",json={"estado":"resuelto","motivo":"sin revision"},headers=AUTH).status_code==409
    for state in ["en_revision","observado","subsanado","en_revision","resuelto"]:
        assert client.patch(url+"/estado",json={"estado":state,"motivo":"Verificación de prueba"},headers=AUTH).status_code==200
    assert len(client.get(url+"/alertas",headers=h).json()["alertas"])==6
    assert len(client.get(url,headers=h).json()["historial"])==6
    assert client.patch(url+"/estado",json={"estado":"en_revision","motivo":"Intento inválido"},headers=AUTH).status_code==409

def test_feedback(client):
    d,h=create(client)
    url=f"/expedientes/{d['id']}/feedback"
    assert client.post(url,json={"puntuacion":5},headers=h).status_code==201
    assert client.post(url,json={"puntuacion":8},headers=h).status_code==422

def test_cv(client):
    body={"requisitos_puesto":"python bases de datos sql",
          "competencias_cv_anonimo":"python bases de datos sql"}
    r=client.post("/curriculos/similitud",json=body,headers=AUTH)
    assert r.json()["similitud_textual"]==1
    assert r.json()["decision"]=="revision_humana_obligatoria"
    body={"requisitos_puesto":"!!!!!","competencias_cv_anonimo":"?????"}
    assert client.post("/curriculos/similitud",json=body,headers=AUTH).status_code==422

def test_exports_exist():
    for name in ["priorizador.keras","riesgo_float.tflite","riesgo_int8.tflite","metadata.json"]:
        assert (ROOT/"artifacts"/name).stat().st_size>0

def test_synthetic_metrics_and_lite_parity():
    result=json.loads((ROOT/"artifacts"/"resultados.json").read_text())
    assert result["red_neuronal"]["MAE_dias"] < result["baseline_media"]["MAE_dias"]
    assert result["lite"]["float"]["max_diferencia_dias"] < 1e-3
    assert result["lite"]["int8"]["MAE_conversion_dias"] < .5

def test_image_sharpness():
    import pandas as pd
    df=pd.read_csv(ROOT/"artifacts"/"calidad_imagen.csv")
    means=df.groupby("clase_sintetica")["varianza_laplaciano"].mean()
    assert means["legible"]>means["borroso"]
