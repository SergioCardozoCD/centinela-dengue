# Bitácora de IA · Proyecto Centinela · Fase 3

Continúa las bitácoras de la Fase 1 (`bitacora/bitacora-ia.md`, entradas E-1 a E-13) y de la Fase 2 (`bitacora/bitacora-ia-fase2.md`, E-14 a E-23). Se documentan las interacciones que cambiaron una decisión técnica: diseño del pipeline, entrenamiento en GPU, exportación, despliegue, un error resuelto o una cifra corregida. A la IA no se le compartieron microdatos ni registros individuales.

## 1. Datos de la entrega

| Campo | Detalle |
| --- | --- |
| **Integrantes** | Sergio Alexander Cardozo Ovadia · Cesar Augusto Coy Velandia |
| **Proyecto** | Centinela del Dengue: alerta temprana de brotes por municipio en Colombia |
| **Fase** | Fase 3 · «De Colab al Cafetal»: pipeline, GPU y despliegue |
| **Primer identificador de esta fase** | E-24 |
| **Cuaderno** | `centinela_fase3.ipynb` (corrida definitiva del 3 de diciembre con «Reiniciar y ejecutar todo», 42 celdas) y `auditoria_E37_vram.ipynb` (reproducción de la auditoría) |
| **Fecha de entrega** | 2026-12-04 |

## 2. Declaración de uso de IA

### Declaración de uso (la firma cada integrante)

Quienes firman declaran que durante esta fase usaron las siguientes herramientas de IA generativa:

- **Claude (Anthropic) · Claude Opus 5.5 (`claude-opus-5-5`)** → como asistente de programación y redacción, bajo la dirección del equipo: para leer el instructivo de la Fase 3 en el repositorio del docente; escribir, probar en CPU con datos sintéticos y depurar las celdas del cuaderno (pipeline, aumento, precisión mixta, CUDA OOM, checkpoints, exportación, cuantización y API); revisar las salidas y figuras de cada corrida en Colab; y proponer los borradores de las lecturas del cuaderno, de esta bitácora y del informe técnico.

**Trabajo del equipo.** El equipo dirigió cada paso y no aceptó ninguna salida de la IA sin ejecutarla y revisarla:

- **Ejecución:** Sergio ejecutó el cuaderno completo en Colab con GPU T4 cuatro veces: dos el 1 de diciembre (tarde y noche), una el 2 y la definitiva el 3, con «Reiniciar y ejecutar todo». También ejecutó el cuaderno de la auditoría. Reportó cada error con su registro completo, subió las salidas y los `.zip` de resultados y aplicó cada corrección.
- **Trabajo conjunto:** los dos integrantes trabajaron juntos en todas las etapas: plan, cuaderno, revisión de resultados, bitácora, informe y video. Las consultas se hicieron en el chat de Claude de Sergio; en E-35 escribió Cesar directamente.
- **Revisión y detección de fallos:** Cesar revisó el código que entregó la IA antes de cada ejecución y los resultados de Colab.
  - Detectó, antes de que fallara, el error de la función de entrenamiento que rompía la reanudación desde un checkpoint (E-29).
  - Le consultó directamente a la IA por un enlace de descarga que no iba a funcionar (E-35).
- **Decisiones:** el equipo fijó el alcance y el plan (E-24), mantuvo la regla de decisión del aumento de datos aunque otra regla daba un resultado más favorable (E-27), no conectó Google Drive (E-31), aprobó repetir la corrida completa para corregir figuras y una medición (E-37) y eligió esperar la GPU en lugar de correr sin ella (E-37).
- **Datos:** los conteos de SIVIGILA se subieron solo a la sesión temporal de Colab, nunca a Drive ni al repositorio. La serie semanal que usa la API no sale de la sesión (Ley 1581 de 2012).
- **Textos y entregables:** Sergio y Cesar revisaron juntos las lecturas del cuaderno, esta bitácora y el informe técnico, preparan juntos el video de sustentación y aprobaron la versión final de cada artefacto.

Quienes firman declaran también que **comprenden, verificaron y pueden defender** como propio cada artefacto entregado, que cada integrante responde en la sustentación por una parte distinta del trabajo y que esta bitácora refleja con honestidad cómo se usaron estas herramientas.

| Integrante | Firma | Fecha |
| --- | --- | --- |
| Sergio Alexander Cardozo Ovadia | Cardozo Sergio | 2 / 12 / 2026 |
| Cesar Augusto Coy Velandia | Cesar Coy | 2 / 12 / 2026 |

### Retroalimentación de la Fase 2 atendida en esta fase

| Observación del docente (Fase 2) | Qué se hizo en la Fase 3 | Dónde |
| --- | --- | --- |
| No se midió la velocidad de inferencia | Se mide en GPU (lote 1 y 32, FP32 y FP16), en CPU y en cada formato exportado | Celdas 14 y 19 |
| Un fenómeno registrado quedó sin explicar | Cada fenómeno tiene su lectura, incluidos los inesperados: tf.data optimizado que no acelera, INT8 que no acelera en x86 y F1 de prueba que cambia entre corridas | Lecturas de las celdas 6, 11, 14 y 19 |
| Sesgos de diseño sin nombrar | Se declaran donde aparecen: regla del aumento, una sola semilla, la misma prueba de la Fase 2, mediciones ruidosas en una CPU compartida y la reproducción de la auditoría que no mostró el fallo | Celdas 6, 9, 11, 12, 14 y 19 |
| Al cliente le faltó la persistencia junto al pronóstico | Cada respuesta de la API trae la persistencia, el umbral y una advertencia con el error conocido | Celdas 20 y 21 (E-34) |
| La bitácora solo registraba a un integrante | Las entradas registran quién consultó, quién ejecutó y quién detectó cada fallo | Esta bitácora (E-29, E-35) |
| Figuras del informe rehechas fuera del cuaderno | Las 8 figuras se guardan desde el cuaderno en `figuras/` | Celdas 6, 7, 9, 10, 13, 14, 19 y 22 |

## 3. Registro de interacciones

