# Sistema automatizado de gestión documental y apoyo a la evaluación de currículos mediante machine learning

Trabajo final del curso PIAD-528 · Taller de Desarrollo de Aplicaciones con Machine Learning  
Carrera: Ingeniería de Software con Inteligencia Artificial · SENATI  
Estudiante: Saul Espinoza Palacios  
Instructor: [completar] · ID: [completar] · Sede: [completar]  
Caso académico: Municipalidad Provincial de Yau · Fecha: 11 de noviembre de 2026

## Resumen ejecutivo

Se desarrolla un prototipo académico de gestión de trámites que registra expedientes, valida sus metadatos, estima el tiempo restante mediante una red neuronal, sugiere revisar los casos con riesgo de superar una ventana de atención y mantiene un historial de estados con notificaciones en una bandeja ciudadana. La propuesta conserva la denominación «Municipalidad Provincial de Yau» del enunciado, sin atribuirle estadísticas, infraestructura o prácticas que no fueron proporcionadas. También incorpora una comparación curricular auxiliar para atender el título del trabajo, sin convertirla en un mecanismo automático de contratación.

El desarrollo cubre las cuatro tareas HT-01 a HT-04 y las diez operaciones HO-01 a HO-10 del cuadro programa. Se entregan código Python, un cuaderno autocontenido para Google Colab, modelos entrenados y exportados, una API con SQLite, un demostrador web de inferencia local, esquemas y evidencias de pruebas. La creación o el acceso a una cuenta Google debe realizarlo el estudiante; no se afirma haber creado una cuenta ni ejecutado el cuaderno dentro de su Colab.

El experimento utiliza 1 800 expedientes sintéticos y 80 imágenes sintéticas. La red obtiene un error absoluto medio de 1.218 días simulados sobre 360 observaciones reservadas, frente a 4.920 de la predicción constante y 3.760 de la regresión simple. Estos valores prueban el funcionamiento del pipeline, no una reducción real de las colas o los errores de la municipalidad.

## Tema

Implementación de un sistema automatizado de gestión documental y selección de currículos mediante machine learning en una municipalidad. El módulo principal resuelve el caso práctico de trámites; el módulo curricular se limita a organizar competencias y comparar texto anonimizado con requisitos de un puesto.

La discrepancia entre el título y el desarrollo del caso se resuelve con una arquitectura modular. Gestión documental, priorización y alertas constituyen el alcance obligatorio del prototipo; la evaluación curricular es una función complementaria y no sustituye las bases de una convocatoria ni el criterio de un comité.

## Objetivo

Desarrollar una aplicación práctica y verificable que utilice Python, TensorFlow y herramientas complementarias de inteligencia artificial para apoyar la gestión municipal. La implementación integra preparación de datos, entrenamiento, evaluación, exportación e inferencia, manteniendo revisión humana y diferenciando resultados experimentales de objetivos de mejora institucional.

- **Gestión documental:** registrar un expediente de prueba con tipo de trámite y metadatos validados, controlar sus estados y conservar un historial.
- **Machine learning:** comparar una línea base constante, una regresión lineal simple y una red neuronal para estimar días restantes.
- **Priorización asistida:** advertir cuando la estimación supera una ventana restante definida por un operador; no modificar automáticamente derechos u orden legal.
- **Comunicación:** ofrecer una bandeja interna consultable y un registro de feedback; diseñar la integración futura de correo o SMS sin afirmar entregas externas inexistentes.
- **Integración curricular:** aplicar Colab, Teachable Machine, OpenCV, TensorFlow.js, TensorFlow Lite y TinyML con evidencia y límites explícitos.
- **Responsabilidad:** proponer controles de privacidad, seguridad, salud ocupacional, accesibilidad y uso eficiente de recursos para una eventual implantación.

## Consideraciones

### Base documental y alcance de la investigación

Las fuentes de requisitos son el Word PIAD-528_TRABAJOFINAL y el cuadro programa adjuntos. La investigación técnica contrasta la propuesta con documentación oficial de Google Colab, TensorFlow, Teachable Machine, OpenCV y LiteRT; el marco peruano se fundamenta en textos normativos y publicaciones de la Autoridad Nacional de Protección de Datos Personales.

No se recibió un TUPA, un inventario de infraestructura, un historial de expedientes, una línea base de satisfacción ni datos de una convocatoria. Por ello, las categorías de trámites, las ventanas temporales, el cronograma, los controles organizativos y las metas del piloto se presentan como propuestas que deben validarse con la entidad, no como hechos constatados.

### Límites de ejecución y evidencia

| Elemento | Situación de esta entrega | Qué falta antes de producción |
|---|---|---|
| Cuenta Google y Colab | Cuaderno preparado; entrenamiento verificado en un entorno Python local equivalente | Acceso personal del estudiante y ejecución en su sesión Colab |
| Datos de trámites | 1 800 registros sintéticos, sin personas reales | Autorización, extracción, anonimización y validación del historial institucional |
| Gestión y alertas | API persistente, historial y bandeja interna funcionales | Identidad institucional, integración de canales y pruebas de entrega |
| Vista web | Inferencia real con TensorFlow.js, independiente de la API | Integrar la interfaz operativa con autenticación y API |
| Teachable Machine | Uso de su biblioteca oficial con un modelo local compatible; importador de exportaciones oficiales | Entrenar y exportar una sesión en la interfaz TM si el docente exige esa evidencia específica |
| TensorFlow Lite | Conversión float e int8 e inferencia verificadas en CPU | Medir en el dispositivo de destino |
| TinyML | Modelo int8, arreglo C, normalización y sketch preparados | Compilar, medir memoria, latencia y funcionamiento en placa física |
| Currículos | Similitud textual auxiliar, no persistente | Validar bases, evidencia de competencias, sesgos y revisión del comité |

El prototipo no se considera listo para operar con datos personales. Sus controles de demostración no acreditan cumplimiento normativo ni sustituyen una revisión jurídica, de seguridad y de procesos.

## Caso práctico

### Diagnóstico del problema y causas

El caso suministrado describe procesos manuales, colas, errores y falta de trazabilidad. El análisis propone investigar cuatro causas: registro duplicado o incompleto, derivación sin una cola visible, falta de información sobre carga y vencimientos, y comunicación insuficiente de observaciones al ciudadano.

