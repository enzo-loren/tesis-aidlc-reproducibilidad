# Diccionario de campos de `datos/`

Inventario de los 130 campos de las 15 tablas TSV anonimizadas del estudio. Para cada campo se indica el tipo o unidad, la cobertura (filas con valor sobre el total de la tabla) y la fuente primaria de la que se deriva (F1–F7, descritas en el anexo A del informe).

Fuentes primarias: F1 transcripciones del agente conductor en Kiro CLI; F2 transcripciones de subagentes; F3 registros de ejecución de Kiro CLI (`kiro.log`); F4 registro de auditoría de AI-DLC (`audit/`); F5 estado, grafo, revisiones y *checkpoints* de AI-DLC; F6 instrumento externo de captura pasiva; F7 recodificación ciega.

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
| 9 | `finalidad_m7` | `cat` (`construccion_pruebas`, `gestion_proceso`, `auxiliar_sin_herramientas`) | 203/203 | F1: regla determinista sobre `tool_call` y `sub_agent_start` (libro de códigos) |
| 10 | `subtipo_auxiliar` | `cat` (4 subtipos auxiliares o `na`) | 42/203 (161 na) | F1+F3: desglose de las 42 ejecuciones sin herramientas código/`aidlc/` |
| 11 | `n_herramientas_conductor` | `int` (conteo) | 203/203 | F1: conteo de `tool_call` emitidos en la ejecución principal |
| 12 | `n_subagentes` | `int` (conteo) | 203/203 | F1: conteo de `sub_agent_start` asociados al `parentExecutionId` |
| 13 | `llamadas_api_conductor` | `int` (conteo) | 203/203 (178 con log; 25 ceros en `S01/S02` por rotación) | F3: peticiones `q.create_response.request` de la ejecución principal en `kiro.log` |

## `subagentes.tsv` (117 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 14 | `sub_idx` | `str` (`SUB001..SUB117`) | 117/117 | F1: índice cronológico de `sub_agent_start` |
| 15 | `ordinal_padre` | `int` (FK → `ejecuciones.ordinal`) | 117/117 | F1: resolución de `sub_agent_start.parentExecutionId` |
| 16 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 117/117 | F1: heredada de la ejecución principal |
| 17 | `rol` | `cat` (`dev`, `reviewer`, `product`, `composer`, `architect`) | 117/117 | F1: mapeo de rol desde `subAgentName` |
| 18 | `agente` | `cat` (7 perfiles exactos de AI-DLC) | 117/117 | F1: `sub_agent_start.subAgentName` |
| 19 | `modelo_real` | `cat` (`claude-opus`, `sonnet`, `haiku-5.5`) | 117/117 | F2 (115 `reasoningModelId`) + F3 (2 `modelId` en cancelados) |
| 20 | `effort_level` | `cat` (`high`, `medium`, `low`, `no_registrado`) | 117/117 (103 con log) | F3: `invoke_subagent.starting.effortLevel` en `kiro.log` |
| 21 | `estado` | `cat` (`success`, `error`) | 117/117 | F1: `sub_agent_complete.status` |
| 22 | `ventana_s` | `float` (segundos) | 117/117 | F1: `sub_agent_complete.timestamp - sub_agent_start.timestamp` |
| 23 | `herramientas_total` | `int` (conteo) | 117/117 | F2: total de eventos `tool_call` en `sub-executions/*.jsonl` |
| 24 | `herramientas_aprobadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "approved"` |
| 25 | `herramientas_completadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "completed"` |
| 26 | `herramientas_fallidas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "failed"` |
| 27 | `herramientas_denegadas` | `int` (conteo) | 117/117 | F2: `tool_call.status == "denied"` |
| 28 | `denegadas_aidlc_engine` | `int` (0 o 1) | 117/117 | F2: subconjunto de denegaciones sobre invocaciones `aidlc engine *` |
| 29 | `llamadas_api_kiro_log` | `int` (conteo) | 103/117 (14 na) | F3: `q.create_response.request` vinculado por `turnId == subSessionId` |
| 30 | `payload_pico_chars` | `int` (caracteres) | 103/117 (14 na) | F3: máximo de `chars`/`bodyLength` de petición API del subagente |
| 31 | `autocompactacion` | `bool` (`si`/`no`) | 117/117 | F3: presencia de evento `summarization.triggered` |
| 32 | `compactacion_pct_proyectado` | `float` (%) | 1/117 (`SUB038`) | F3: `summarization.triggered.projectedUsagePercent` |