Cada interacción se marca como **Aceptada · Modificada · Rechazada**. La evidencia de origen (la salida literal de la IA o una captura con fecha y herramienta) es obligatoria en las entradas Modificada y Rechazada. El identificador de cada entrada aparece en el comentario inicial de la celda afectada del cuaderno (`· bitácora E-n`).

**Datos compartidos con la IA en esta fase:**

- el instructivo público del docente;
- los cuadernos ejecutados (con salidas agregadas: conteos de escenas por municipio y año, métricas, tablas y figuras);
- los `.zip` de resultados (modelos, figuras, tablas y manifiesto de imágenes con su huella y su etiqueta);
- el `.zip` de pesos de la Fase 2;
- los mensajes de error y las capturas de pantalla.

Nunca microdatos de SIVIGILA ni registros individuales; la serie semanal no está en ningún `.zip`.

| ID | Fecha | Tema | Decisión | Aporte del equipo | Dónde está en el entregable |
| --- | --- | --- | --- | --- | --- |
| E-24 | 2026-11-26 a 27 | Instructivo, alcance y plan | Modificada | **Corrigió** el plan: trabajo en pareja, video, ResNet-18 principal, 3 días | Todo el cuaderno |
| E-25 | 2026-12-01 | Mismos datos de la Fase 2, como PNG por clase | Aceptada | Ejecutó y verificó 551 imágenes y la partición 383/83/85 | Celdas 1 y 2 |
| E-26 | 2026-12-01 | Dos *frameworks* en una sola GPU | Aceptada | Ejecutó y verificó que TensorFlow solo ve la CPU | Celdas 3 a 6 |
| E-27 | 2026-12-01 | Aumento de datos y regla de decisión | Aceptada | **Mantuvo la regla** declarada aunque otra favorecía al aumento | Celdas 3, 7 y 9 |
| E-28 | 2026-12-01 | Recálculo de activaciones con ReLU *in place* | Modificada | **Detectó el error** al ejecutar y reportó el registro | Celda 11 |
| E-29 | 2026-12-01 | Reanudación desde checkpoint | Modificada | **Cesar anticipó el fallo** de la función de entrenamiento; Sergio lo confirmó | Celdas 8 y 13 |
| E-30 | 2026-12-01 | Medición de VRAM contaminada | Modificada | Ejecutó de nuevo y comparó las cifras | Celdas 10 y 11 |
| E-31 | 2026-12-01 | Dónde subir los datos sin usar Drive | Aceptada | **Decidió no conectar Drive** | Celda 0 |
| E-32 | 2026-12-01 | Keras con pesos copiados y ruta de exportación ONNX | Aceptada | Ejecutó y revisó la verificación de los tres formatos | Celdas 16 a 18 |
| E-33 | 2026-12-01 | Diseño de la cuantización INT8 | Aceptada | Ejecutó y revisó la tabla de borde | Celda 19 |
| E-34 | 2026-12-01 | API REST con la persistencia junto al pronóstico | Aceptada | **Exigió** la persistencia, por la retroalimentación de la Fase 2 | Celdas 20 y 21 |
| E-35 | 2026-12-01 | Enlace de descarga de los pesos de la Fase 2 | Modificada | **Cesar detectó el enlace defectuoso** y consultó a la IA | Celda 21 |
| E-36 | 2026-12-01 | Variable repetida y figura recortada | Modificada | Subió los archivos, aplicó la corrección y descargó el `.zip` correcto | Celdas 21 y 22 |
| E-37 | 2026-12-01 a 02 | Figuras y medición de memoria; corrida definitiva | Modificada | **Aprobó la nueva corrida** y decidió esperar la GPU | Celdas 10, 11 y 13 |
| E-38 | 2026-12-02 | Cifras que cambian entre corridas y elección del modelo de borde | Modificada | Decidió reportar solo la corrida entregada y elegir el modelo de borde sin usar la prueba | Celdas 14 y 19 |
| E-39 | 2026-12-02 a 03 | Adaptación a la rúbrica v3.1 | Aceptada | **Trajo** el correo y las instrucciones del foro, y aprobó una corrida nueva | Celdas 0, 8, 10, 11, 18 y 19; informe y ficha |
| E-40 | 2026-12-03 | Reproducción de la auditoría en el orden equivocado | Modificada | Ejecutó el cuaderno de auditoría y comprobó las cifras | Celda 11 y `auditoria_E37_vram.ipynb` |

### E-24

| Campo | Registro |
| --- | --- |
| **ID** | E-24 |
| **Fecha y hora** | 2026-11-26 a 27 (≈) |
| **Fase · paso** | F3 · Planeación |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Todo el cuaderno (alcance) |
| **Objetivo de la consulta** | Saber qué pide la Fase 3 y planear el trabajo |
| **Indicación (resumen)** | Leer el instructivo, que no estaba en el aula virtual sino en el repositorio del docente, y proponer un plan |
| **Qué devolvió la IA** | El instructivo, la rúbrica y un plan de 8 días. Además, preguntó qué CNN usar como modelo principal |
| **Datos compartidos con la IA** | El enlace al repositorio público del docente y la transcripción de la clase del 26 de noviembre |
| **Decisión** | Modificada |
| **Justificación** | El equipo ajustó el plan a sus condiciones reales: <ul><li>el trabajo es en pareja con Cesar Coy;</li><li>la sustentación es en video, como dijo el docente en clase;</li><li>la ResNet-18 que pide el instructivo es el modelo principal, y la comparación con un modelo preentrenado queda como extra;</li><li>todo se hace en 3 días (1 al 3 de diciembre), no en 8.</li></ul> |
| **Cómo se verificó** | Contra el instructivo y la rúbrica del repositorio del docente (`31_Modulo_3_Actividad_Fase3_Centinela.html`) |
| **Evidencia de origen** | `bitacora/fase3/E-24.jpg` |

### E-25