| Problema del caso | Causa que debe verificarse | Intervención propuesta | Evidencia para el piloto |
|---|---|---|---|
| Esperas prolongadas | Acumulación de expedientes por área | Medir carga y estimar tiempo restante | Tiempos por etapa y cola diaria |
| Errores de procesamiento | Campos faltantes y entradas inconsistentes | Validaciones de rango y requisitos por trámite | Rechazos de validación y tasa de devolución |
| Poca transparencia | No hay historial accesible del expediente | Registro de eventos y consulta autorizada | Historial completo y pruebas de acceso |
| Comunicación tardía | Avisos manuales o sin seguimiento | Bandeja ciudadana y futuro outbox de canales | Eventos creados y entregas verificadas |
| Revisión documental lenta | Capturas borrosas o documentos ilegibles | Aviso de calidad OpenCV y clasificación visual | Revisión humana de falsos avisos |

La priorización no debe aprender directamente «a quién se atendió primero» si ese historial reproduce favoritismos o desigualdad. La propuesta estima una magnitud operativa y combina ese dato con reglas explícitas y revisables, manteniendo separados el riesgo estadístico, la urgencia normativa y la decisión del responsable.

### Requisitos funcionales y criterios de aceptación

| Código | Requisito implementado | Criterio de aceptación |
|---|---|---|
| RF-01 | Registrar expediente sintético | Entrada válida devuelve identificador y token; entrada fuera de rango devuelve 422 |
| RF-02 | Estimar días restantes | Modelo entrenado devuelve un número finito con orden y escala de variables compartidos |
| RF-03 | Sugerir revisión de prioridad | Comparación explícita entre estimación y ventana restante; aviso de revisión humana |
| RF-04 | Controlar estados | Se permiten solo las transiciones definidas; un salto inválido devuelve 409 |
| RF-05 | Mantener trazabilidad | Cada estado aceptado genera un evento en la misma transacción |
| RF-06 | Notificar estado | Cada evento genera un aviso disponible en la bandeja interna autorizada |
| RF-07 | Recoger feedback | Puntuación de 1 a 5 y comentario limitado; acceso con token del expediente |
| RF-08 | Revisar calidad de captura | OpenCV calcula nitidez y produce una imagen binarizada sin afirmar autenticidad |
| RF-09 | Ejecutar ML en web y Lite | Salidas comparadas con el modelo Python de referencia |
| RF-10 | Apoyar revisión curricular | Similitud textual sin decisión de contratar o descartar |

La persistencia local se implementa con SQLite para facilitar la ejecución académica. Para una implantación concurrente se propone PostgreSQL, almacenamiento documental separado, identidad institucional y un servicio de notificaciones con reintentos; estos componentes no se presentan como desplegados.

### Arquitectura y separación de responsabilidades

![Arquitectura propuesta: entrenamiento, API, datos e interfaces](./artifacts/arquitectura.png)

El entrenamiento y la inferencia son procesos separados. `train.py` prepara datos y publica artefactos versionados; `api.py` carga el modelo Keras para estimar; la vista web carga un modelo TF.js con los mismos pesos y metadatos, pero no consulta la base de la API.

- **Ciudadano:** consulta únicamente el expediente que puede acreditar mediante su token en el prototipo; en producción debe utilizarse una identidad adecuada al servicio y a su nivel de riesgo.
- **Mesa de partes:** registra, valida y deriva expedientes; el formulario de demostración no debe convertirse en una fuente de datos autorizada por sí solo.
- **Responsable del área:** revisa los casos de riesgo y documenta sus decisiones; el modelo nunca decide una resolución.
- **Administrador de datos:** controla diccionario, calidad, versiones y autorizaciones de uso del historial.
- **Responsable de seguridad y privacidad:** revisa accesos, incidentes, conservación y contratos con encargados antes del piloto.

### Flujo operativo, estados y notificaciones

El flujo comienza con el registro y la verificación de metadatos. Después se estima el tiempo restante, se genera una sugerencia de revisión y el operador conduce el expediente por estados permitidos. Cada transición crea un evento y un aviso interno dentro de una sola transacción.

![Estados del expediente y ruta de subsanación](./artifacts/estados.png)

El estado «observado» admite una subsanación y regreso a revisión; «resuelto» es terminal en la demostración. Una eventual reapertura o apelación exigiría un proceso nuevo aprobado por la entidad, no una transición improvisada en el sistema.

Las alertas implementadas son registros de bandeja interna disponibles para consulta. La API declara una consulta sugerida cada cinco segundos: no es WebSocket, SMS ni correo y no acredita que una persona haya leído el mensaje. Para canales externos se propone un outbox con identificador de evento, canal, estado de envío, intentos, próximo intento, proveedor y acuse de entrega.

En producción, el patrón outbox debe impedir que el cambio de estado se confirme sin crear el evento de notificación. El despachador debe utilizar idempotencia, retroceso de reintentos y una cola de fallos; los mensajes deben contener información mínima y un acceso seguro al expediente, no documentos sensibles en texto abierto.

### Modelo de datos y diccionario

![Modelo entidad-relación del prototipo persistente](./artifacts/datos.png)

| Campo de entrenamiento | Tipo y rango del experimento | Disponibilidad y uso |
|---|---|---|
| `id_sintetico` | Texto único SYN-xxxxx | Control de duplicados; no entra al modelo |
| `fecha_observacion` | Secuencia cronológica sintética | Define el orden del corte; no entra como predictor |
| `carga_area` | Entero de 0 a 80 | Pendientes en el momento de observar el caso |
| `folios` | Entero de 1 a 50 | Tamaño documental disponible al observar |
| `complejidad` | Entero de 1 a 3 | Escala académica que debe sustituirse por criterios aprobados |
| `dias_transcurridos` | Entero de 0 a 20 | Antigüedad conocida al hacer la estimación |
| `dias_restantes` | Real positivo | Etiqueta sintética; en datos reales solo se conoce tras resolución |
| `origen` | SINTETICO_NO_MUNICIPAL | Marca de procedencia; no entra al modelo |

El conjunto contiene una observación por expediente y no incorpora DNI, nombre, sexo, nacionalidad, discapacidad, salud, domicilio o preferencias políticas. En una implementación real, la identidad necesaria para prestar el servicio debe residir en un dominio de acceso separado del conjunto analítico.

