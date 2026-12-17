# Diccionario de campos de `datos/`

Inventario de los 130 campos de las 14 tablas TSV anonimizadas del estudio. Para cada campo se indica el tipo o unidad, la cobertura (filas con valor sobre el total de la tabla) y la fuente primaria de la que se deriva (F1–F6, descritas en el anexo A del informe).

Fuentes primarias: F1 transcripciones del agente conductor en Kiro CLI; F2 transcripciones de subagentes; F3 registros de ejecución de Kiro CLI (`kiro.log`); F4 registro de auditoría de AI-DLC (`audit/`); F5 estado, grafo, revisiones y *checkpoints* de AI-DLC; F6 recolector propio (copias e instantáneas de disco).

## `ejecuciones.tsv` (203 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 1 | `ordinal` | `int` (`1..203`) | 203/203 | F1: orden cronológico de `turn_start.timestamp` |
| 2 | `sesion_idx` | `str` (`S01..S29`) | 203/203 | F1: mapeo cronológico de carpetas de sesión `sess_*` |
| 3 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 203/203 | F1+F5: pertenencia a episodio y corte ordinal `>=127` |
| 4 | `bloque_cambio` | `cat` (`preparacion_revision`, `implementacion_pruebas`, `retorno_u3`, `na`) | 77/203 (126 na) | F1: bandas ordinales del episodio OTLP (`127..185`, `186..200`, `201..203`) |
| 5 | `motivo_cierre` | `cat` (`end_turn`, `cancelled`, `error`) | 203/203 | F1: `turn_end.stopReason` en `messages.jsonl` |
| 6 | `estado_creditos` | `cat` (`registrado`, `resumen_sin_partida`) | 203/203 | F1: presencia de partida `unit=="credit"` en `usage_summary` |
| 7 | `creditos` | `Decimal` (créditos Kiro) | 192/203 (11 na) | F1: suma exacta de `usage_summary.promptTurnSummaries[].usage` |
| 8 | `elapsed_s` | `float` (segundos máquina) | 203/203 | F1: `usage_summary.elapsedTime / 1000` |
| 9 | `finalidad` | `cat` (`construccion_pruebas`, `gestion_proceso`, `auxiliar_sin_herramientas`) | 203/203 | F1: regla determinista sobre `tool_call` y `sub_agent_start` (libro de códigos) |
| 10 | `subtipo_auxiliar` | `cat` (4 subtipos auxiliares o `na`) | 42/203 (161 na) | F1+F3: desglose de las 42 ejecuciones sin herramientas código/`aidlc/` |
| 11 | `n_herramientas_conductor` | `int` (conteo) | 203/203 | F1: conteo de `tool_call` emitidos en la ejecución principal |
| 12 | `n_subagentes` | `int` (conteo) | 203/203 | F1: conteo de `sub_agent_start` asociados al `parentExecutionId` |
| 13 | `peticiones_modelo_conductor` | `int` (conteo) | 203/203 (178 con log; 25 ceros en `S01/S02` por rotación) | F3: peticiones `q.create_response.request` al modelo de la ejecución principal en `kiro.log` |
| 14 | `nivel_alcance` | `cat` (`intent`, `unidad`, `transversal`) | 203/203 | F1+F5: ámbito global del *Intent* frente a trabajo recurrente por unidad |
| 15 | `bloque_alcance` | `cat` (9 bloques cronológicos de alcance) | 203/203 | F1+F5: desglose de *Inception* inicial, revalidación global OTLP, fricción U1/U2 y unidades |
| 16 | `naturaleza` | `cat` (`construccion_pruebas`, `revision_qa`, `especificacion_diseno`, `orquestacion_motor`, `auxiliar_sin_herramientas`) | 203/203 | F1+F2: clasificación determinista que separa QA, ingeniería SDD y orquestación |

