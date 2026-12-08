# Paquete de reproducibilidad: Estudio de caso empírico sobre AI-DLC v2.11.2 en Kiro CLI 2.35.1

Paquete público sanitizado de datos derivados, libro de códigos, instrumento de observación de segundo grado y scripts de verificación automatizada correspondiente al informe de tesis de **Enzo Francesco Loren Figueroa** (Universidad de La Frontera, diciembre de 2026).

El repositorio sigue los criterios **ACM Artifact Review and Badging** (*Available*, *Functional* y *Reusable*): todas las cifras, proporciones, medianas, totales y pruebas de sensibilidad reportadas en el Capítulo 4 y en el Anexo A del informe se recalculan y validan de forma determinista con **Python 3 (solo biblioteca estándar, cero dependencias externas)**.

## Reproducción en un comando

```bash
python3 scripts/verificar_todo.py && python3 -m unittest discover -s scripts/tests -v
```

Este comando ejecuta de forma encadenada:
1. Validación criptográfica SHA-256 y conteo de filas de todas las tablas de [`datos/`](datos/) frente a [`datos/MANIFIESTO-SHA256.json`](datos/MANIFIESTO-SHA256.json).
2. Recálculo completo de las métricas M1–M9, las tablas 4.1, 4.2 y A.3–A.8, guardas por régimen cronológico, compuertas M1, comprobaciones de *checkpoints*, la auditoría ciega de concordancia inter-codificador (`n = 56`), la actividad de los 117 subagentes y la prueba de sensibilidad de las 42 ejecuciones auxiliares, escribiendo [`resultados/resumen_verificado.json`](resultados/resumen_verificado.json).
3. Auditoría automática de sanitización ([`scripts/auditar_sanitizacion.py`](scripts/auditar_sanitizacion.py)) y pruebas unitarias de integridad referencial y compilación del instrumento ([`scripts/tests/test_verificar_todo.py`](scripts/tests/test_verificar_todo.py)).

## Versiones de referencia del caso

| Elemento | Referencia |
|---|---|
| Marco AI-DLC evaluado | `awslabs/aidlc-workflows` tag `v2.11.2` (commit `10a9bc9d8`) |
| Contribución integrada *upstream* | `awslabs/aidlc-workflows` PR `#3378` (incidencia `#3377`, integrada el 5 de noviembre de 2026) |
| Cliente agéntico (*harness*) | Kiro CLI `2.35.1` |
| Modelos de lenguaje ejecutados | Caso en Kiro CLI: `Claude Opus 5.5`, `Claude Sonnet 5.5` y `Claude Haiku 5.5`. Pre-etiquetado cualitativo diferido (auditado en ciego): `GPT Sol 5.6`. Prueba de inferencia del prototipo AWS (U2): `openai.gpt-oss-20b` (Amazon Bedrock). |
| Ventana observada | 28 de octubre al 5 de noviembre de 2026 (29 sesiones activas, 203 ejecuciones principales, 117 subagentes) |
| Entorno de verificación | Python 3.10+ (probado en Python 3.12 en CI), cero dependencias externas |

## Qué contiene este repositorio

| Ruta | Contenido |
|---|---|
| [`datos/`](datos/) | 15 tablas TSV sanitizadas (`130` campos individuales) + [`MANIFIESTO-SHA256.json`](datos/MANIFIESTO-SHA256.json) con huellas SHA-256 y conteos de filas. |
| [`scripts/verificar_todo.py`](scripts/verificar_todo.py) | Verificador determinista con aserciones estrictas sobre todas las cifras del informe. |
| [`scripts/auditar_sanitizacion.py`](scripts/auditar_sanitizacion.py) | Escáner automático de fugas de rutas locales, identificadores de equipo/cuenta, correos, tokens y trazas crudas. |
| [`scripts/tests/test_verificar_todo.py`](scripts/tests/test_verificar_todo.py) | Suite `unittest` de verificación, sanitización e integridad referencial entre tablas. |
| [`instrumento/`](instrumento/) | Copias sanitizadas y reutilizables de `registrar.py` y `recolectar.py` (instrumento de observación de 2.º grado). |
| [`docs/CODEBOOK.md`](docs/CODEBOOK.md) | Libro de códigos operativo para M3, M6 y M7, sensibilidad de las 42 auxiliares y ejemplos de frontera sanitizados. |
| [`docs/DICCIONARIO-CAMPOS.md`](docs/DICCIONARIO-CAMPOS.md) | Diccionario de los 130 campos de las 15 tablas de `datos/`: tipo o unidad, cobertura y fuente primaria (F1–F7) de cada campo. |
| [`docs/MATRIZ-CIFRAS-INFORME.md`](docs/MATRIZ-CIFRAS-INFORME.md) | Matriz 1-a-1 entre cada cifra del informe y su tabla TSV, filtro/fórmula y valor verificado. |
| [`resultados/resumen_verificado.json`](resultados/resumen_verificado.json) | Salida JSON estructurada generada por `scripts/verificar_todo.py`. |
| [`guia/`](guia/) | Versión final de la guía práctica de adopción en dos niveles (`GUIA-V3.md`, `generar_guia_pdf.py`, figuras en `imagenes/` y `GUIA-ADOPCION.pdf`). |

