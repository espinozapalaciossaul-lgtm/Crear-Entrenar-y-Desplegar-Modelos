# Municipalidad de Yau

Implementación académica de gestión documental y apoyo a la evaluación de currículos.
Los datos, documentos y métricas son sintéticos; no es un sistema oficial municipal.

## Qué abrir

- `informe-proyecto-final.md`: informe para revisar y completar instructor, ID y sede.
- `Proyecto_Final_Yau_Colab.ipynb`: cuaderno autocontenido; subir a Google Colab con tu cuenta.
- `artifacts/resultados.json`: métricas realmente obtenidas localmente.
- `artifacts/pruebas.txt`: resultado histórico de pytest.
- `artifacts/verificacion_notebook.json`: verificación histórica de una versión anterior del cuaderno.
- `web/`: demostrador de inferencia TensorFlow.js y biblioteca oficial Teachable Machine.

## Requisitos y ejecución local

El proyecto puede abrirse en Visual Studio Code. Entorno requerido: Python 3.14 y TensorFlow 2.22 o posterior (CPU).
No se necesita GPU. Node.js 20 o posterior se utiliza solo para exportar a web.

Verificado con Python 3.14 y TensorFlow 2.22: entrenamiento y 11 pruebas aprobadas.
Python 3.15 no tiene TensorFlow disponible; no usarlo.

Desde la terminal de PowerShell de VS Code, dentro de la carpeta del proyecto:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python train.py
npm ci
npm run export:web
python -m pytest -q
python vision.py data\imagenes\legible\doc_000.png --salida captura_procesada.png
python lite_infer.py
```

Para ver solo las demostraciones de modelos sin backend:

```bash
python -m http.server 8080 --directory web
```

Abrir `http://127.0.0.1:8080`. No abrir `index.html` directamente con `file://`.
La primera carga necesita Internet para bibliotecas y fuentes CDN. La pestaña de gestión requiere iniciar FastAPI como se indica abajo.

## API persistente

Definir una credencial de operador propia en una variable de entorno, sin copiarla a código,
capturas ni repositorios. No usar claves de prueba del archivo de tests en producción.

```powershell
$env:YAU_OPERATOR_TOKEN = python -c "import secrets;print(secrets.token_urlsafe(32))"
Write-Host "Credencial temporal de operador: $env:YAU_OPERATOR_TOKEN"
uvicorn api:app --host 127.0.0.1 --port 8000
```

Abrir `http://127.0.0.1:8000` para registrar, cambiar estados y consultar alertas en «Gestión de expedientes». Conservar de forma segura la credencial mostrada en la terminal; no compartirla ni incluirla en capturas. Conservar también el identificador y token de seguimiento mostrados al registrar: el token no se puede recuperar.
La documentación interactiva queda en `http://127.0.0.1:8000/docs`. La interfaz envía la credencial en el encabezado `x-operator-token` y no la guarda en el navegador.
La aplicación rechaza operaciones si no se configuró la credencial.

### Secuencia de prueba

1. Registrar con `POST /expedientes`, encabezado de operador y cuerpo de ejemplo.
2. Conservar el identificador y el token de seguimiento devueltos.
3. Consultar `GET /expedientes/{id}` con `x-tracking-token`.
4. Cambiar estado con `PATCH /expedientes/{id}/estado` y encabezado de operador.
5. Leer `GET /expedientes/{id}/alertas` con el token de seguimiento.
6. Enviar valoración con `POST /expedientes/{id}/feedback`.

```json
{
  "tipo": "licencia",
  "carga_area": 35,
  "folios": 12,
  "complejidad": 2,
  "dias_transcurridos": 3,
  "plazo_restante": 8
}
```

La máquina de estados es:

`recibido → en_revision → observado → subsanado → en_revision → resuelto`

También se admite `en_revision → resuelto`. No se permite reapertura en este prototipo.
Cada transición genera un evento y un aviso en la misma transacción SQLite.
El operador confirma el cambio con un motivo; el modelo solo sugiere revisión.
La consulta de alertas es polling, no push; correo/SMS no están conectados.

## Correspondencia curricular

| Tarea | Operaciones | Ubicación |
|---|---|---|
| HT-01: Python en Visual Studio Code | HO-01, HO-02 | Apertura del proyecto, terminal, archivos y ejecución local; cuenta personal si el docente la solicita |
| HT-02: Entrenar ML | HO-03, HO-04 | `train.py`, gráficas y modelos |
| HT-03: Exportar e integrar | HO-05, HO-06, HO-07 | Biblioteca TM, Keras, SavedModel y `export_web.cjs` |
| HT-04: Herramientas IA | HO-08, HO-09, HO-10 | `vision.py`, `lite_infer.py`, `tinyml/` |

## Teachable Machine: uso y límite preciso

La interfaz usa la biblioteca oficial `@teachablemachine/image` para cargar y clasificar.
El ejemplo fue entrenado localmente con TensorFlow; **no fue entrenado en la interfaz TM**.
Para demostrar la plataforma TM, abrir el proyecto de imágenes estándar en el sitio oficial,
crear clases `legible` y `borroso`, usar `doc_000` a `doc_029` de cada carpeta para entrenar
y reservar `doc_030` a `doc_039`. Exportar a TensorFlow.js e importar la URL resultante.
Nunca subir documentos personales o municipales sin autorización.

## Exportaciones y consistencia

- Keras: `artifacts/priorizador.keras`.
- SavedModel: `artifacts/saved_model/`.
- TensorFlow.js: `web/modelo/model.json` y `weights.bin`.
- Lite float y entero int8: `artifacts/riesgo_*.tflite`.
- TinyML: `tinyml/model_data.h`, `normalizacion.h`, `priorizador.ino`.
- Preprocesamiento: `artifacts/metadata.json` y copia web.

La transferencia web recrea la arquitectura, transfiere pesos y serializa con TensorFlow.js.
Se recarga y compara con Python en ocho ejemplos; el resultado está en `paridad_web.json`.
No se declara que se utilizó la CLI `tensorflowjs_converter`.
No editar la normalización ni el orden de columnas sin revalidar todas las plataformas.
Para reconstruir el informe y el notebook se incluye `build_deliverables.py`;
esta utilidad adicional necesita Pandoc instalado en el sistema, además de las dependencias Python.

## Límites que deben explicarse al docente

- No se creó una cuenta Google ni se ejecutó dentro de un Colab autenticado del estudiante.
- No hay datos reales ni porcentajes demostrados de mejora en atención municipal.
- La vista web incluye gestión mediante la API cuando se abre desde FastAPI; los modelos de las otras pestañas se ejecutan localmente en el navegador.
- La API sí guarda estados, historial, alertas y feedback en SQLite.
- No hay carga documental productiva, OCR, firma digital, OIDC, MFA ni rate limiting.
- No se envían mensajes externos; no confundir alerta interna con entrega SMS.
- TinyML no fue compilado ni probado en una placa física; la arena es orientativa.
- El módulo curricular usa TF-IDF/coseno y requiere revisión humana, sin decisión de contratación.

## Fuentes técnicas

La fundamentación y las citas completas están distribuidas dentro del informe.
Consultar sus límites normativos y condiciones de piloto antes de usar datos personales.