## `subagentes.tsv` (117 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 17 | `sub_idx` | `str` (`SUB001..SUB117`) | 117/117 | F1: índice cronológico de `sub_agent_start` |
| 18 | `ordinal_padre` | `int` (FK → `ejecuciones.ordinal`) | 117/117 | F1: resolución de `sub_agent_start.parentExecutionId` |
| 19 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 117/117 | F1: heredada de la ejecución principal |
| 20 | `rol` | `cat` (`dev`, `reviewer`, `product`, `composer`, `architect`) | 117/117 | F1: mapeo de rol desde `subAgentName` |
| 21 | `agente` | `cat` (7 perfiles exactos de AI-DLC) | 117/117 | F1: `sub_agent_start.subAgentName` |
| 22 | `modelo_real` | `cat` (`claude-opus`, `sonnet`, `haiku-5.5`) | 117/117 | F2 (115 `reasoningModelId`) + F3 (2 `modelId` en cancelados) |
| 23 | `effort_level` | `cat` (`high`, `medium`, `low`, `no_registrado`) | 117/117 (103 con log) | F3: `invoke_subagent.starting.effortLevel` en `kiro.log` |
| 24 | `estado` | `cat` (`success`, `error`) | 117/117 | F1: `sub_agent_complete.status` |
| 25 | `ventana_s` | `float` (segundos) | 117/117 | F1: `sub_agent_complete.timestamp - sub_agent_start.timestamp` |
| 26 | `herramientas_total` | `int` (conteo) | 117/117 | F2: total de eventos `tool_call` en `sub-executions/*.jsonl` |
| 27 | `herramientas_aprobadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "approved"` |
| 28 | `herramientas_completadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "completed"` |
| 29 | `herramientas_fallidas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "failed"` |
| 30 | `herramientas_denegadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "denied"` |
| 31 | `denegadas_aidlc_engine` | `int` (0 o 1) | 117/117 | F2: subconjunto de denegaciones sobre invocaciones `aidlc engine *` |
| 32 | `peticiones_modelo_kiro_log` | `int` (conteo) | 103/117 (14 na) | F3: `q.create_response.request` vinculado por `turnId == subSessionId` |
| 33 | `payload_pico_chars` | `int` (caracteres) | 103/117 (14 na) | F3: máximo de `chars`/`bodyLength` de petición al modelo del subagente |
| 34 | `autocompactacion` | `bool` (`si`/`no`) | 117/117 | F3: presencia de evento `summarization.triggered` |
| 35 | `compactacion_pct_proyectado` | `float` (%) | 1/117 (`SUB038`) | F3: `summarization.triggered.projectedUsagePercent` |

## `subagentes-denegaciones.tsv` (14 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 36 | `sub_idx` | `str` (FK → `subagentes.sub_idx`) | 14/14 (12 únicos) | F2: identificador del subagente que recibió denegación |
| 37 | `ordinal_padre` | `int` (FK → `ejecuciones.ordinal`) | 14/14 (10 ejecuciones) | F1+F2: ejecución principal del subagente denegado |
| 38 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 14/14 | F1: cohorte de la ejecución principal |
| 39 | `rol` | `cat` (`reviewer`, `composer`, `dev`) | 14/14 | F1: rol del subagente afectado |
| 40 | `herramienta` | `str` (`execute_bash`) | 14/14 | F2: nombre de herramienta en `tool_call` denegado |
| 41 | `categoria_denegacion` | `cat` (3 categorías de rechazo) | 14/14 | F2: clasificación del motivo en `tool_result` (perfil motor, sintaxis, bg) |
| 42 | `patron_comando_sanitizado` | `str` (comando anonimizado) | 14/14 | F2: comando sanitizado de `tool_call.input.command` |

## `controles-auditoria.tsv` (18 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 43 | `metrica` | `cat` (`M1`, `M2`, `M3`, `M4`) | 18/18 | F4: métrica principal a la que aporta el renglón agregado |
| 44 | `grupo_tabla_a2` | `cat` (10 grupos temáticos) | 18/18 | F4: agrupación para tabla resumen del anexo A |
| 45 | `evento_auditoria` | `cat` (11 tipos de evento AI-DLC) | 18/18 | F4: código de evento en `audit/` (`GATE_APPROVED`, `GUARD_STOOD_ASIDE`, etc.) |
| 46 | `subcategoria` | `str` (18 subcategorías únicas) | 18/18 | F4: desglose fino por guarda, autoridad o severidad |
| 47 | `descripcion` | `str` (etiqueta descriptiva) | 18/18 | F4: descripción legible del conteo |
| 48 | `registros` | `int` (conteo) | 18/18 | F4: conteo de eventos en `audit/` (`invalidaciones_otlp=23` vía `STAGE_JUMPED`) |