No deben usarse como predictores la fecha de resolución, las acciones posteriores al momento de observación, la duración final ni una observación documental todavía desconocida. Si existen varias fotografías temporales del mismo expediente, se debe impedir que aparezca en entrenamiento y prueba a la vez y eliminar etiquetas no disponibles al momento del corte.

### HT-01 · Crea programas de Python en Google Colab

#### HO-01 · Crea cuenta y conoce el entorno de Google Colab

Colab es un servicio de notebooks alojados y sus recursos no son ilimitados ni garantizados; los archivos del runtime deben guardarse fuera de la máquina temporal si se requiere conservarlos. (Preguntas frecuentes de Google Colab[^u1]) Su documentación también distingue los notebooks guardados de los archivos y bibliotecas de cada máquina virtual. (Google Colab[^u1])

El estudiante debe acceder a su propia cuenta Google, abrir Colab, elegir «Subir notebook», seleccionar `Proyecto_Final_Yau_Colab.ipynb`, guardar una copia en Drive y ejecutar las celdas en orden. La creación de la cuenta, la aceptación de condiciones y la autenticación son acciones personales; la entrega no afirma haberlas realizado.

La primera parte del cuaderno identifica las celdas Markdown y de código, muestra la versión de Python y TensorFlow y enumera los dispositivos disponibles. El ejercicio funciona en CPU, sin exigir una GPU. El estudiante debe conservar una captura de su entorno y su notebook guardado si el instructor solicita evidencia de uso de la cuenta.

#### HO-02 · Usa recursos y archivos en Google Colab

El cuaderno crea carpetas `data`, `artifacts`, `web` y `tinyml`, genera un CSV, lo vuelve a leer y revisa filas, columnas, faltantes y duplicados. También incluye una opción desactivada por defecto para cargar un archivo propio de prueba, sin utilizar datos personales reales.

Las celdas instalan dependencias antes de importar TensorFlow, escriben los módulos legibles, ejecutan el entrenamiento, muestran los resultados, exportan modelos y empaquetan los artefactos. Al finalizar se puede descargar un ZIP; para conservar una sesión deben guardarse el notebook y los resultados necesarios, porque el runtime no es almacenamiento institucional. (Google Colab[^u1])

| Evidencia | Archivo o celda | Verificación esperada |
|---|---|---|
| Entorno | Celda «Entorno y recursos» | Versiones y dispositivos impresos |
| Lectura y escritura | CSV en `data` | 1 800 filas, identificador único, cero faltantes en datos generados |
| Análisis | Resumen de columnas | Rangos y procedencia sintética visibles |
| Conservación | Celda de empaquetado | ZIP con artefactos descargable por el estudiante |

### HT-02 · Crea y entrena modelos ML

#### HO-03 · Crea y entrena una red neuronal con Python y TensorFlow

Se formula una tarea de regresión: a partir de cuatro variables disponibles al observar el expediente, estimar días restantes. El experimento genera datos mediante una función conocida con ruido; el objetivo es comprobar el ciclo técnico, no descubrir un patrón municipal desconocido.

La generación utiliza semilla 528 y la siguiente relación artificial:

\[
y=\max(0.25,\ 2+0.18c+0.10f+2.3k-0.6a+\varepsilon)
\]

Aquí \(c\) es carga, \(f\) folios, \(k\) complejidad y \(a\) antigüedad. El ruido \(\varepsilon\) procede de una normal de media cero y desviación 1.4. La relación es deliberadamente simulada y no constituye una estimación administrativa o jurídica.

El corte cronológico reserva 1 080 filas para entrenamiento, 360 para validación y 360 para prueba. La media y desviación de las entradas se calculan solo con entrenamiento; los pesos se eligen con validación y la prueba no interviene en la selección de la época. En datos reales deben añadirse un corte de disponibilidad de etiquetas, una separación por expediente y validaciones temporales múltiples.

| Elemento | Implementación |
|---|---|
| Entrada | Cuatro variables normalizadas mediante estadísticas de entrenamiento |
| Red | Capa densa de 12 unidades ReLU y una salida lineal |
| Pérdida | Error cuadrático medio |
| Optimizador | Adam, tasa 0.008 |
| Entrenamiento | Hasta 200 épocas, minibatches y parada tras 22 épocas sin mejora suficiente |
| Selección | Se restauran los pesos con menor pérdida de validación |
| Resultado | Días restantes estimados, limitados a cero para la presentación |

La documentación oficial muestra el uso de capas densas, normalización y evaluación para problemas de regresión. (Tutorial de regresión de TensorFlow[^u2]) En esta entrega se usa un bucle explícito con `GradientTape` para hacer visible el cálculo de gradientes y reducir la dependencia de pools de ejecución en equipos pequeños.

![Curvas de entrenamiento y predicciones sobre prueba reservada](./artifacts/evaluacion.png)

La predicción de la red se compara con una ventana restante definida por el operador: si la estimación es mayor, se devuelve «revisar_alta»; en caso contrario, «ordinaria». Es una regla de demostración, no una clasificación legal, un cálculo de urgencia clínica ni una probabilidad calibrada de incumplimiento.

El experimento de riesgo usa, únicamente para evaluación sintética, una ventana total de 15 días simulados menos la antigüedad. Esta simplificación no incorpora días hábiles, feriados, suspensiones o ampliaciones y nunca debe sustituir el motor de plazos aprobado con el TUPA y el área legal.

#### HO-04 · Implementa y grafica regresión lineal simple

La regresión simple utiliza únicamente `carga_area` para estimar días restantes. Se construye con una entrada normalizada y una capa densa de una unidad, equivalente a \(\hat{y}=wz+b\), donde \(z=(c-\mu_c)/\sigma_c\); su función es actuar como una línea base educativa e interpretable. (Regresión lineal simple con Keras[^u2])

El archivo `regresion_simple.png` representa la nube de observaciones reservadas y la recta estimada. La dispersión alrededor de la recta es esperable: folios, complejidad, antigüedad y ruido también afectan la etiqueta sintética, pero no están incluidos en este modelo univariado.

![Regresión lineal simple entre carga y días restantes simulados](./artifacts/regresion_simple.png)

