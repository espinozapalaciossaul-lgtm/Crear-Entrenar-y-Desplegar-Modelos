# Contrato y verificación

## Entregables

- Informe académico Markdown: caso, cinco preguntas, cuatro tareas, diez operaciones, esquemas y fuentes oficiales. El Word debe generarse con Pandoc.
- Implementación reproducible Python 3.11: datos sintéticos, entrenamiento TensorFlow, regresión simple, exportaciones Keras/SavedModel/TF.js/TFLite int8.
- Cuaderno Colab con archivos y comandos, API SQLite probada y demostrador web de inferencia local.
- Límites explícitos: no datos reales, no cuenta Google creada, no entrega SMS/correo, no placa física validada, no decisiones automatizadas de contratación.

## Inventario de QA web

| Control o afirmación | Comprobación |
|---|---|
| Modelo TF.js cargado | Botón habilitado, sin error de consola; predicción numérica con entradas válidas |
| Prioridad orientativa | Ventana 0 genera riesgo; ventana 365 genera ordinaria |
| Validación | Folios -1 bloquea envío; límites altos válidos producen salida finita |
| Pestañas | Selección y panel visible coherentes, vuelta a panel inicial |
| TM local | Carga modelo con biblioteca oficial; prueba imagen muestra dos probabilidades |
| Importar TM | Rechaza URL ajena al dominio y URL incompleta; exportación externa no se declara probada |
| Archivo de imagen | PNG de prueba se procesa; formato o tamaño inválidos presentan mensaje |
| Pantalla | 1280 px y 375 px sin desbordamiento; controles y avisos legibles |
| Fuentes | Enlace técnico abre destino esperado |
| Privacidad | No almacenamiento navegador ni envío a API, imágenes de ejemplo sintéticas |

## Límites de pruebas

Al abrir la aplicación desde FastAPI, la interfaz permite registrar y seguir expedientes con la API;
las pestañas de modelos siguen ejecutando inferencia en el navegador. El prototipo no es para producción.

## Verificación de la actualización

- Python 3.11: 11 pruebas aprobadas, con una advertencia de deprecación de dependencia.
- Navegador: registro, rechazo de credenciales, cambio de estado, actualización automática de dos alertas y rechazo de token inválido.
- Vista de 375 px sin desbordamiento horizontal; predicción local operativa.
- El cuaderno actualizado no se volvió a ejecutar completo; la evidencia siguiente corresponde a una versión anterior.

## Resultados históricos de verificación

- API y modelos: 10 pruebas automatizadas aprobadas; una advertencia de deprecación de dependencia.
- Notebook: 18 celdas de código ejecutadas en kernel local Python 3.11, cero errores; instalación pip omitida por dependencias ya presentes.
- Navegador local: predicción, riesgo/ordinaria, entrada negativa rechazada, pestañas, modelo visual, muestra nítida, archivo borroso, archivo inválido y URL ajena rechazados.
- Vista a 375 px: sin desbordamiento horizontal; regreso a escritorio verificado.
- Clasificación visual del archivo borroso reservado: aproximadamente 90.7 % para «borroso» en la biblioteca TM.
- Consola de la aplicación: sin errores JavaScript durante esos flujos.
- Enlace de documentación TensorFlow.js: navegación al destino oficial verificada.
- Vista alojada: predicción de 12.3 días simulados y carga/clasificación de muestra con la biblioteca TM verificadas después del despliegue.
- Word: 20 páginas A4 renderizadas y revisadas; diagramas y tablas conservados, filas sin división y fuentes en notas nativas con URL completa.
- Validación estructural del Word: `asi-validate` aprobado, sin incidencias.
- La coincidencia del cuaderno con aquella ejecución histórica no aplica a la versión actualizada.