## `revisiones.tsv` (44 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 49 | `revision_idx` | `str` (`REV01..REV44`) | 44/44 | F4+F5: índice cronológico de eventos `REVIEW_COMPLETED` |
| 50 | `unidad` | `cat` (`global`, `u1-*`, `u2-*`, `u3-*`) | 44/44 | F4+F5: ámbito o unidad revisada |
| 51 | `etapa` | `cat` (10 etapas evaluadas) | 44/44 | F4+F5: etapa revisada en el informe JSON |
| 52 | `revisor` | `cat` (agentes revisores) | 44/44 | F4+F5: nombre del subagente revisor emisor |
| 53 | `veredicto` | `cat` (`READY`, `NOT-READY`) | 44/44 | F4+F5: campo `verdict` del informe de revisión |
| 54 | `hallazgos_total` | `int` (conteo) | 44/44 | F5: `len(findings)` en `.aidlc-engine/reviews/**/*.json` |
| 55 | `major` | `int` (conteo) | 44/44 | F5: conteo de hallazgos con `severity == "Major"` |
| 56 | `minor` | `int` (conteo) | 44/44 | F5: conteo de hallazgos con `severity == "Minor"` |
| 57 | `otras_severidades` | `int` (conteo) | 44/44 | F5: hallazgos `Info`/`Low`/`Observation` |
| 58 | `activos` | `int` (conteo) | 44/44 | F5: hallazgos con estado no resuelto (`status != "Resolved"`) |
| 59 | `major_activos` | `int` (`0..4`) | 44/44 | F5: hallazgos `Major` activos al emitir el veredicto (4 `NOT-READY` con 4) |
| 60 | `repeticion_misma_huella` | `bool` (`si`/`no`) | 44/44 | F5: igualdad de `artifact_fingerprint` del plan (12 filas, 3 clústeres; las versiones de código o requisitos diferían en cada pasada) |

## `continuidad-reanudaciones.tsv` (13 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 61 | `reanudacion_idx` | `str` (`R01..R13`) | 13/13 | F1+F4: índice cronológico de reanudaciones comparables |
| 62 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`) | 13/13 | F1: episodio focal de la sesión |
| 63 | `sesion_idx` | `str` (FK → `S03..S29`) | 13/13 | F1: sesión en la que ocurre el intento de reanudación |
| 64 | `ordinal_inicio` | `int` (FK → `ejecuciones.ordinal`) | 13/13 | F1: primera ejecución de la sesión reanudada |
| 65 | `etapa_previa` | `cat` (etapa en directiva previa) | 13/13 | F5: etapa registrada en `aidlc-state.md` / directiva congelada previa |
| 66 | `unidad_previa` | `cat` (7 unidades/`global`) | 13/13 | F5: unidad registrada antes de pausar |
| 67 | `categoria_reanudacion` | `cat` (7 desenlaces de reanudación) | 13/13 | F1+F4+F5: clasificación (libro de códigos) |
| 68 | `situacion_esperada` | `bool` (`si`/`no`) | 13/13 (9 si, 4 no) | F1+F4+F5: concordancia entre unidad/etapa reanudada y expectativa previa |

## `continuidad-cierres.tsv` (111 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 69 | `cierre_idx` | `str` (`C001..C111`) | 111/111 | F1: índice cronológico de cierres normales con trabajo pendiente |
| 70 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`) | 111/111 | F1: episodio focal |
| 71 | `ordinal_cierre` | `int` (FK → `ejecuciones.ordinal`) | 111/111 | F1: ordinal de la ejecución cerrada normalmente con pendiente |
| 72 | `motivo_cierre_pendiente` | `cat` (7 motivos de pendiente) | 111/111 | F1+F4+F5: obligación abierta detectada al cerrar la ejecución |
| 73 | `categoria_continuacion` | `cat` (`avance_directo`, `redireccion_unidad`, `consulta`, `ajuste`, `pausa`, `cancelacion_error`) | 111/111 | F1+F4: clasificación de la ejecución siguiente (libro de códigos) |