La comparación no se utiliza para afirmar que las redes neuronales siempre sean superiores. En un piloto se deben contrastar también regresión múltiple, modelos de árboles y reglas operativas simples, y elegir la alternativa que justifique su complejidad con datos reales, estabilidad e interpretabilidad.

### HT-03 · Exporta e integra modelos de Machine Learning

#### HO-05 · Conoce y usa Teachable Machine

Teachable Machine permite reunir ejemplos por clases, entrenar y probar modelos de imágenes, audio o poses, y exportarlos para otros proyectos. (Teachable Machine[^u3]) Su biblioteca de imágenes ofrece `tmImage.load` para cargar un modelo y sus metadatos y `predict` para clasificar una imagen, video o canvas. (Biblioteca oficial de imágenes[^u4])

La aplicación web usa esa biblioteca para cargar un clasificador visual compatible y clasificar una imagen sintética. El modelo de ejemplo se entrenó localmente con TensorFlow y no se presenta como una exportación obtenida desde la interfaz de Teachable Machine. Además, la aplicación acepta una URL de modelo alojado en el dominio oficial, valida su formato y carga su `model.json` y `metadata.json`.

La demostración local contiene dos clases, «legible» y «borroso», con 60 imágenes de entrenamiento y 20 de prueba. Las imágenes de ambas clases derivadas del mismo documento sintético permanecen en el mismo subconjunto. La exactitud reservada es 100.0 % en esta tarea artificial y no permite estimar el rendimiento sobre documentos municipales.

Si el docente requiere evidencia de entrenamiento en la interfaz TM, el estudiante debe abrir el proyecto de imágenes estándar, crear las dos clases, cargar solo las 30 primeras imágenes de cada carpeta y reservar las diez últimas. Después debe entrenar, probar con las reservadas y exportar a TensorFlow.js; no debe publicar documentos personales ni presentar una captura de esta aplicación local como prueba de la interfaz TM.

| Paso demostrable | Evidencia incluida | Límite |
|---|---|---|
| Clasificar con API oficial | Vista «Revisión visual · TM» | Modelo local, no entrenamiento TM web |
| Cargar metadatos y pesos | Carpeta `web/visual` | Arquitectura pequeña de demostración |
| Integrar exportación oficial | Campo de URL y función `tmImage.load` | Requiere una exportación propia válida para verificarla |
| Probar una imagen | Botón de imagen sintética y carga PNG/JPEG | No es autenticación documental |

#### HO-06 · Exporta Modelo de Machine Learning con Python

El entrenamiento guarda `priorizador.keras`, `regresion_simple.keras` y un SavedModel. También guarda `metadata.json`, que fija el orden de variables, la escala, los rangos, la versión y el hash del CSV utilizado. Un archivo de modelo sin su preprocesamiento no es suficiente para reproducir inferencias.

La exportación web transfiere pesos y arquitectura equivalentes a TensorFlow.js y utiliza su serializador oficial para escribir `model.json` y `weights.bin`. Después recarga los artefactos y contrasta ocho ejemplos con Python, con una diferencia máxima observada de 0.00000191 días. No se declara que se ejecutó `tensorflowjs_converter`: se empleó una transferencia explícita de arquitectura y pesos seguida de serialización y validación.

La documentación oficial también ofrece el convertidor `tensorflowjs_converter`, cuyos resultados incluyen topología JSON y archivos binarios de pesos. (Guía oficial de conversión a TensorFlow.js[^u5]) Para modelos Keras convertidos se utiliza `tf.loadLayersModel`, mientras que otros modelos convertidos pueden requerir `tf.loadGraphModel`. (TensorFlow.js[^u5])

La entrega conserva un resultado de paridad y archivos de metadatos junto al modelo. Para producción se propone un registro de modelos con versión aprobada, fecha de entrenamiento, procedencia de datos, responsable, métricas, firma o hash del artefacto y procedimiento de reversión a la versión anterior.

#### HO-07 · Usa modelo ML exportado y lee con TensorFlowJS para web

La vista web ejecuta un modelo real en el navegador, no una fórmula presentada como predicción de red neuronal. Carga `web/modelo/model.json`, aplica la normalización compartida, crea un tensor de forma `[1,4]`, obtiene la salida y libera los tensores temporales.

La interfaz presenta los rangos admitidos y bloquea valores inválidos. Expone la estimación, la ventana de demostración y una acción de revisión humana; también indica que no se conecta con la API persistente. El uso de `tf.loadLayersModel` y de archivos de pesos separados sigue el contrato de carga descrito por TensorFlow.js. (TensorFlow.js[^u5])

Los campos de la demostración permanecen en memoria y no se guardan en almacenamiento del navegador. Las bibliotecas y fuentes se descargan de CDN, por lo que el primer acceso requiere conectividad; la entrega no promete funcionamiento offline completo.

### HT-04 · Usa herramientas de IA para integrarlo al desarrollo de software

#### HO-08 · Conoce y crea aplicaciones Python usando OpenCV

`vision.py` es una aplicación de línea de comandos que valida tamaño y formato básico, carga una imagen, la convierte a escala de grises, calcula la varianza del Laplaciano y escribe una versión binarizada. El umbral de nitidez 80 es un valor de demostración que debe calibrarse con capturas reales, resolución y condiciones de iluminación.

La binarización adaptativa calcula umbrales locales y puede ser útil cuando la iluminación no es uniforme; OpenCV permite métodos basados en media o ponderación gaussiana. (Documentación de umbralización de OpenCV[^u6]) El módulo implementado no reconoce texto, no verifica la vigencia de un documento y no certifica autenticidad.

```bash
python vision.py data/imagenes/legible/doc_000.png --salida captura_procesada.png
```

El entrenamiento genera 40 capturas nítidas y 40 versiones borrosas y guarda sus métricas en `artifacts/calidad_imagen.csv`. Una prueba automatizada comprueba que el promedio de nitidez de la clase nítida supera al de la clase borrosa; esto verifica el procedimiento, no su sensibilidad sobre una población documental real.

Para producción se propone un flujo de captura, antivirus, cuarentena, revisión de formato, almacenamiento cifrado y asociación al expediente. La extracción OCR, la firma digital y la comprobación de requisitos no forman parte de la implementación actual y deben tratarse como componentes independientes.