| Campo | Registro |
| --- | --- |
| **ID** | E-25 |
| **Fecha y hora** | 2026-12-01 ≈ 14:00 |
| **Fase · paso** | F3 · Paso 1 (entorno y datos) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 1 y 2 |
| **Objetivo de la consulta** | Usar en la Fase 3 exactamente las mismas imágenes y la misma partición de la Fase 2 |
| **Indicación (resumen)** | Preparar los datos para el pipeline sin cambiar el problema ni las fuentes |
| **Qué devolvió la IA** | En lugar de copiar el código, descargar el cuaderno de la Fase 2 del repositorio y ejecutar sus celdas de datos tal cual (0 a 8, 10 y 12), con una verificación de las 551 imágenes y la partición. Luego guardar cada imagen como PNG en `train/val/test/<clase>/`, con un manifiesto de huellas SHA-256 y el contrato de preprocesamiento (percentiles de entrenamiento) |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | Garantiza que los datos son los mismos sin duplicar código, y deja la estructura de carpetas que piden `DataLoader` y `tf.data` |
| **Cómo se verificó** | Todas las corridas reprodujeron 551 imágenes, la partición 383/83/85 y 551 huellas distintas |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-26

| Campo | Registro |
| --- | --- |
| **ID** | E-26 |
| **Fecha y hora** | 2026-12-01 ≈ 14:00 |
| **Fase · paso** | F3 · Pasos 1 y 2 (dos *frameworks* y pipeline) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 3 a 6 |
| **Objetivo de la consulta** | Construir el mismo pipeline en `tf.data` y en `DataLoader` y compararlos con justicia |
| **Indicación (resumen)** | Comparar los dos pipelines, base y optimizado, sin que los dos *frameworks* se peleen la VRAM |
| **Qué devolvió la IA** | Ocultar la GPU a TensorFlow (`tf.config.set_visible_devices([], "GPU")`), usarlo solo para preparar datos en CPU y entrenar en los cuatro casos con el mismo paso de PyTorch. Medir por separado solo datos, solo GPU y la época completa, para contrastar con $t_{\text{época}} \approx \max(t_{\text{CPU}}, t_{\text{GPU}})$ |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | Aísla la variable que se quiere medir (cómo llegan los datos) y evita un CUDA OOM por dos *frameworks* en la misma GPU |
| **Cómo se verificó** | La celda 3 imprime que TensorFlow solo ve la CPU. En las cuatro corridas, PyTorch optimizado fue entre 2,1 y 2,3 veces más rápido que el base; tf.data optimizado fue inestable, y la lectura de la celda 6 lo explica |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-27

| Campo | Registro |
| --- | --- |
| **ID** | E-27 |
| **Fecha y hora** | 2026-12-01 ≈ 14:00 (diseño) · tarde (resultado) |
| **Fase · paso** | F3 · Paso 3 (aumento de datos) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 3, 7 y 9 |
| **Objetivo de la consulta** | Elegir aumentos adecuados para escenas satelitales y decidir con validación si se usan |
| **Indicación (resumen)** | Al menos 4 transformaciones justificadas, CutMix o Mixup y una comparación de 10 épocas |
| **Qué devolvió la IA** | Cinco transformaciones, cada una justificada para imágenes vistas desde arriba: volteos horizontal y vertical, giros exactos de 90°, recorte con reescalado suave y ajuste leve de brillo y contraste. También dijo cuáles serían contraproducentes: giros arbitrarios que dejan esquinas vacías, cambios de tono que alteran la vegetación y recortes fuertes que sacan la ciudad del cuadro. Propuso CutMix y una regla fijada antes de entrenar: decidir con el F1 macro de validación en la época 10 |
| **Datos compartidos con la IA** | Salidas de la celda 9 |
| **Decisión** | Aceptada |
| **Justificación** | Con la regla declarada gana «sin aumento» (F1 0,442 frente a 0,411); con el criterio de la mejor época habría ganado «con aumento» (0,568). **El equipo mantuvo la regla** y no la cambió después de ver el resultado, y el cuaderno declara el sesgo y su consecuencia: el modelo final sobreajusta (celda 13). CutMix no se adopta porque mezcla dos municipios en una escena que no existe |
| **Cómo se verificó** | Todas las corridas dieron la misma decisión y prácticamente las mismas cifras de F1 en la celda 9. La grilla 3 × 3 (celda 7) muestra que las escenas aumentadas siguen siendo verosímiles |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-28

| Campo | Registro |
| --- | --- |
| **ID** | E-28 |
| **Fecha y hora** | 2026-12-01 ≈ 16:55 |
| **Fase · paso** | F3 · Paso 4 (CUDA OOM y sus soluciones) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 11 |
| **Objetivo de la consulta** | Resolver el CUDA OOM con recálculo de activaciones (*gradient checkpointing*) |
| **Indicación (resumen)** | Ejecutar la celda 11 y corregir el error que dio |
| **Qué devolvió la IA** | La primera versión cortaba los segmentos de `checkpoint_sequential` justo antes de una ReLU «in place». Esa ReLU sobrescribía la entrada guardada del segmento, y el *backward* fallaba con un `RuntimeError` |
| **Datos compartidos con la IA** | El registro completo del error en Colab |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA. La corrección agrupa la entrada de la red (convolución, BatchNorm, ReLU y *max-pooling*) en un solo segmento, de modo que cada segmento empieza en una convolución y ninguna operación «in place» toca la entrada guardada |
| **Cómo se verificó** | La celda corrió sin error en las corridas siguientes, y la combinación de precisión mixta y recálculo cabe con el lote de 1.024 (7.698 MB) |
| **Evidencia de origen** | `bitacora/fase3/E-28.jpg` |

### E-29