## `contexto-sesiones.tsv` (29 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 74 | `sesion_idx` | `str` (`S01..S29`) | 29/29 | F1: índice cronológico de sesiones activas |
| 75 | `tramo_cronologico` | `cat` (`1_9`, `10_19`, `20_29`) | 29/29 | F1: bloque cronológico de madurez del repositorio |
| 76 | `n_turnos` | `int` (conteo) | 29/29 | F1: número de ejecuciones principales dentro de la sesión |
| 77 | `n_archivos_intent` | `int` (conteo archivos) | 29/29 | F6: archivos bajo el *Intent* en la instantánea `session-start` |
| 78 | `bytes_steering` | `int` (bytes) | 29/29 | F6: tamaño total en bytes de los 3 archivos de *steering* al arrancar |
| 79 | `primera_lectura_pct` | `float` ( % ventana 1M) | 27/29 (`S05`,`S19 na`) | F1: primera marca `contextUsage.usagePercentage` de la sesión |
| 80 | `primera_antes_herramientas` | `bool` (`si`/`no`) | 27/29 (26 si, 1 no) | F1: si la primera lectura precedió a cualquier `tool_call` |
| 81 | `lectura_5min_pct` | `float` ( % ventana 1M) | 27/29 (2 na) | F1: última marca `contextUsage.usagePercentage` en `t <= 300 s` |
| 82 | `cierre_pct` | `float` ( % ventana 1M) | 27/29 (2 na) | F1: última marca `contextUsage.usagePercentage` de la sesión |
| 83 | `activa_al_min5` | `bool` (`si`/`no`) | 29/29 | F1: si la primera ejecución siguió activa al minuto 5 |
| 84 | `lecturas_5min` | `int` (llamadas `read_file`) | 29/29 (suma 426) | F1: total de llamadas de lectura en los primeros 5 min |
| 85 | `archivos_distintos_5min` | `int` (pares distintos) | 29/29 (suma 236) | F1: archivos únicos leídos por sesión en `t <= 300 s` |
| 86 | `relecturas_5min` | `int` (segmentos paginados) | 29/29 (suma 190) | F1: nombre heredado del TSV; corresponde a 190 segmentos paginados (177 con `limit=200` y 13 con límites variables; `0/426` bloques idénticos repetidos) |
| 87 | `bytes_lecturas_5min` | `int` (bytes leídos) | 29/29 (suma 4,40 MB) | F1: suma de bytes devueltos por lecturas en `t <= 300 s` |

## `contexto-lecturas-5min.tsv` (4 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 88 | `categoria` | `cat` (4 categorías documentales) | 4/4 | F1: clasificación de ruta leída (protocolos AI-DLC, *Inception*, *Construction*, otros) |
| 89 | `lecturas` | `int` (llamadas) | 4/4 (suma 426) | F1: agregación de `read_file`/`read_files` en `t <= 300 s` |
| 90 | `bytes_total` | `int` (bytes) | 4/4 (4.402.251 B) | F1: suma exacta de bytes por categoría |
| 91 | `mb_decimal` | `float` (`MB`, base `10^6`) | 4/4 (4,40 MB) | F1: `bytes_total / 1.000.000` |
| 92 | `pct_bytes` | `float` (%) | 4/4 (100,0 %) | F1: proporción de `bytes_total` sobre el total de lecturas 5 min |

## `ejecuciones-sin-credito.tsv` (11 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 93 | `ordinal` | `int` (FK → `ejecuciones.ordinal`) | 11/11 | F1: ejecuciones con `estado_creditos == "resumen_sin_partida"` |
| 94 | `sesion_idx` | `str` (`S05`, `S17`, `S19`, `S20`, `S21`) | 11/11 | F1: sesión de la ejecución sin partida (`S21` concentra 4 filas: `144, 158–160`) |
| 95 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 11/11 | F1: cohorte de la ejecución |
| 96 | `motivo_cierre` | `cat` (`error`, `cancelled`) | 11/11 | F1: `turn_end.stopReason` (`7 error`, `4 cancelled`) |
| 97 | `causa_kiro_log` | `cat` (`ModelThrottleError`, `Abort triggered`) | 11/11 | F3: diagnóstico exacto extraído de `kiro.log` |
| 98 | `duracion_s` | `float` (segundos) | 11/11 | F1: duración de la ejecución sin partida facturada |
| 99 | `n_herramientas_conductor` | `int` (0) | 11/11 | F1: comprobación de cero herramientas invocadas |
| 100 | `n_subagentes` | `int` (0) | 11/11 | F1: comprobación de cero delegaciones iniciadas |

## `guardas-regimen.tsv` (6 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 101 | `regimen_cronologico` | `cat` (`strict_integro`, `strict_post_guard_disabled`, `relaxed`) | 6/6 (`3 reg. × 2 guardas`) | F4+F5: cruce por timestamp con `GUARD_DISABLED` (`29-oct 12:17Z`) y `GUARD_POLICY_SET` (`2-nov 01:23Z`) |
| 102 | `guarda` | `cat` (`plan-approval`, `review-freeze`) | 6/6 | F4: guarda evaluada por `PreToolUse` |
| 103 | `bloqueados` | `int` (conteo `BLOCKED`) | 6/6 (suma 38: `1+29`, `6+0`, `2+0`) | F4: conteo de `PLAN_APPROVAL_BLOCKED` y `REVIEW_FREEZE_BLOCKED` en el tramo |
| 104 | `cedidos` | `int` (conteo `GUARD_STOOD_ASIDE`) | 6/6 (suma 118: `0+0`, `0+7`, `46+65`) | F4: conteo de `GUARD_STOOD_ASIDE` en el tramo |
| 105 | `disparos_total` | `int` (`bloqueados + cedidos`) | 6/6 (suma 156) | F4: denominador total de disparos de guarda del tramo |
| 106 | `tasa_cesion_pct` | `float` (%) | 6/6 | Derivada: `cedidos / disparos_total * 100` |