## `subagentes-denegaciones.tsv` (14 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 33 | `sub_idx` | `str` (FK → `subagentes.sub_idx`) | 14/14 (12 únicos) | F2: identificador del subagente que recibió denegación |
| 34 | `ordinal_padre` | `int` (FK → `ejecuciones.ordinal`) | 14/14 (10 ejecuciones) | F1+F2: ejecución principal del subagente denegado |
| 35 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 14/14 | F1: cohorte de la ejecución principal |
| 36 | `rol` | `cat` (`reviewer`, `composer`, `dev`) | 14/14 | F1: rol del subagente afectado |
| 37 | `herramienta` | `str` (`execute_bash`) | 14/14 | F2: nombre de herramienta en `tool_call` denegado |
| 38 | `categoria_denegacion` | `cat` (3 categorías de rechazo) | 14/14 | F2: clasificación del motivo en `tool_result` (perfil motor, sintaxis, bg) |
| 39 | `patron_comando_sanitizado` | `str` (comando anonimizado) | 14/14 | F2: comando sanitizado de `tool_call.input.command` |

## `controles-auditoria.tsv` (18 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 40 | `metrica` | `cat` (`M1`, `M2`, `M4`, `M5`) | 18/18 | F4: métrica principal a la que aporta el renglón agregado |
| 41 | `grupo_tabla_a2` | `cat` (10 grupos temáticos) | 18/18 | F4: agrupación para tabla resumen del anexo A |
| 42 | `evento_auditoria` | `cat` (11 tipos de evento AI-DLC) | 18/18 | F4: código de evento en `audit/` (`GATE_APPROVED`, `GUARD_STOOD_ASIDE`, etc.) |
| 43 | `subcategoria` | `str` (18 subcategorías únicas) | 18/18 | F4: desglose fino por guarda, autoridad o severidad |
| 44 | `descripcion` | `str` (etiqueta descriptiva) | 18/18 | F4: descripción legible del conteo |
| 45 | `registros` | `int` (conteo) | 18/18 | F4: conteo de eventos en `audit/` (`invalidaciones_otlp=23` vía `STAGE_JUMPED`) |

## `revisiones-m4.tsv` (44 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 46 | `revision_idx` | `str` (`REV01..REV44`) | 44/44 | F4+F5: índice cronológico de eventos `REVIEW_COMPLETED` |
| 47 | `unidad` | `cat` (`global`, `u1-*`, `u2-*`, `u3-*`) | 44/44 | F4+F5: ámbito o unidad revisada |
| 48 | `etapa` | `cat` (10 etapas evaluadas) | 44/44 | F4+F5: etapa revisada en el informe JSON |
| 49 | `revisor` | `cat` (agentes revisores) | 44/44 | F4+F5: nombre del subagente revisor emisor |
| 50 | `veredicto` | `cat` (`READY`, `NOT-READY`) | 44/44 | F4+F5: campo `verdict` del informe de revisión |
| 51 | `hallazgos_total` | `int` (conteo) | 44/44 | F5: `len(findings)` en `.aidlc-engine/reviews/**/*.json` |
| 52 | `major` | `int` (conteo) | 44/44 | F5: conteo de hallazgos con `severity == "Major"` |
| 53 | `minor` | `int` (conteo) | 44/44 | F5: conteo de hallazgos con `severity == "Minor"` |
| 54 | `otras_severidades` | `int` (conteo) | 44/44 | F5: hallazgos `Info`/`Low`/`Observation` |
| 55 | `activos` | `int` (conteo) | 44/44 | F5: hallazgos con estado no resuelto (`status != "Resolved"`) |
| 56 | `major_activos` | `int` (`0..4`) | 44/44 | F5: hallazgos `Major` activos al emitir el veredicto (4 `NOT-READY` con 4) |
| 57 | `repeticion_misma_huella` | `bool` (`si`/`no`) | 44/44 | F5: igualdad de `artifact_fingerprint` del plan (12 filas, 3 clústeres; las versiones de código o requisitos diferían en cada pasada) |