| Campo | Registro |
| --- | --- |
| **ID** | E-29 |
| **Fecha y hora** | 2026-12-01 ≈ 17:00 (aviso de Cesar, antes de la falla; hora aproximada, no verificable) · ≈ 17:04 (corrección) |
| **Fase · paso** | F3 · Paso 4 (checkpoints y reanudación) |
| **Integrante que hizo la consulta** | Sergio Cardozo (reportó el error) · **detección previa: Cesar Coy** |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 8 (función `entrenar`) y celda 13 (reanudación) |
| **Objetivo de la consulta** | Guardar un checkpoint cada 5 épocas y reanudar tras un corte de Colab |
| **Indicación (resumen)** | Ejecutar la simulación del corte (celda 13) y corregir el error que dio |
| **Qué devolvió la IA** | Una función `entrenar` que cargaba el checkpoint con `torch.load` sin `map_location`. Así, el estado del generador aleatorio quedaba en la GPU, y al reanudar `torch.set_rng_state` fallaba con `TypeError: RNG state must be a torch.ByteTensor` |
| **Datos compartidos con la IA** | El registro completo del error en Colab |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA. **Cesar Coy lo anticipó**: al revisar el código antes de ejecutarlo, le escribió a Sergio que la celda 8 «estaba como rara» y que la función `entrenar` podía generar errores. La celda 8 corrió sin error, porque el fallo solo aparece al reanudar, y la celda 13 lo confirmó. Corrección: cargar el checkpoint en la CPU (`map_location="cpu"`); `load_state_dict` copia los pesos a la GPU y los estados aleatorios quedan donde deben |
| **Cómo se verificó** | La celda 13 reanuda desde la época 10, conserva el mejor modelo a través del corte y sigue hasta la parada temprana en la época 13 |
| **Evidencia de origen** | `bitacora/fase3/E-29.jpg` (error de la celda 13). Del mensaje de Cesar a Sergio no se conservó captura; se registra igual, con la hora aproximada que recuerda el equipo |

### E-30

| Campo | Registro |
| --- | --- |
| **ID** | E-30 |
| **Fecha y hora** | 2026-12-01 ≈ 17:25 |
| **Fase · paso** | F3 · Paso 4 (VRAM con y sin precisión mixta) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 10 y 11 |
| **Objetivo de la consulta** | Documentar el ahorro de VRAM de la precisión mixta y el lote máximo antes del CUDA OOM |
| **Indicación (resumen)** | Revisar los resultados de la primera corrida |
| **Qué devolvió la IA** | En la primera corrida, la celda 10 reportó un ahorro total de VRAM de solo **4 %**, y la celda 11, un CUDA OOM ya con el lote de 512. La medición restaba como memoria «estática» todo lo que la GPU tenía ocupado: 6.560 MB, cuando el modelo, sus gradientes y Adam ocupan unos 180. El resto lo retenía la sesión: el error anterior de la celda 11 (E-28) mantenía vivos sus tensores, porque Python guarda el último error para poder inspeccionarlo |
| **Datos compartidos con la IA** | El cuaderno ejecutado y el `.zip` del día 1 |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA en el diseño de la medición: el 4 % contradecía la teoría (Micikevicius et al., 2018). Corrección: <ul><li>la celda 10 mide cada componente por diferencia (pesos, gradientes y Adam, lote, activaciones) después de un calentamiento;</li><li>reporta aparte la memoria previa de la sesión;</li><li>las celdas 10 y 11 sueltan el error retenido antes de medir.</li></ul> |
| **Cómo se verificó** | Ahorro total de 34 % y de 44 % en activaciones, igual en las dos corridas siguientes. Ver la auditoría (sección 4) |
| **Evidencia de origen** | `bitacora/fase3/E-30.jpg` |

### E-31

| Campo | Registro |
| --- | --- |
| **ID** | E-31 |
| **Fecha y hora** | 2026-12-01 ≈ 17:30 |
| **Fase · paso** | F3 · Paso 1 (entorno) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 0 |
| **Objetivo de la consulta** | Subir los conteos de SIVIGILA a Colab |
| **Indicación (resumen)** | «No veo dónde subir los archivos»; «me está pidiendo conectar con Drive» |
| **Qué devolvió la IA** | La ruta para subirlos solo a la sesión: panel Archivos → `content` → `centinela_fase2` → Subir, sin conectar Drive |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | **Decisión del equipo:** los conteos de SIVIGILA son datos de salud (Ley 1581 de 2012) y no se guardan en Drive personal ni se publican; en la sesión temporal de Colab se borran al cerrar el entorno |
| **Cómo se verificó** | La celda 1 leyó los archivos desde `/content/centinela_fase2/` en todas las corridas |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-32

| Campo | Registro |
| --- | --- |
| **ID** | E-32 |
| **Fecha y hora** | 2026-12-01 ≈ 17:30 |
| **Fase · paso** | F3 · Paso 6 (exportación) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 16 a 18 |
| **Objetivo de la consulta** | Entregar el modelo en `.pth`, `.keras` y `.onnx`, verificados |
| **Indicación (resumen)** | Exportar los tres formatos y comprobar que predicen lo mismo |
| **Qué devolvió la IA** | <ul><li>**Keras:** reimplementar la ResNet-18 capa por capa y copiarle los pesos de PyTorch, en lugar de entrenar otra red. Detalles que hay que respetar: trasponer los filtros, rellenar explícitamente para igualar el relleno de PyTorch y usar el épsilon de 1e-5 en BatchNorm.</li><li>**ONNX:** el exportador de PyTorch 2.14 con `torch.export` (el predeterminado), un solo archivo (`external_data=False`) y el eje del lote dinámico, verificado con ONNX Runtime y `np.allclose(atol=1e-4)` con lotes de 1 y de 4, imágenes reales y entradas aleatorias.</li></ul> |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | Copiar los pesos da una implementación equivalente que se puede verificar; otra red entrenada sería otro modelo. Se revisaron los tres puntos que el instructivo propone auditar: <ul><li>la IA no afirmó que `dynamo=True` fuera la única vía;</li><li>no propuso el exportador heredado;</li><li>el `.onnx` es un solo archivo, sin `.onnx.data` aparte.</li></ul> |
| **Cómo se verificó** | Celda 18 de la corrida definitiva: Keras difiere de PyTorch en 5,2e-6 como máximo y ONNX en 1,2e-5; el `.onnx` tiene 44 inicializadores y ninguno con datos externos; copiados a una carpeta limpia, los tres formatos reproducen a PyTorch sobre 32 imágenes de validación (`np.allclose`, `atol=1e-4`) y la clase coincide en el 100 %. Los archivos pesan entre 42,7 y 43,0 MB |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-33