#### HO-09 · Conoce la utilidad de TensorFlow Lite

TensorFlow ofrece un conversor que produce modelos Lite a partir de modelos Keras, SavedModel o funciones concretas. (TFLiteConverter[^u7]) La entrega congela las variables de la función de inferencia y convierte la red a un FlatBuffer float y otro con entrada, pesos y salida int8; utiliza datos de entrenamiento representativos para la calibración, sin calibrar con el conjunto de prueba.

`lite_infer.py` aplica el mismo preprocesamiento, cuantiza la entrada usando escala y punto cero del tensor, ejecuta el intérprete y des-cuantiza la salida. La verificación compara 100 ejemplos reservados frente al modelo TensorFlow; los errores de conversión no deben confundirse con el error del modelo respecto a la etiqueta.

| Artefacto | Tamaño real | Diferencia máxima frente a TensorFlow |
|---|---|---|
| Modelo Lite float | 1580 bytes | 0.00000381 días |
| Modelo Lite int8 | 1864 bytes | 0.11166 días |

En esta red diminuta el archivo int8 es mayor que el float, porque el tamaño total también incluye metadatos y estructuras de cuantización. Por tanto, no se afirma una reducción de tamaño; el valor de esta variante es demostrar inferencia entera y preparar el camino para un dispositivo restringido.

#### HO-10 · Conoce la utilidad de TinyML

LiteRT para microcontroladores contempla entrenar un modelo pequeño, convertirlo al formato adecuado, incorporarlo como arreglo C y ejecutar inferencia con una biblioteca C++; utiliza un subconjunto de operaciones y no admite entrenamiento en el dispositivo. (LiteRT para microcontroladores[^u8]) Por ello, se propone probar la arquitectura, la memoria y las operaciones sobre el hardware elegido antes de considerar un despliegue físico.

La carpeta `tinyml` contiene el modelo int8 convertido a `model_data.h`, las constantes de normalización y un sketch orientativo para Arduino Nano 33 BLE Sense. El código configura operaciones de capas densas y ReLU, cuantiza cuatro entradas, invoca el intérprete e imprime salida y latencia por el puerto serie.

La reserva de arena de 16 KiB es una hipótesis inicial del sketch, no una medición. La documentación explica que el tamaño requerido depende del modelo y puede necesitar determinación experimental. (Inicio con microcontroladores[^u9])

No se dispone de evidencia de compilación o ejecución en placa física. Para cerrar esta operación de forma presencial se debe instalar una distribución compatible de TFLite Micro, ajustar los encabezados, compilar, comprobar `AllocateTensors`, medir memoria y latencia y contrastar la salida con `lite_infer.py`.

TinyML es una extensión curricular opcional para este caso: no es necesario colocar un microcontrolador en una municipalidad para gestionar expedientes. Un servidor o navegador es más natural para el flujo administrativo; un dispositivo embebido solo debe incorporarse si existe un caso de uso útil, como una señalización local o una captura asistida que no identifique personas.

### Evaluación curricular auxiliar

El endpoint `/curriculos/similitud` transforma dos textos anonimizados mediante TF-IDF y calcula similitud coseno. Una entrada representa requisitos del puesto y la otra competencias declaradas; la respuesta identifica expresamente que se requiere revisión humana y no almacena el texto recibido en SQLite.

El resultado no acredita experiencia, títulos, aptitud o elegibilidad. El módulo tampoco extrae información de archivos PDF ni implementa un proceso completo de recursos humanos; es una función auxiliar que atiende el título del enunciado sin ampliar indebidamente el caso principal.

La propuesta excluye nombre, fotografía, edad, sexo, DNI y otros atributos ajenos a las competencias. El comité debe fijar requisitos objetivos, revisar documentos originales por canales autorizados, permitir correcciones y documentar la decisión. El derecho al tratamiento objetivo y sus condiciones deben revisarse dentro del marco de la Ley 29733; la excepción al consentimiento de una entidad pública no equivale a autorizar cualquier uso de datos. (Ley 29733, artículos 14 y 23[^u10])

### Resultados experimentales y pruebas

Los resultados siguientes provienen de la ejecución local del código entregado con semilla 528. No son resultados de Colab autenticado, de una municipalidad real ni de un estudio de impacto; el archivo `resultados.json` conserva los valores completos y los metadatos incluyen el hash del CSV.

| Modelo | MAE, días simulados | RMSE, días simulados | R² |
|---|---|---|---|
| Constante: media de entrenamiento | 4.920 | 6.079 | -0.006 |
| Regresión lineal simple | 3.760 | 4.587 | 0.427 |
| Red neuronal de cuatro entradas | 1.218 | 1.519 | 0.937 |

La red reduce el error frente a las dos líneas base en un conjunto creado con una relación conocida. Esto confirma que el pipeline puede aprender y recuperar esa estructura artificial; no demuestra que la misma arquitectura sea la mejor con datos institucionales.

La detección de riesgo de superar una ventana simulada produce 290 verdaderos positivos, 15 falsos positivos, 6 falsos negativos y 49 verdaderos negativos. La precisión es 95.08 %, el recall 97.97 % y el F1 96.51 %; dado el predominio de casos positivos y el origen sintético de las etiquetas, no deben emplearse como un umbral institucional aprobado.

Las pruebas de la API verifican autenticación de operador, protección del seguimiento, rangos, campos extra no admitidos, estados inválidos, historial, alertas, feedback, comparación curricular y existencia de modelos. También se verifica que la red supere la constante en el experimento, la paridad Lite y la separación de nitidez de imágenes; el resumen real es **10 passed, 1 warning in 4.13s**.

La prueba del flujo completo registra un expediente y lo conduce por «en_revision», «observado», «subsanado», «en_revision» y «resuelto». Deben existir seis eventos y seis avisos contando el registro inicial; una reapertura posterior debe rechazarse en esta máquina de estados.

También se ejecutaron las 18 celdas de código del cuaderno en un kernel local Python 3.11, sin errores y omitiendo únicamente la reinstalación de dependencias ya presentes. Esta verificación consta en `verificacion_notebook.json` y no se presenta como una ejecución dentro del servicio Google Colab.

### Seguridad, protección de datos y transparencia