## `fidelidad-m3.tsv` (58 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 58 | `registro_idx` | `str` (`M3_01..M3_58`) | 58/58 | F4: índice cronológico de registros evaluados en M3 |
| 59 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`) | 58/58 | F1+F4: episodio focal al que pertenece el evento |
| 60 | `evento_auditoria` | `cat` (`Question Answered`, `Plan Approval Recorded`, `Gate Approved`, `Gate Rejected`) | 58/58 | F4: tipo de evento asentado en `audit/` |
| 61 | `etapa` | `cat` (7 etapas) | 58/58 | F4: etapa en la que se registró la decisión |
| 62 | `unidad` | `cat` (`global`, `u1-*`, `u2-*`, `u3-*`, `u13-*`) | 58/58 | F4: unidad asociada al registro (incluye `u3-s1-ver` en `M3_25`) |
| 63 | `origen` | `cat` (`humano`, `automatico_autonomo`, `automatico_redo`) | 58/58 | F1+F4: presencia de respaldo humano o emisión automática del motor |
| 64 | `incluido_m3` | `bool` (`si`/`no`) | 58/58 | F1+F4: regla de inclusión en el denominador humano de M3 |
| 65 | `resultado_m3` | `cat` (`concordante`, `anomalo_indeterminado`, `excluido_automatico`) | 58/58 | F1+F4: resultado tras cotejo semántico (libro de códigos; revisado en muestra F7) |
| 66 | `codigo_categoria` | `cat` (14 códigos M3) | 58/58 | F1+F4: código fino de correspondencia o anomalía |

## `continuidad-m6-reanudaciones.tsv` (13 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 67 | `reanudacion_idx` | `str` (`R01..R13`) | 13/13 | F1+F4: índice cronológico de reanudaciones comparables |
| 68 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`) | 13/13 | F1: episodio focal de la sesión |
| 69 | `sesion_idx` | `str` (FK → `S03..S29`) | 13/13 | F1: sesión en la que ocurre el intento de reanudación |
| 70 | `ordinal_inicio` | `int` (FK → `ejecuciones.ordinal`) | 13/13 | F1: primera ejecución de la sesión reanudada |
| 71 | `etapa_previa` | `cat` (etapa en directiva previa) | 13/13 | F5: etapa registrada en `aidlc-state.md` / directiva congelada previa |
| 72 | `unidad_previa` | `cat` (7 unidades/`global`) | 13/13 | F5: unidad registrada antes de pausar |
| 73 | `categoria_tabla_5_1` | `cat` (7 desenlaces de reanudación) | 13/13 | F1+F4+F5: clasificación operativa (libro de códigos) |
| 74 | `situacion_esperada` | `bool` (`si`/`no`) | 13/13 (9 si, 4 no) | F1+F4+F5: concordancia entre unidad/etapa reanudada y expectativa previa |