### Inventario de tablas en `datos/`

| Archivo | Filas | Alcance |
|---|---:|---|
| `ejecuciones.tsv` | 203 | Ejecuciones principales (`S01..S29`), cohortes, bloques OTLP, créditos, duración, finalidad M7, subtipo auxiliar y llamadas API del conductor. |
| `subagentes.tsv` | 117 | Subagentes delegados (`SUB001..SUB117`), rol, modelo real ejecutado, esfuerzo, ventana temporal, herramientas, llamadas API (`103/117` en `kiro.log`), *payload* pico y auto-compactación. |
| `subagentes-denegaciones.tsv` | 14 | Llamadas denegadas a herramientas dentro de subagentes con categoría y patrón de comando sanitizado. |
| `controles-auditoria.tsv` | 18 | Conteos desagregados de eventos M1, M2, M4 y M5 (Tabla A.4, reconciliados por régimen cronológico de guardas). |
| `guardas-regimen.tsv` | 6 | Disparos bloqueados (`PreToolUse`) y cedidos (`GUARD_STOOD_ASIDE`) por régimen cronológico (`strict` íntegro, `strict` tras `GUARD_DISABLED`, `relaxed`) y guarda (`plan-approval`, `review-freeze`). |
| `compuertas-m1.tsv` | 29 | Decisiones individuales en compuertas (`G01..G29`), separando aprobaciones humanas (`14`), autónomas (`4`), *Request Changes* (`8`), *Redo* (`2`) y salto (`1`). |
| `checkpoints-verificacion.tsv` | 23 | Comprobaciones deterministas de *checkpoints* (`CP01..CP23`), código de salida, integridad de evidencia (`evidence_unchanged`), veredicto y causa de invalidez (`14` fallo de comando, `1` mutación concurrente `CP22`). |
| `revisiones-m4.tsv` | 44 | Informes individuales de agentes revisores (`REV01..REV44`), veredicto y hallazgos `Major`/`Minor` activos. |
| `fidelidad-m3.tsv` | 58 | Cotejo M3 de registros en auditoría (20 humanos + 4 automáticos en U1/U2; 32 humanos + 2 autónomos en OTLP). |
| `continuidad-m6-reanudaciones.tsv` | 13 | Entradas comparables de reanudación de Tabla 4.1 (7 U1/U2 y 6 cambio OTLP). |
| `continuidad-m6-cierres.tsv` | 111 | Continuación inmediata tras cierres normales con trabajo pendiente de Tabla 4.2 (47 U1/U2 y 64 cambio OTLP). |
| `contexto-m9-sesiones.tsv` | 29 | Ocupación de ventana de contexto, archivos del *Intent* y llamadas de lectura paginadas en los primeros 5 minutos por sesión (`S01..S29`). |
| `contexto-m9-lecturas-5min.tsv` | 4 | Distribución por categoría de las 426 llamadas de lectura (4,40 MB; 236 pares archivo-sesión y 190 segmentos paginados) en los primeros 5 minutos (Tabla A.7, parte B). |
| `ejecuciones-sin-credito.tsv` | 11 | Ejecuciones sin partida facturable de crédito y causa verificada en `kiro.log` (`ModelThrottleError` × 7, `Abort triggered` × 4). |
| `concordancia-irr.tsv` | 56 | Auditoría ciega de concordancia inter-codificador sobre muestra estratificada (`16` M3, `24` M6, `16` M7; semilla `20261127`; Tabla A.3). |

## Qué queda privado y por qué

Por confidencialidad, seguridad operativa y alcance del estudio empírico, los siguientes artefactos permanecen en respaldo privado local y **no** se publican en este repositorio:

1. **Código fuente del prototipo AWS:** el prototipo desarrollado durante el caso de estudio (puerta de inferencia, consola web administrativa y exportación OTLP) queda excluido del repositorio público para evitar exponer configuraciones de cuenta, infraestructura específica y artefactos ajenos al objetivo de reproducibilidad de las mediciones.
2. **Transcripciones crudas y logs sin sanitizar (`messages.jsonl`, `sub-executions/*.jsonl`, `kiro.log`):** contienen texto conversacional completo, rutas locales de disco, identificadores de cuenta/equipo y salidas literales de herramientas.
3. **Instantáneas completas del espacio de trabajo y *bundle* de Git:** preservan la historia íntegra del repositorio privado durante el desarrollo.

Todas las variables cuantitativas y clasificaciones codificadas necesarias para recomputar cada indicador, tabla y prueba de sensibilidad del informe están expuestas en `datos/` (`15` tablas, `130` campos) con trazabilidad por identificador anonimizado (`S01..S29`, `SUB001..SUB117`, `REV01..REV44`, `G01..G29`, `CP01..CP23`, ordinales `1..203`).

## Licencia y citación

- **Código y scripts (`scripts/`, `instrumento/`):** MIT.
- **Datos sanitizados y documentación (`datos/`, `docs/`, `guia/`, `resultados/`):** CC BY 4.0.

Ver [`LICENSE`](LICENSE) y [`CITATION.cff`](CITATION.cff).