La ANPD informa que el nuevo reglamento de la Ley 29733, aprobado mediante el Decreto Supremo 016-2024-JUS, entró en vigencia el 31 de marzo de 2025. (Autoridad Nacional de Protección de Datos Personales[^u11]) El análisis del proyecto utiliza ese marco y no se limita al reglamento anterior.

La Ley 29733 contempla que no se requiera consentimiento en determinados tratamientos necesarios para el ejercicio de competencias de entidades públicas; ello no elimina las demás obligaciones ni habilita reutilizaciones incompatibles. (Ley 29733, artículo 14[^u10]) Como control del proyecto, se exige identificar la base aplicable, informar el tratamiento y separar el uso administrativo de cualquier uso adicional de investigación o entrenamiento.

| Riesgo o deber | Control propuesto | Estado del prototipo |
|---|---|---|
| Acceso indebido | OIDC, permisos por rol y área, MFA para personal privilegiado | Token de operador por variable de entorno; sin identidad institucional |
| Consulta ajena de expedientes | Autorización por expediente, tokens de alta entropía, límites de intentos | Token aleatorio y hash SHA-256; sin rate limiting |
| Exposición documental | Cifrado, antivirus, separación de almacenamiento y gestión de claves | No se almacenan documentos reales |
| Pérdida de datos | Copias cifradas y restauraciones probadas con RPO/RTO aprobados | SQLite local; no se acredita respaldo productivo |
| Auditoría | Actor individual, hora sincronizada, bitácora protegida y revisión | Eventos transaccionales; actor de operador genérico |
| Uso desproporcionado | Minimización, retención por finalidad y acceso separado para analítica | Variables sintéticas, sin identidad personal |
| Incidente | Procedimiento de detección, análisis, contención y notificación cuando corresponda | No hay centro de monitoreo implementado |
| Modelo inadecuado | Versionado, validación, revisión humana y reversión | Metadatos y pruebas locales; sin aprobación institucional |

El reglamento exige controles documentados de acceso, autenticación, privilegios y revisión de seguridad, además de trazabilidad y un documento de seguridad. (Decreto Supremo 016-2024-JUS, artículos 46 y 47[^u12]) También regula la designación del Oficial de Datos Personales y los incidentes que deben notificarse bajo sus condiciones; el procedimiento institucional debe revisar cuidadosamente los supuestos y no aplicar un plazo genérico a todo evento menor. (Decreto Supremo 016-2024-JUS, artículos 34 y 37[^u12])

La transparencia debe coexistir con la protección de información personal: el TUO de la Ley 27806 contempla excepciones respecto a datos cuya publicidad invada la intimidad. (TUO de la Ley 27806, artículo 17.5[^u13]) La propuesta publica indicadores agregados y mantiene el detalle de cada expediente en un canal autorizado; no crea un listado público de solicitantes ni de currículos.

Los plazos administrativos no deben inferirse de los tiempos del dataset. Por ejemplo, el TUO consultado establece reglas específicas para solicitudes de acceso a información, con un máximo ordinario de diez días hábiles y condiciones particulares ante imposibilidad material; esto no implica que todos los trámites compartan ese plazo. (TUO de la Ley 27806, artículo 11[^u13]) Cada tipo debe parametrizarse con la norma y el procedimiento vigentes que corresponda.

Antes de usar datos reales se exige una revisión de finalidad, derechos, encargados, transferencias, conservación y exposición de información. Los servicios gratuitos de aprendizaje no deben recibir expedientes reales por comodidad: toda carga en un servicio externo requiere un análisis y una autorización institucional pertinentes.

### Calidad, seguridad y salud en el trabajo y ambiente

- **Calidad del software:** mantener validaciones de entrada, pruebas automatizadas, revisión de cambios y aceptación por usuarios; no confundir un test que pasa con un proceso administrativo correcto.
- **Ergonomía:** adecuar postura, pantalla, iluminación, pausas y alternancia de tareas según el plan de seguridad y salud de la entidad; evaluar carga mental y no trasladar toda la presión de la cola al operador.
- **Seguridad de equipos:** evitar cables expuestos, sobrecarga eléctrica y manipulación improvisada de hardware; la instalación física debe estar a cargo de personal competente.
- **Inclusión:** mantener un canal asistido para ciudadanos sin conectividad o habilidades digitales y revisar accesibilidad de formularios y mensajes.
- **Ambiente:** aprovechar equipos existentes, entrenar modelos pequeños, evitar GPU sin necesidad y medir el consumo y las impresiones antes de afirmar ahorros.
- **Residuos electrónicos:** prolongar vida útil y derivar el descarte a los procedimientos autorizados; TinyML no justifica adquirir hardware sin un caso de uso.

Estas medidas son propuestas preventivas del proyecto. No se realizó una inspección de puestos, una evaluación ocupacional ni una medición de energía o papel de la municipalidad.

### Implementación, cronograma y gestión del cambio

| Semana propuesta | Actividad | Responsable propuesto | Criterio de cierre |
|---|---|---|---|
| Primera | Levantamiento de flujos, TUPA, roles y línea base | Dueño del proceso y mesa de partes | Flujo validado y datos autorizados |
| Segunda | Extracción, diccionario y revisión de calidad | TI y responsable de datos | Etiquetas y cortes temporales documentados |
| Tercera | Entrenamiento y evaluación con datos permitidos | Equipo de desarrollo | Comparación con líneas base y errores analizados |
| Cuarta | Integración de estados, identidad y notificaciones | TI y seguridad | Pruebas técnicas y de permisos aprobadas |
| Quinta | Piloto en paralelo, sin resolver automáticamente | Área piloto y responsables de atención | Incidencias y feedback revisados |
| Sexta | Ajustes, aprobación y plan de soporte | Dirección y responsables del proceso | Decisión documentada de desplegar, limitar o detener |

El cronograma es orientativo y no constituye una cotización o compromiso institucional. El piloto debe comenzar en modo sombra: el sistema genera estimaciones, pero las decisiones siguen el procedimiento habitual mientras se comparan resultados y se revisan errores.

La aceptación del personal requiere formación por rol, participación en las pantallas y reglas, manual breve de estados y un referente por área. Se propone medir tareas completadas, errores de registro y solicitudes de soporte, sin transformar métricas de uso en vigilancia individual o sanciones automáticas.

### Riesgos y sostenibilidad de la solución