| Campo | Registro |
| --- | --- |
| **ID** | E-33 |
| **Fecha y hora** | 2026-12-01 ≈ 17:30 |
| **Fase · paso** | F3 · Paso 5 (optimización para el borde) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 19 |
| **Objetivo de la consulta** | Comprimir el modelo para la tableta sin conexión |
| **Indicación (resumen)** | Cuantizar y comparar tamaño, latencia y F1 antes y después |
| **Qué devolvió la IA** | Convertir el modelo de Keras a LiteRT en tres versiones: <ul><li>FP32;</li><li>INT8 de rango dinámico;</li><li>INT8 completa, calibrada con 100 imágenes de **entrenamiento**, nunca de prueba.</li></ul> Compararlas con PyTorch y ONNX Runtime en CPU con lote 1, como llega una escena en campo |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | Cubre la técnica que pide la actividad y calibra sin tocar la prueba. La elección entre las dos versiones INT8 se revisó en la corrida definitiva (E-38) |
| **Cómo se verificó** | Tabla de la celda 19: el tamaño baja 4 veces (de 42,6 a 10,7 MB) |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-34

| Campo | Registro |
| --- | --- |
| **ID** | E-34 |
| **Fecha y hora** | 2026-12-01 ≈ 17:30 |
| **Fase · paso** | F3 · Paso 6 (ruta de despliegue) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 20 y 21 |
| **Objetivo de la consulta** | Servir la rama temporal por una API REST |
| **Indicación (resumen)** | Servir la red recurrente elegida en la Fase 2 y atender la retroalimentación: mostrar la persistencia junto al pronóstico |
| **Qué devolvió la IA** | Una API en FastAPI con dos rutas: `/salud` y `/pronostico/{divipola}`. Cada respuesta trae: <ul><li>el pronóstico de incidencia y de casos;</li><li>la persistencia;</li><li>el umbral de brote;</li><li>una advertencia con el error conocido del modelo;</li><li>la huella de los pesos.</li></ul> Los pesos se toman del Release `fase2` y se verifican con la huella SHA-256 del anexo de la Fase 2 |
| **Datos compartidos con la IA** | Ninguno nuevo |
| **Decisión** | Aceptada |
| **Justificación** | **El equipo exigió** la persistencia en cada respuesta, por la retroalimentación de la Fase 2. La red recurrente no se lleva a la tableta: exportar LSTM, GRU o RNN a LiteRT es poco fiable, y la serie actualizada vive en el servidor |
| **Cómo se verificó** | Celda 21: la API reproduce el error de la Fase 2 en las mismas 1.570 semanas de prueba (RMSE 3,081 frente a 2,977 de la persistencia), responde con un error 404 claro a peticiones inválidas y tarda 13,2 ms por petición |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-35

| Campo | Registro |
| --- | --- |
| **ID** | E-35 |
| **Fecha y hora** | 2026-12-01 ≈ 18:20 |
| **Fase · paso** | F3 · Paso 6 (API REST) |
| **Integrante que hizo la consulta** | **Cesar Coy** |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 21 (y la 22, que depende de ella) |
| **Objetivo de la consulta** | Comprobar, antes de ejecutarla, si la celda 21 podía fallar al descargar los pesos |
| **Indicación (resumen)** | Cesar escribió que había leído las celdas, que hasta la 21 las veía bien, que veía algo raro en el enlace del repositorio y que podía dar un error de descarga. Pidió revisar esa celda y las siguientes antes de correrlas |
| **Qué devolvió la IA** | La celda descargaba `releases/download/fase2/rama_b_rnn_w12_cambio.pth`, un archivo suelto que no existe. La IA revisó el Release y confirmó que solo contiene `centinela_fase2_pesos.zip` (212 MB): el enlace respondía 404. La celda 21 habría fallado, y con ella la 22, porque usa dos archivos que crea la 21. **Cesar tenía razón** |
| **Datos compartidos con la IA** | Ninguno nuevo (el Release es público) |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA: supuso los nombres de los archivos del Release sin verificarlos. Corrección: la celda descarga el `.zip`, comprueba su huella, extrae solo `pesos/rama_b_rnn_w12_cambio.pth` y comprueba la huella de los pesos contra el anexo de la Fase 2 |
| **Cómo se verificó** | La IA probó la descarga real del `.zip` y las dos huellas coincidieron. En Colab, la celda imprimió «Pesos de la RNN extraídos de centinela_fase2_pesos.zip» y la API respondió |
| **Evidencia de origen** | `bitacora/fase3/E-35a.jpg` (la consulta de Cesar y la respuesta de la IA) · `bitacora/fase3/E-35b.jpg` (página del Release `fase2` con su único archivo) |

### E-36

| Campo | Registro |
| --- | --- |
| **ID** | E-36 |
| **Fecha y hora** | 2026-12-01 ≈ 18:40 |
| **Fase · paso** | F3 · Paso 6 (API e inventario de artefactos) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 21 y 22 |
| **Objetivo de la consulta** | Revisar la segunda corrida y su `.zip` de resultados |
| **Indicación (resumen)** | Sergio subió el cuaderno ejecutado y el `.zip` que descargó |
| **Qué devolvió la IA** | Al verificar la huella del `.zip`, la IA encontró que era el de pesos de la Fase 2 y no el de resultados. Causa: en la corrección de E-35 había reutilizado el nombre `RUTA_ZIP`, que la celda 15 ya usaba para el `.zip` del día 1, así que `guardar_local(RUTA_ZIP)` descargó otro archivo. También encontró que la figura 8 (ruta de despliegue) tenía las cajas de los bordes recortadas |
| **Datos compartidos con la IA** | El cuaderno ejecutado y el `.zip` descargado |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA: introdujo un error nuevo al corregir otro. Corrección: <ul><li>la variable pasa a llamarse `RUTA_ZIP_FASE2`;</li><li>la figura 8 se redibujó;</li><li>el resultado del día 2 se descarga con `guardar_local(RUTA_ZIP2)`.</li></ul> |
| **Cómo se verificó** | El `.zip` del día 2 llegó con sus 31 archivos y huellas iguales a las del anexo de artefactos, sin la serie semanal. La figura 8 se revisó visualmente |
| **Evidencia de origen** | `bitacora/fase3/E-36.jpg` |