## `continuidad-m6-cierres.tsv` (111 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 75 | `cierre_idx` | `str` (`C001..C111`) | 111/111 | F1: índice cronológico de cierres normales con trabajo pendiente |
| 76 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`) | 111/111 | F1: episodio focal |
| 77 | `ordinal_cierre` | `int` (FK → `ejecuciones.ordinal`) | 111/111 | F1: ordinal de la ejecución cerrada normalmente con pendiente |
| 78 | `motivo_cierre_pendiente` | `cat` (7 motivos de pendiente) | 111/111 | F1+F4+F5: obligación abierta detectada al cerrar la ejecución |
| 79 | `categoria_continuacion` | `cat` (`avance_directo`, `redireccion_unidad`, `consulta_ajuste_o_espera`) | 111/111 | F1+F4: clasificación de la ejecución siguiente (libro de códigos; revisada en muestra F7) |
| 80 | `subcategoria_origen` | `cat` (16 subcategorías finas) | 111/111 | F1+F4: detalle de la acción observada en la ejecución siguiente |

## `contexto-m9-sesiones.tsv` (29 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 81 | `sesion_idx` | `str` (`S01..S29`) | 29/29 | F1: índice cronológico de sesiones activas |
| 82 | `tramo_cronologico` | `cat` (`1_9`, `10_19`, `20_29`) | 29/29 | F1: bloque cronológico de madurez del repositorio |
| 83 | `n_turnos` | `int` (conteo) | 29/29 | F1: número de ejecuciones principales dentro de la sesión |
| 84 | `n_archivos_intent` | `int` (conteo archivos) | 29/29 | F6: archivos bajo el *Intent* en la instantánea `session-start` |
| 85 | `bytes_steering` | `int` (bytes) | 29/29 | F6: tamaño total en bytes de los 3 archivos de *steering* al arrancar |
| 86 | `primera_lectura_pct` | `float` ( % ventana 1M) | 27/29 (`S05`,`S19 na`) | F1: primera marca `contextUsage.usagePercentage` de la sesión |
| 87 | `primera_antes_herramientas` | `bool` (`si`/`no`) | 27/29 (26 si, 1 no) | F1: si la primera lectura precedió a cualquier `tool_call` |
| 88 | `lectura_5min_pct` | `float` ( % ventana 1M) | 27/29 (2 na) | F1: última marca `contextUsage.usagePercentage` en `t <= 300 s` |
| 89 | `cierre_pct` | `float` ( % ventana 1M) | 27/29 (2 na) | F1: última marca `contextUsage.usagePercentage` de la sesión |
| 90 | `activa_al_min5` | `bool` (`si`/`no`) | 29/29 | F1: si la primera ejecución siguió activa al minuto 5 |
| 91 | `lecturas_5min` | `int` (llamadas `read_file`) | 29/29 (suma 426) | F1: total de llamadas de lectura en los primeros 5 min |
| 92 | `archivos_distintos_5min` | `int` (pares distintos) | 29/29 (suma 236) | F1: archivos únicos leídos por sesión en `t <= 300 s` |
| 93 | `relecturas_5min` | `int` (segmentos paginados) | 29/29 (suma 190) | F1: nombre heredado del TSV; corresponde a 190 segmentos paginados (177 con `limit=200` y 13 con límites variables; `0/426` bloques idénticos repetidos) |
| 94 | `bytes_lecturas_5min` | `int` (bytes leídos) | 29/29 (suma 4,40 MB) | F1: suma de bytes devueltos por lecturas en `t <= 300 s` |

## `contexto-m9-lecturas-5min.tsv` (4 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 95 | `categoria` | `cat` (4 categorías documentales) | 4/4 | F1: clasificación de ruta leída (protocolos AI-DLC, *Inception*, *Construction*, otros) |
| 96 | `lecturas` | `int` (llamadas) | 4/4 (suma 426) | F1: agregación de `read_file`/`read_files` en `t <= 300 s` |
| 97 | `bytes_total` | `int` (bytes) | 4/4 (4.402.251 B) | F1: suma exacta de bytes por categoría |
| 98 | `mb_decimal` | `float` (`MB`, base `10^6`) | 4/4 (4,40 MB) | F1: `bytes_total / 1.000.000` |
| 99 | `pct_bytes` | `float` (%) | 4/4 (100,0 %) | F1: proporción de `bytes_total` sobre el total de lecturas 5 min |

## `ejecuciones-sin-credito.tsv` (11 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 100 | `ordinal` | `int` (FK → `ejecuciones.ordinal`) | 11/11 | F1: ejecuciones con `estado_creditos == "resumen_sin_partida"` |
| 101 | `sesion_idx` | `str` (`S05`, `S17`, `S19`, `S20`, `S21`) | 11/11 | F1: sesión de la ejecución sin partida (`S21` concentra 4 filas: `144, 158–160`) |
| 102 | `cohorte` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 11/11 | F1: cohorte de la ejecución |
| 103 | `motivo_cierre` | `cat` (`error`, `cancelled`) | 11/11 | F1: `turn_end.stopReason` (`7 error`, `4 cancelled`) |
| 104 | `causa_kiro_log` | `cat` (`ModelThrottleError`, `Abort triggered`) | 11/11 | F3: diagnóstico exacto extraído de `kiro.log` |
| 105 | `duracion_s` | `float` (segundos) | 11/11 | F1: duración de la ejecución sin partida facturada |
| 106 | `n_herramientas_conductor` | `int` (0) | 11/11 | F1: comprobación de cero herramientas invocadas |
| 107 | `n_subagentes` | `int` (0) | 11/11 | F1: comprobación de cero delegaciones iniciadas |

## `concordancia-irr.tsv` (56 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 108 | `item_id` | `str` (`M3-01..M7-16`) | 56/56 | F7: identificador anónimo del ítem muestreado (semilla 20261127) |
| 109 | `bloque` | `cat` (`M3`, `M6`, `M7`) | 56/56 | F7: estrato (16 M3, 24 M6, 16 M7) |
| 110 | `etiqueta_referencia` | `int` (`1..3`) | 56/56 | F7: etiqueta numérica de referencia (GPT Sol 5.6 / regla M7) |
| 111 | `etiqueta_humano` | `int` (`1..3`) | 56/56 | F7: etiqueta asignada en recodificación ciega del autor |
| 112 | `acuerdo` | `int` (0 o 1) | 56/56 | F7: indicador binario de concordancia exacta |

## `guardas-regimen.tsv` (6 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 113 | `regimen_cronologico` | `cat` (`strict_integro`, `strict_post_guard_disabled`, `relaxed`) | 6/6 (`3 reg. × 2 guardas`) | F4+F5: cruce por timestamp con `GUARD_DISABLED` (`29-oct 12:17Z`) y `GUARD_POLICY_SET` (`2-nov 01:23Z`) |
| 114 | `guarda` | `cat` (`plan-approval`, `review-freeze`) | 6/6 | F4: guarda evaluada por `PreToolUse` |
| 115 | `bloqueados` | `int` (conteo `BLOCKED`) | 6/6 (suma 38: `1+29`, `6+0`, `2+0`) | F4: conteo de `PLAN_APPROVAL_BLOCKED` y `REVIEW_FREEZE_BLOCKED` en el tramo |
| 116 | `cedidos` | `int` (conteo `GUARD_STOOD_ASIDE`) | 6/6 (suma 118: `0+0`, `0+7`, `46+65`) | F4: conteo de `GUARD_STOOD_ASIDE` en el tramo |
| 117 | `disparos_total` | `int` (`bloqueados + cedidos`) | 6/6 (suma 156) | F4: denominador total de disparos de guarda del tramo |
| 118 | `tasa_cesion_pct` | `float` (%) | 6/6 | Derivada: `cedidos / disparos_total * 100` |

## `compuertas-m1.tsv` (29 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 119 | `compuerta_idx` | `str` (`G01..G29`) | 29/29 | F4: índice cronológico de `GATE_APPROVED` (18) y `GATE_REJECTED` (11) |
| 120 | `episodio` | `cat` (`U1_U2`, `cambio_OTLP`, `resto`) | 29/29 | F4+F5: episodio de la decisión |
| 121 | `fase_grupo` | `cat` (`pre_construccion_aux`, `inception_central`, `construccion`) | 29/29 | F4+F5: clasificación por naturaleza de etapa |
| 122 | `etapa` | `cat` (etapa de la compuerta) | 29/29 | F4: etapa auditada en el evento |
| 123 | `unidad` | `cat` (`global`, `u1-*`, `u2-*`, `u3-*`, `u13-*`) | 29/29 | F4: unidad o alcance global de la compuerta |
| 124 | `tipo_decision` | `cat` (`aprobada_humana`, `aprobada_autonoma`, `request_changes`, `reopen_redo`, `reopen_jump`) | 29/29 | F4: separa 4 `Autonomous: true` y 3 reaperturas de decisiones humanas |

## `checkpoints-verificacion.tsv` (23 filas)

| # | Campo | Tipo / unidad | Cobertura | Origen |
|---:|---|---|---|---|
| 125 | `checkpoint_idx` | `str` (`CP01..CP23`) | 23/23 | F4+F5: índice cronológico de `CHECKPOINT_VERIFICATION_RECORDED` |
| 126 | `unidad` | `cat` (`u1-s0-esqueleto`, `u2-s0-fundacion`, `u13-s0-otlp`) | 23/23 (16 U1, 3 U2, 4 U13; 0 U3) | F4+F5: unidad verificada |
| 127 | `exit_code` | `int` (0, 1, 2) | 23/23 (9 ceros, 2 unos, 12 doses) | F4+F5: código de salida del comando autorizado de pruebas |
| 128 | `evidence_unchanged` | `cat` (`si`, `no`, `no_capturado_json`) | 18/23 en JSON F5 + `CP22` comprobado en F1/F4 (4 na sobrescritos en F5) | F5 (JSON instantáneas) + F1/F4 (`CP22`: `exit=0`, `verified=false` y mutación concurrente probada) |
| 129 | `verified` | `bool` (`si`/`no`) | 23/23 | F4+F5: veredicto final determinista del motor (`verified=true/false`) |
| 130 | `causa_invalidez` | `cat` (`verificado`, `fallo_comando`, `mutacion_concurrente`) | 23/23 | F4+F5: clasificación causal de cada rechazo (`CP22`: mutación concurrente) |