| Riesgo | Tratamiento propuesto | Señal para detener o limitar |
|---|---|---|
| Datos incompletos o etiquetas erróneas | Auditoría de muestras y validación con responsables | No puede reconstruirse el momento de observación |
| Cambio de procesos | Versionar procedimientos y revalidar modelo | Error sistemático tras cambio de TUPA o flujo |
| Sesgo de atención | Revisar resultados por área, canal y barreras de acceso con base legítima | Un grupo recibe sistemáticamente peor servicio |
| Automatización excesiva | Mostrar límites y permitir corrección documentada | Operadores aceptan sugerencias sin revisar |
| Caída tecnológica | Procedimiento de contingencia y reconciliación | No puede registrarse o recuperarse un expediente |
| Costo de operación | Medir recursos y soporte con infraestructura existente | El modelo no aporta utilidad frente a reglas simples |

El monitoreo debe incluir error de predicción, rangos de entrada, tasa de sugerencias de riesgo, desacuerdos del operador y estabilidad por tipo de trámite. Se propone revisar mensualmente los indicadores del piloto y reentrenar solo cuando existan datos suficientes y una validación que justifique sustituir el modelo vigente.

## Preguntas guías

### ¿Cuáles son los principales trámites que generan más retrasos y frustración entre los ciudadanos en la municipalidad?

No puede identificarse un ranking real con los archivos proporcionados. Licencias, certificados, reclamos y acceso a información son categorías ilustrativas del prototipo, no un diagnóstico comprobado de Yau.

Se propone recolectar una línea base por tipo de trámite: volumen, tiempo de espera inicial, tiempo total, porcentaje fuera de plazo, devoluciones y reclamos. Con esos datos se debe construir un Pareto de volumen y retrasos, cruzarlo con impacto ciudadano y validar causas con observación del proceso y entrevistas.

La prioridad del piloto debe definirse por evidencia y factibilidad, no por intuición. Un trámite con poco volumen pero alto riesgo de afectación de derechos puede requerir atención distinta de uno masivo y sencillo.

### ¿Qué datos históricos son necesarios para entrenar el modelo y cómo se pueden recolectar de manera efectiva?

Se necesitan identificador seudonimizado, tipo de trámite, unidad responsable, fecha de ingreso, transiciones, fecha de observación, carga del área en ese momento, cantidad de folios y otros atributos disponibles a esa fecha. La etiqueta debe construirse con la resolución posterior o, si corresponde, con una técnica que trate expedientes todavía no resueltos en lugar de descartarlos sin análisis.

La recolección propuesta combina exportaciones autorizadas de los sistemas existentes con digitación controlada de una muestra de libros de mesa de partes. Debe emplearse un diccionario único, una revisión de duplicados, formatos normalizados y contraste de una muestra con la fuente administrativa.

No deben copiarse datos a Colab antes de revisar finalidad, permisos, encargados y minimización. La excepción al consentimiento para el ejercicio de competencias públicas no elimina esas responsabilidades ni autoriza por sí sola un nuevo uso de entrenamiento. (Ley 29733[^u10])

### ¿Qué métricas se utilizarán para evaluar la efectividad del sistema de machine learning implementado?

El componente predictivo debe evaluarse con MAE y RMSE en días, R² como indicador complementario y errores por tipo de trámite, área y periodo. La alerta de riesgo debe incluir precisión, recall, F1 y matriz de confusión, además de la prevalencia de la clase y el costo operativo de falsos avisos u omisiones.

La efectividad del proceso requiere indicadores distintos: mediana y percentil 90 del tiempo total, espera por etapa, porcentaje fuera del plazo aplicable, devoluciones, resolución en primer contacto y satisfacción con tasa de respuesta. La notificación se debe evaluar por latencia de disponibilidad, intentos y entrega confirmada por canal; crear un registro interno no equivale a una entrega SMS.

| Indicador del piloto | Fórmula o unidad | Criterio propuesto, no resultado |
|---|---|---|
| Error de tiempo | Promedio de \(\lvert y-\hat y\rvert\) | Superar una línea base operativa en prueba temporal |
| Casos fuera de plazo | Casos vencidos / casos evaluables | Mejorar sin perjudicar derechos ni otros trámites |
| Latencia de bandeja | Tiempo evento-aviso disponible | Medir percentil 95 y definir objetivo con TI |
| Trazabilidad | Transiciones válidas con evento / total | 100 % en las operaciones del sistema |
| Satisfacción | Puntuación y distribución con tasa de respuesta | Comparación con línea base y sesgo de no respuesta |

Una reducción de tiempos solo puede atribuirse a la intervención con un diseño de comparación adecuado, periodos comparables y control de cambios de carga o personal. No se asigna en este informe un porcentaje de mejora municipal inexistente.

### ¿Cómo se garantizará la aceptación y uso del nuevo sistema por parte del personal de la municipalidad?

No existe una garantía absoluta de adopción. Se propone involucrar a mesa de partes y áreas resolutoras desde el diseño, ensayar tareas reales anonimizadas, registrar obstáculos y adaptar la solución al flujo aprobado antes de desplegarla.

La capacitación debe distinguir registrar, observar, subsanar, resolver y revisar una alerta del modelo. El operador necesita entender qué significa una estimación, cuándo ignorarla con motivo documentado y cómo reportar un error, sin temor a que el sistema sustituya su responsabilidad profesional.

El piloto en paralelo, una mesa de ayuda, referentes por área y retroalimentación semanal permiten corregir problemas sin interrumpir la atención. La decisión de ampliar el uso debe basarse en desempeño, seguridad y aceptación documentados.

### ¿Qué mecanismos de feedback se establecerán para ajustar el sistema según la experiencia del ciudadano y del personal?

El prototipo incluye una valoración de 1 a 5 y comentario limitado vinculados al expediente autorizado. Para el piloto se propone complementar esa señal con encuestas breves accesibles, entrevistas y registro de incidencias del personal, advirtiendo que no se deben escribir datos sensibles innecesarios.

Cada reporte debe clasificarse en fallo técnico, regla del trámite, calidad de datos, comunicación o predicción inadecuada. La mejora de una pantalla, una regla o un procedimiento puede ser más útil que reentrenar una red; el feedback no debe convertirse automáticamente en una etiqueta de entrenamiento.