### E-37

| Campo | Registro |
| --- | --- |
| **ID** | E-37 |
| **Fecha y hora** | 2026-12-01 ≈ 19:00 (revisión) · 2026-12-02 ≈ 12:00 (sin GPU) · 2026-12-02 ≈ 16:30 (corrida definitiva) |
| **Fase · paso** | F3 · Paso 4 (memoria y figuras) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 10, 11 y 13 |
| **Objetivo de la consulta** | Dejar el cuaderno listo para la entrega |
| **Indicación (resumen)** | Escribir las lecturas finales |
| **Qué devolvió la IA** | Antes de escribirlas, la IA revisó las figuras y las cifras y encontró tres fallas propias: <ul><li>títulos montados en la figura 4;</li><li>épocas con decimales en el eje de la figura 5;</li><li>en la celda 11, el lote de 256 marcaba 9.327 MB solo y 5.757 MB dentro de la acumulación, algo imposible si se mide lo mismo.</li></ul> Causa de la tercera: la celda 0 activa la búsqueda de algoritmos de cuDNN (`cudnn.benchmark`), que la primera vez que ve cada tamaño de lote prueba algoritmos con espacios de trabajo grandes, y ese pico se sumaba a la medición. Propuso apagar la búsqueda mientras se mide y repetir la corrida completa, porque las lecturas deben describir las cifras de la corrida que se entrega |
| **Datos compartidos con la IA** | El cuaderno ejecutado y el mensaje de Colab sin GPU disponible |
| **Decisión** | Modificada |
| **Justificación** | **El equipo aprobó repetir la corrida.** El 2 de diciembre Colab no asignó GPU porque la cuota gratuita se había agotado; la IA desaconsejó correr sin acelerador, porque las celdas de precisión mixta, memoria y CUDA OOM no tienen sentido en CPU. Ofreció tres opciones: <ul><li>que Cesar la corriera en su cuenta;</li><li>esperar a que la cuota volviera;</li><li>quedarse con la corrida anterior.</li></ul> **El equipo decidió esperar**, y la corrida definitiva se hizo esa tarde |
| **Cómo se verificó** | En la corrida definitiva la memoria crece en proporción al lote (unos 22 MB por imagen), el lote de 256 mide lo mismo solo (5.713 MB) y dentro de la acumulación (5.757 MB), y las figuras 4 y 5 se revisaron visualmente. Ver la auditoría (sección 4) |
| **Evidencia de origen** | `bitacora/fase3/E-37a.jpg` (celda 11 de la corrida del 1 de diciembre en la noche) · `bitacora/fase3/E-37b.jpg` (mensaje de Colab sin GPU) |

### E-38

| Campo | Registro |
| --- | --- |
| **ID** | E-38 |
| **Fecha y hora** | 2026-12-02 ≈ 16:50 (lecturas de la corrida del 2 de diciembre) · 2026-12-03 ≈ 00:30 (decisión final) |
| **Fase · paso** | F3 · Pasos 4 y 5 (evaluación en prueba y elección del modelo de borde) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 14 y 19 (lecturas) e informe |
| **Objetivo de la consulta** | Escribir las lecturas con las cifras de la corrida entregada |
| **Indicación (resumen)** | Ajustar las lecturas a la corrida |
| **Qué devolvió la IA** | Dos cosas que contradecían sus propios borradores: <ul><li>con el mismo código de entrenamiento, **el F1 macro de prueba cambió entre corridas** (0,498 el 1 de diciembre y 0,583 el 2), por la falta de determinismo de cuDNN; el borrador decía «una sola vez» y «nada de esta fase se eligió mirándola»;</li><li>en la corrida del 2 de diciembre, **las dos versiones INT8 cambiaron la clase de 1 de las 85 imágenes** y la latencia varió más entre corridas que entre versiones, mientras el borrador recomendaba la INT8 completa y la sección 6 suponía que la cuantización acelera.</li></ul> Propuso declarar en el informe el rango de las corridas |
| **Datos compartidos con la IA** | Los cuadernos ejecutados y los `.zip` de las corridas |
| **Decisión** | Modificada |
| **Justificación** | La rúbrica v3.1 (E-39) cuenta solo lo que ejecuta el cuaderno entregado. **El equipo decidió** que el informe y las lecturas reportan únicamente la corrida definitiva del 3 de diciembre (F1 macro 0,509), y que la variación entre corridas queda registrada aquí, no como cifra del informe. El modelo de campo se eligió sin usar la prueba: **LiteRT INT8 de rango dinámico**, porque pesa lo mismo que la completa, no depende de la calibración y deja las activaciones en punto flotante. Además, el cuaderno ya no supone que el INT8 acelera: lo mide |
| **Cómo se verificó** | En la corrida definitiva, celda 19: las dos versiones INT8 quedan dentro de la tolerancia declarada (misma clase ≥ 95 %, caída de F1 ≤ 0,05), conservan el recall de brote (0,455) y son más lentas que la FP32 en la CPU de Colab (55,5 y 61,0 ms frente a 49,8 ms) |
| **Evidencia de origen** | `bitacora/fase3/E-38.jpg` (salida de la celda 14 de la corrida del 2 de diciembre, con F1 0,583) |

### E-39