## `compuertas.tsv` (29 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 107 | `compuerta_idx` | `str` (`G01..G29`) | 29/29 | F4: índice cronológico de `GATE_APPROVED` (18) y `GATE_REJECTED` (11) |
| 108 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 29/29 | F4+F5: episodio de la decisión |
| 109 | `fase_grupo` | `cat` (`pre_construccion_aux`, `inception_central`, `construccion`) | 29/29 | F4+F5: clasificación por naturaleza de etapa |
| 110 | `etapa` | `cat` (etapa de la compuerta) | 29/29 | F4: etapa auditada en el evento |
| 111 | `unidad` | `cat` (`global`, `u1-*`, `u2-*`, `u3-*`, `u13-*`) | 29/29 | F4: unidad o alcance global de la compuerta |
| 112 | `tipo_decision` | `cat` (`aprobada_humana`, `aprobada_autonoma`, `request_changes`, `reopen_redo`, `reopen_jump`) | 29/29 | F4: separa 4 `Autonomous: true` y 3 reaperturas de decisiones humanas |

## `checkpoints-verificacion.tsv` (23 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 113 | `checkpoint_idx` | `str` (`CP01..CP23`) | 23/23 | F4+F5: índice cronológico de `CHECKPOINT_VERIFICATION_RECORDED` |
| 114 | `unidad` | `cat` (`u1-s0-esqueleto`, `u2-s0-fundacion`, `u13-s0-otlp`) | 23/23 (16 U1, 3 U2, 4 U13; 0 U3) | F4+F5: unidad verificada |
| 115 | `exit_code` | `int` (0, 1, 2) | 23/23 (9 ceros, 2 unos, 12 doses) | F4+F5: código de salida del comando autorizado de pruebas |
| 116 | `evidence_unchanged` | `cat` (`si`, `no`, `no_capturado_json`) | 18/23 en JSON F5 + `CP22` comprobado en F1/F4 (4 na sobrescritos en F5) | F5 (JSON instantáneas) + F1/F4 (`CP22`: `exit=0`, `verified=false` y mutación concurrente probada) |
| 117 | `verified` | `bool` (`si`/`no`) | 23/23 | F4+F5: veredicto final determinista del motor (`verified=true/false`) |
| 118 | `causa_invalidez` | `cat` (`verificado`, `fallo_comando`, `mutacion_concurrente`) | 23/23 | F4+F5: clasificación causal de cada rechazo (`CP22`: mutación concurrente) |

## `revisiones-motivos.tsv` (50 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 119 | `inv_rev_idx` | `str` (`IR01..IR50`) | 50/50 | F1: índice cronológico de invocaciones de subagentes revisores (`44 reviewer` + `6 product`) |
| 120 | `sub_idx` | `str` (FK → `subagentes.sub_idx`) | 50/50 | F1: identificador del subagente invocado |
| 121 | `ordinal_padre` | `int` (FK → `ejecuciones.ordinal`) | 50/50 | F1: ejecución principal que lanzó la revisión |
| 122 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 50/50 | F1: cohorte de la ejecución principal |
| 123 | `nivel_alcance` | `cat` (`intent`, `unidad`) | 50/50 | F1+F5: si la revisión operó sobre etapas globales del *Intent* (`19`) o de una unidad (`31`) |
| 124 | `rol_subagente` | `cat` (`reviewer`, `product`) | 50/50 | F1: rol asignado en `subagentes.tsv` |
| 125 | `agente` | `cat` (3 perfiles revisores) | 50/50 | F1: nombre del subagente en `sub_agent_start` |
| 126 | `estado` | `cat` (`success`, `error`) | 50/50 | F1: estado de cierre en `sub_agent_complete` |
| 127 | `revision_idx` | `str` (`REV01..REV44` o `na`) | 44/50 (6 na) | F4+F5: vínculo 1-a-1 con `revisiones.tsv` |
| 128 | `motivo_invocacion` | `cat` (5 motivos excluyentes) | 50/50 | F1+F4: motivo verificado en el encargo `sub_agent_start` |
| 129 | `turno_con_dev` | `bool` (`si`/`no`) | 50/50 (4 si, 46 no) | F1: indica si el turno padre incluyó además un subagente `dev` |
| 130 | `notas_motivo` | `str` (descripción sanitizada) | 50/50 | F1+F4: justificación auditable de la clasificación |