Se propone un ciclo semanal de revisión, decisión, cambio, prueba y comunicación de cierre. Las quejas o solicitudes de derechos deben mantener sus canales institucionales y no quedar sustituidas por la encuesta de satisfacción.

## Consideraciones para el entregable

### Matriz de cobertura de tareas y operaciones

| Tarea | Operación del cuadro programa | Evidencia verificable en la entrega |
|---|---|---|
| HT-01 | HO-01: Crea cuenta y conoce el entorno de Google Colab | Guía y notebook; creación/acceso de cuenta pendiente del estudiante |
| HT-01 | HO-02: Usa recursos y archivos en Google Colab | Celdas de entorno, CSV, análisis y descarga de artefactos |
| HT-02 | HO-03: Crea y entrena una red neuronal con Python y TensorFlow | `train.py`, modelo Keras, curvas y resultados de prueba |
| HT-02 | HO-04: Implementa y grafica regresión lineal simple | Modelo de una entrada y `regresion_simple.png` |
| HT-03 | HO-05: Conoce y usa Teachable Machine | Biblioteca oficial operativa, modelo local compatible e importador; interfaz TM externa no ejecutada |
| HT-03 | HO-06: Exporta Modelo de Machine Learning con Python | Keras, SavedModel, JSON de metadatos y conversiones Lite |
| HT-03 | HO-07: Usa modelo ML exportado y lee con TensorflowJS para web | Exportación, recarga, ocho pruebas de paridad y demostrador |
| HT-04 | HO-08: Conoce y crea aplicaciones Python usando OpenCV | `vision.py`, imágenes sintéticas y tabla de nitidez |
| HT-04 | HO-09: Conoce la utilidad de Tensorflow Lite | Float/int8, `lite_infer.py` y paridad en 100 ejemplos |
| HT-04 | HO-10: Conoce la utilidad de TinyML | Modelo C, normalización y sketch; prueba física pendiente |

La matriz diferencia conocimiento, implementación y validación externa. No se marca como ejecutada una actividad que exige la cuenta del estudiante, una sesión real en la plataforma TM o una placa física no disponible.

### Guion de demostración para la sustentación

- **Problema y alcance:** explicar las ineficiencias del caso y la diferencia entre el módulo de trámites y el módulo curricular auxiliar.
- **Datos:** abrir el CSV, mostrar `origen`, revisar columnas y aclarar que son datos sintéticos.
- **Entrenamiento:** presentar los subconjuntos, la normalización y las curvas, comparando las tres alternativas.
- **Regresión simple:** mostrar la recta carga-tiempo y explicar qué variables quedan fuera.
- **Integración web:** cambiar carga y ventana restante y verificar que el modelo ejecuta una nueva inferencia.
- **Teachable Machine y OpenCV:** clasificar el ejemplo con la biblioteca oficial y ejecutar la herramienta Python; distinguir nitidez de autenticidad.
- **Proceso y alertas:** ejecutar las pruebas o usar `/docs` de FastAPI para registrar, observar, subsanar y resolver un expediente.
- **Lite y TinyML:** mostrar la inferencia int8, tamaños reales y sketch, aclarando que no hay prueba física de la placa.
- **Responsabilidad:** cerrar con privacidad, revisión humana, límites y condiciones para un piloto.

### Conclusiones y condiciones de aprobación

El desarrollo demuestra el ciclo completo de un modelo educativo: preparación de datos, entrenamiento, comparación, exportación y ejecución en Python, navegador y Lite. La API implementa un flujo persistente con estados controlados, historial y bandeja de alertas; la interfaz alojada se limita a demostrar inferencias y no sustituye la aplicación operativa.

Las cuatro tareas y las diez operaciones se desarrollan con archivos y explicaciones verificables. Las evidencias que requieren acciones externas quedan delimitadas: cuenta y ejecución Colab del estudiante, entrenamiento en la interfaz TM si se exige, y validación física del sketch TinyML.

La implantación municipal requiere datos autorizados, reglas de plazos y flujos validadas, seguridad productiva y un piloto en paralelo con métricas reales. La mejora de atención y transparencia es el propósito de la propuesta, no un resultado ya acreditado por el experimento sintético.


[^u1]: Preguntas frecuentes de Google Colab. URL: <https://research.google.com/colaboratory/faq.html>

[^u2]: Tutorial de regresión de TensorFlow. URL: <https://www.tensorflow.org/tutorials/keras/regression>

[^u3]: Teachable Machine. URL: <https://teachablemachine.withgoogle.com/>

[^u4]: Biblioteca oficial de imágenes. URL: <https://github.com/googlecreativelab/teachablemachine-community/tree/master/libraries/image>

[^u5]: Guía oficial de conversión a TensorFlow.js. URL: <https://www.tensorflow.org/js/guide/conversion>

[^u6]: Documentación de umbralización de OpenCV. URL: <https://docs.opencv.org/4.13.0/d7/d4d/tutorial_py_thresholding.html>

[^u7]: TFLiteConverter. URL: <https://www.tensorflow.org/api_docs/python/tf/lite/TFLiteConverter>

[^u8]: LiteRT para microcontroladores. URL: <https://developers.google.com/edge/litert/microcontrollers/overview>

[^u9]: Inicio con microcontroladores. URL: <https://developers.google.com/edge/litert/microcontrollers/get_started>

[^u10]: Ley 29733, artículos 14 y 23. URL: <https://www.sat.gob.pe/Transparenciav3/Portals/0/Docs/NormasOtrasEntidades/LEY%20N%2029733.pdf>

[^u11]: Autoridad Nacional de Protección de Datos Personales. URL: <https://www.gob.pe/institucion/anpd/campa%C3%B1as/128319-nuevo-reglamento-de-proteccion-de-datos-personales>

[^u12]: Decreto Supremo 016-2024-JUS, artículos 46 y 47. URL: <https://www.sat.gob.pe/TransparenciaV3/Portals/0/Docs/NormasOtrasEntidades/DecretoSupremo016-2024-JUS_ReglamentoLey29733_LeyProteccionDatosPersonales.pdf>

[^u13]: TUO de la Ley 27806, artículo 17.5. URL: <https://www.transparencia.gob.pe/normas/TUOLey27806.pdf>