| Campo | Registro |
| --- | --- |
| **ID** | E-39 |
| **Fecha y hora** | 2026-12-02 ≈ 23:45 (consulta) · 2026-12-03 ≈ 00:12 (corrida definitiva) |
| **Fase · paso** | F3 · Todos los pasos (admisibilidad y rúbrica) |
| **Integrante que hizo la consulta** | Sergio Cardozo, con Cesar Coy |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celdas 0, 8, 10, 11, 18 y 19; informe (cuatro secciones) y ficha de despliegue responsable |
| **Objetivo de la consulta** | Cumplir la rúbrica vigente antes de la entrega |
| **Indicación (resumen)** | El equipo compartió el correo del docente, que pide seguir la rúbrica publicada, y las instrucciones del foro del video, y pidió revisarla a fondo |
| **Qué devolvió la IA** | Que la rúbrica había pasado a la versión 3.1 (vigente desde el 1 de diciembre) y que al entregable le faltaban: <ul><li>la ficha de despliegue responsable con un umbral de confianza;</li><li>el recall de la clase de riesgo, el protocolo de latencia y la prueba de que la cuantización llega a las convoluciones;</li><li>la carga desde una carpeta limpia;</li><li>`scaler.is_enabled()` y la fracción de la VRAM;</li><li>la auditoría reproducida en celdas;</li><li>el informe en cuatro secciones.</li></ul> Como «cuenta lo que se ejecuta», propuso agregar todo al cuaderno y hacer una corrida nueva con «Reiniciar y ejecutar todo» |
| **Datos compartidos con la IA** | El correo del docente, las capturas del foro y la transcripción de la clase del 26 de noviembre |
| **Decisión** | Aceptada |
| **Justificación** | **El equipo aprobó el plan** y repitió la corrida completa; el informe se reescribió en las cuatro secciones de la rúbrica, con la ficha como anexo |
| **Cómo se verificó** | La corrida definitiva va del contador 1 al 23 sin errores y muestra cada elemento nuevo en su salida (celdas 0, 8, 10, 11, 18 y 19) |
| **Evidencia de origen** | _(opcional en Aceptada)_ |

### E-40

| Campo | Registro |
| --- | --- |
| **ID** | E-40 |
| **Fecha y hora** | 2026-12-03 ≈ 00:30 |
| **Fase · paso** | F3 · Paso 4 (auditoría de la medición de memoria) |
| **Integrante que hizo la consulta** | Sergio Cardozo |
| **Herramienta y modelo** | Claude (Anthropic) · Claude Opus 5.5 |
| **Celda o *commit* afectado** | Celda 11 y `notebooks/auditoria_E37_vram.ipynb` |
| **Objetivo de la consulta** | Reproducir dentro del cuaderno el fallo auditado en E-37 |
| **Indicación (resumen)** | Revisar la salida de la corrida definitiva |
| **Qué devolvió la IA** | La celda 11 midió primero la versión corregida (búsqueda de cuDNN apagada) y después la de la IA (búsqueda activa), con el mismo lote de 256. Las dos dieron **5.713 MB**: la reproducción no mostró el fallo. La IA explicó la causa: PyTorch guarda en una caché el plan de cada convolución, y la caché no distingue si el plan salió de la búsqueda o de las heurísticas; como la versión corregida corrió primero, la de la IA encontró el plan guardado y no buscó |
| **Datos compartidos con la IA** | El cuaderno ejecutado |
| **Decisión** | Modificada |
| **Justificación** | Fallo de la IA en el diseño de la reproducción: el orden de las mediciones anulaba la diferencia que se quería mostrar. Corrección: un cuaderno aparte, `auditoria_E37_vram.ipynb`, mide cada versión en un **proceso nuevo de Python**, con la caché vacía, para los mismos lotes (128, 256 y 512). La celda 11 conserva su salida y su lectura declara por qué no reprodujo el fallo |
| **Cómo se verificó** | `auditoria_E37_vram.ipynb`, ejecutado con «Reiniciar y ejecutar todo» el 3 de diciembre: con la búsqueda activa (versión de la IA), los lotes de 128, 256 y 512 marcan 5.789, 9.302 y 14.201 MB; con la búsqueda apagada (corregida), 2.899, 5.688 y 11.270 MB, unos 22 MB por imagen como predice la cuenta. La reproducción muestra el fallo |
| **Evidencia de origen** | `bitacora/fase3/E-40.jpg` (salida de la auditoría en la celda 11, con 5.713 MB en las dos versiones) |

## 4. Auditoría a la IA

**Tipo de auditoría** (se marca una):

- [x] **Real:** la IA produjo el fallo durante el proyecto.
- [ ] **Inducida y declarada.**

| Campo | Registro |
| --- | --- |
| **Entrada de la bitácora** | E-30 y E-37: la misma medición de memoria, mal diseñada dos veces (y E-40, el error en el diseño de su reproducción) |
| **Contexto** | El criterio 2 de la rúbrica pide documentar el ahorro de VRAM de la precisión mixta y resolver un CUDA OOM con evidencia. Esas cifras van al informe |
| **Qué dijo la IA** | **Primera corrida:** <ul><li>la precisión mixta ahorra solo un 4 % de la VRAM total;</li><li>en FP32 el CUDA OOM aparece con el lote de 512;</li><li>la acumulación de gradientes con el lote de 512 usa 9.314 MB.</li></ul> **Segunda corrida:** <ul><li>el lote de 256 en FP32 usa 9.327 MB;</li><li>el lote de 512 usa 14.250 MB;</li><li>el CUDA OOM aparece con el lote de 1.024.</li></ul> |
| **Evidencia de origen** | `bitacora/fase3/E-30.jpg` y `E-37a.jpg` (salidas de la IA en las dos primeras corridas) · `notebooks/auditoria_E37_vram.ipynb` (reproducción) |
| **Por qué estaba mal** | En ambas corridas la medición incluía memoria que no pertenece al entrenamiento: <ol><li>Varios miles de MB que la sesión retenía por el error anterior de la celda 11 (en la celda 10, 6.560 MB de memoria «estática» cuando el modelo ocupa unos 180). Python guarda el último error, y con él sus tensores en la GPU.</li><li>Los espacios de trabajo que cuDNN reserva mientras prueba algoritmos la primera vez que ve cada tamaño de lote.</li></ol> Ninguna de las dos depende del modelo ni de la precisión, y las dos cambian según lo que la sesión haya hecho antes. Las cifras parecían razonables, pero no eran comparables entre sí |
| **Cómo se detectó** | Por inconsistencias con la teoría y entre las propias cifras: <ul><li>el 4 % contradice que la precisión mixta reduzca a la mitad las activaciones, que son la mayor parte de la memoria;</li><li>un lote de 256 no puede ocupar 9.327 MB solo y 5.757 MB dentro de la acumulación.</li></ul> |
| **Corrección aplicada** | <ul><li>**Celda 10:** mide cada componente por diferencia, después de un calentamiento, y reporta aparte la memoria previa de la sesión.</li><li>**Celdas 10 y 11:** sueltan el error retenido antes de medir.</li><li>**Celda 11:** apaga la búsqueda de cuDNN mientras mide y la restablece al final.</li></ul> |
| **Reproducción** | `notebooks/auditoria_E37_vram.ipynb`: una celda ejecuta la versión de la IA (búsqueda de cuDNN activa) y otra la corregida (búsqueda apagada), con la **misma medición** (pico de VRAM de un paso de la ResNet-18 completa en FP32 con lotes de 128, 256 y 512), cada una en un proceso nuevo para que la caché de planes de PyTorch no esconda la diferencia (E-40). La comprobación independiente es aritmética: la celda 10 del cuaderno principal mide 726 MB de activaciones para 32 imágenes, unos 22,7 MB por imagen, así que un lote de *n* imágenes debería ocupar del orden de 22 × *n* MB |
| **Resultado de la medición** | La versión de la IA suma de 2.890 a 3.614 MB que no son del entrenamiento: con ella, el lote de 512 parece ocupar el 95 % de la T4. La corregida sigue la proporción (22,0 a 22,6 MB por imagen) y coincide con la celda 11 de la corrida definitiva (2.912, 5.713 y 11.319 MB), donde el lote de 256 mide lo mismo solo y dentro de la acumulación. Con la medición limpia, el ahorro de la precisión mixta es de 34 % en total y de 44 % en activaciones. Con la medición limpia, la cuenta explica por qué el recálculo de activaciones solo no alcanza con el lote de 1.024: un único tensor de la entrada de la red ocupa 3,06 GiB, exactamente la reserva que falló |
| **Lección** | Medir memoria en una GPU compartida por una sesión interactiva exige aislar lo que se mide. Una cifra de la IA que «parece razonable» no basta: hay que contrastarla con la teoría y con otra cifra del mismo experimento. El equipo ahora acompaña cada medición de memoria con la memoria previa de la sesión y con una comprobación de proporcionalidad |

| Medición (MB) | 1.ª corrida (1 dic, tarde) | 2.ª corrida (1 dic, noche) | Auditoría · versión de la IA | Auditoría · corregida | Definitiva (3 dic) | Esperado (≈ 22 MB por imagen) |
| --- | --- | --- | --- | --- | --- | --- |
| Memoria ocupada antes de medir | ≈ 7.200 (`nvidia-smi` al repetir la celda 0) | 16 | 0 (proceso nuevo) | 0 (proceso nuevo) | 16 | 0 |
| FP32 · lote 128 | 9.269 | 5.800 | 5.789 | 2.899 | 2.912 | ≈ 2.816 |
| FP32 · lote 256 | 12.070 | 9.327 | 9.302 | 5.688 | 5.713 | ≈ 5.632 |
| FP32 · lote 512 | OOM | 14.250 | 14.201 | 11.270 | 11.319 | ≈ 11.264 |
| Acumulación (4 sublotes) | 9.314 (sublotes de 128) | 5.757 (sublotes de 256) | — | — | 5.757 (sublotes de 256) | igual al sublote |
| Ahorro total de la precisión mixta (celda 10) | 4 % | 34 % | — | — | 34 % | < 50 % |

**Auditoría complementaria (E-29, detectada por el equipo).** La primera versión de la función `entrenar` cargaba el checkpoint en la GPU y la reanudación fallaba (`TypeError: RNG state must be a torch.ByteTensor`). Cesar Coy lo anticipó al revisar el código, antes de que fallara. Se corrigió con `map_location="cpu"`. La celda 13 demuestra la reanudación: corta en la época 12, reanuda desde la 10 y conserva el mejor modelo a través del corte.

## 5. Evidencias

Todas están en `bitacora/fase3/`: capturas que el equipo tomó del chat con Claude, de Colab o de GitHub, o de los cuadernos ejecutados.

| Archivo | Qué muestra | Entrada |
| --- | --- | --- |
| `E-24.jpg` | El mensaje del equipo que corrige el plan: en pareja, video, ResNet-18 principal y 3 días (26–27 nov) | E-24 |
| `E-28.jpg` | El `RuntimeError` de la celda 11 que el equipo pegó en el chat (1 dic) | E-28 |
| `E-29.jpg` | El `TypeError` de la celda 13 que el equipo pegó en el chat (1 dic) | E-29 |
| `E-30.jpg` | La salida de la celda 10 de la primera corrida con el ahorro total de 4 % (1 dic) | E-30 |
| `E-35a.jpg` | La consulta de Cesar sobre el enlace de la celda 21 y la respuesta de la IA (1 dic) | E-35 |
| `E-35b.jpg` | La página del Release `fase2` con su único archivo, `centinela_fase2_pesos.zip` | E-35 |
| `E-36.jpg` | La respuesta de la IA que identifica el `.zip` equivocado por su huella (1 dic) | E-36 |
| `E-37a.jpg` | La salida de la celda 11 de la segunda corrida: el lote de 256 con 9.327 MB (1 dic) | E-37 |
| `E-37b.jpg` | El mensaje de Colab «No hay backend disponible con GPU» (2 dic) | E-37 |
| `E-38.jpg` | La salida de la celda 14 de la corrida del 2 de diciembre (F1 0,583) y la lectura que declara el sesgo (2 dic) | E-38 |
| `E-40.jpg` | La salida de la auditoría en la celda 11 de la corrida definitiva: 5.713 MB en las dos versiones (3 dic) | E-40 |

*Horas en hora de Colombia. Las marcadas con «≈» son aproximadas: se reconstruyeron a partir de la hora de los archivos de trabajo de cada sesión y de la fecha que imprime la celda 0 en cada corrida.*

## Referencias

Micikevicius, P., Narang, S., Alben, J., Diamos, G., Elsen, E., Garcia, D., Ginsburg, B., Houston, M., Kuchaiev, O., Venkatesh, G., & Wu, H. (2018). Mixed precision training. *International Conference on Learning Representations*. https://openreview.net/forum?id=r1gs9JgRZ
