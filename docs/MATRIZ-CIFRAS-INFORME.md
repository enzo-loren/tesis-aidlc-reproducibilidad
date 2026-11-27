# Matriz 1-a-1 de cifras del informe frente a tablas verificables

Esta matriz conecta cada cifra cuantitativa principal reportada en el Capítulo 5 y en el Anexo A (Tablas A.1–A.7) del informe con su tabla TSV en `datos/`, el filtro o fórmula exacta y el valor verificado por `scripts/verificar_todo.py`.

## 1. Controles, cambios y revisiones (M1, M2, M4 y M5 — Tabla A.4 y §5.1.1–§5.1.3)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| §5.1.1 / Tabla A.4 | Bloqueos `PreToolUse` por falta de plan aprobado (3 escrituras, 6 delegaciones) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "bloqueos_plan_aprobado"` → `sum(registros)` | `9` (`3` + `6`) |
| §5.1.1 / Tabla A.4 | Bloqueos `PreToolUse` por `review-freeze` en U1 | `controles-auditoria.tsv` | `grupo_tabla_a2 == "bloqueos_review_freeze"` | `29` |
| §5.1.1 / Tabla A.4 | Aprobaciones de compuertas (`GATE_APPROVED`) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "aprobaciones_compuertas"` | `18` |
| §5.1.1 / Tabla A.4 | Devoluciones (`GATE_REJECTED`): 8 *Request Changes*, 2 *Redo* U1, 1 salto U3 | `controles-auditoria.tsv` | `grupo_tabla_a2 == "devoluciones_compuertas"` → `sum(registros)` | `11` (`8` + `2` + `1`) |
| §5.1.1 / Tabla A.4 | Guardas cedidas (`GUARD_STOOD_ASIDE`): 11 permiso puntual U1 + 107 `relaxed` (61 `review-freeze`, 46 `plan-approval`) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "guardas_cedidas"` → `sum(registros)` | `118` (`11` + `61` + `46`) |
| §5.1.1 / Tabla A.4 | Eventos `CHANGE_ACCEPTED` bajo política `relaxed` | `controles-auditoria.tsv` | `grupo_tabla_a2 == "cambios_aceptados_relaxed"` | `4` |
| §5.1.1 / Tabla A.4 | Sensores `advisory`: 260 aprobados, 9 alertas (8 trazabilidad, 1 fuentes) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "sensores_advisory"` → `sum(registros)` | `269` (`260` + `8` + `1`) |
| §5.1.1 / Fig. 5.1 | Documentos invalidados por huellas SHA-256 al retornar a requisitos (OTLP) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "invalidaciones_otlp"` | `23` |
| §5.1.2 / Tabla A.4 | Informes de revisores: 38 `READY` (34 con `Major`; 30 con `Major` activos) y 6 `NOT-READY` | `revisiones-m4.tsv` | `count()`, `veredicto`, `major > 0`, `major_activos > 0` | `44` (`38` / `34` / `30`; `6`) |
| §5.1.3 | Reactivaciones del flujo tras pausa en 29 sesiones activas | `controles-auditoria.tsv` + `contexto-m9-sesiones.tsv` | `grupo_tabla_a2 == "reactivaciones_flujo"`; `count(sesiones)` | `13` en `29` sesiones |

## 2. Fidelidad de registro y continuidad (M3 y M6 — §5.1.2, §5.1.3, Tablas 5.1 y 5.2)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| §5.1.2 | Fidelidad M3 en U1/U2 (registros humanos concordantes) | `fidelidad-m3.tsv` | `episodio == "U1_U2"` y `incluido_m3 == "si"` | `20 / 20` |
| §5.1.2 | Fidelidad M3 en cambio OTLP (registros humanos concordantes y anomalías) | `fidelidad-m3.tsv` | `episodio == "cambio_OTLP"` y `incluido_m3 == "si"` | `30 / 32` (`2` anómalos) |
| §5.1.2 | Registros automáticos del sistema excluidos del denominador humano M3 | `fidelidad-m3.tsv` | `incluido_m3 == "no"` | `6` (`4` U1/U2 + `2` OTLP) |
| §5.1.3 / Tabla 5.1 | Entradas comparables de reanudación (7 U1/U2 y 6 OTLP; 9 situadas correctamente) | `continuidad-m6-reanudaciones.tsv` | `count()`, `situacion_esperada == "si"`, por `categoria_tabla_5_1` | `13` (`9` correctas; `4+1+1+1` y `3+2+1`) |
| §5.1.3 / Tabla 5.2 | Avance directo tras cierres normales en U1/U2 | `continuidad-m6-cierres.tsv` | `episodio == "U1_U2"`, `avance_directo / total` | `44 / 47` (`93,6 %`) |
| §5.1.3 / Tabla 5.2 | Consultas, ajustes o esperas tras cierres normales en U1/U2 | `continuidad-m6-cierres.tsv` | `episodio == "U1_U2"`, `consulta_ajuste_o_espera / total` | `3 / 47` (`6,4 %`) |
| §5.1.3 / Tabla 5.2 | Avance directo tras cierres normales en cambio OTLP | `continuidad-m6-cierres.tsv` | `episodio == "cambio_OTLP"`, `avance_directo / total` | `41 / 64` (`64,1 %`) |
| §5.1.3 / Tabla 5.2 | Redirección de unidad (`U9 -> U3`) tras cierres normales en cambio OTLP | `continuidad-m6-cierres.tsv` | `episodio == "cambio_OTLP"`, `redireccion_unidad / total` | `1 / 64` (`1,6 %`) |
| §5.1.3 / Tabla 5.2 | Consultas, ajustes o esperas tras cierres normales en cambio OTLP | `continuidad-m6-cierres.tsv` | `episodio == "cambio_OTLP"`, `consulta_ajuste_o_espera / total` | `22 / 64` (`34,4 %`) |

## 3. Créditos, tiempo y finalidad (M7 y M8 — §5.1.4 y Tabla A.5)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| §5.1.4 / Tabla A.5 | Total período observado: ejecuciones (con reporte), créditos y horas | `ejecuciones.tsv` | `count()`, `estado_creditos == "registrado"`, `sum(creditos)`, `sum(elapsed_s)/3600` | `203` (`192`), `7.080,02` cr, `47,14` h |
| Tabla A.5 | Bloque Entrega fundacional U1/U2 | `ejecuciones.tsv` | `cohorte == "U1_U2"` | `65` ejec., `4.020,44` cr, `19,15` h |
| Tabla A.5 | Bloque Cambio OTLP y retorno a U3 (total) | `ejecuciones.tsv` | `cohorte == "cambio_OTLP"` | `77` ejec., `1.821,05` cr, `23,80` h |
| §5.1.4 / Tabla A.5 | Subbloque OTLP: Preparación y revisión | `ejecuciones.tsv` | `bloque_cambio == "preparacion_revision"` | `59` (`76,6 %`), `657,63` cr (`36,1 %`), `2,64` h (`11,1 %`) |
| §5.1.4 / Tabla A.5 | Subbloque OTLP: Implementación y pruebas de U13 | `ejecuciones.tsv` | `bloque_cambio == "implementacion_pruebas"` | `15` (`19,5 %`), `1.138,39` cr (`62,5 %`), `21,08` h (`88,6 %`) |
| Tabla A.5 | Subbloque OTLP: Retorno a U3 | `ejecuciones.tsv` | `bloque_cambio == "retorno_u3"` | `3` ejec., `25,04` cr, `0,08` h |
| §5.1.4 / Tabla A.5 | Otras actividades del período observado (y % proceso) | `ejecuciones.tsv` | `cohorte == "resto"` | `61` ejec., `1.238,52` cr (`75,7 %` proceso), `4,19` h |
| Tabla A.5 nota | Finalidad global: construcción y pruebas / gestión del proceso / auxiliares | `ejecuciones.tsv` | `groupby(finalidad_m7)` sobre créditos registrados | `61,5 %` (`39`), `37,7 %` (`122`), `0,8 %` (`42`; `57,12` cr) |
| §5.1.4 / Tabla A.5 | U1/U2: 2 fallidas (`5,85 h`), 4 canceladas, 59 cierres normales (% proceso bruto / normal) | `ejecuciones.tsv` | `cohorte == "U1_U2"` por `motivo_cierre` y `finalidad_m7` | `1.282,53` cr (`5,85 h`) / `1,88` cr / `2.736,03` cr; `23,2 %` bruto / `34,1 %` normal (`933,96` cr) |
| §5.1.4 / Fig. 5.7 | Gestión del proceso en cambio OTLP | `ejecuciones.tsv` | `cohorte == "cambio_OTLP"` y `finalidad_m7 == "gestion_proceso"` | `798,16` cr (`43,8 %`) |
| §5.1.4 | Peso de subagentes en los 2 episodios focales (`142` ejec.) | `ejecuciones.tsv` | `cohorte in {U1_U2, cambio_OTLP}` y `n_subagentes > 0` | `45 / 142` (`31,7 %` ejec.) → `84,7 %` créditos |
| §5.1.4 | Ejecuciones donde los revisores fueron los únicos subagentes | `ejecuciones.tsv` + `subagentes.tsv` | Padres con conjunto de roles `== {"reviewer"}` | `31` ejec., `1.652,16` cr (`23,3 %` total) |
| Anexo A / Tabla A.2 | Ejecuciones sin partida de crédito y causas en `kiro.log` | `ejecuciones-sin-credito.tsv` | `count()`, `groupby(causa_kiro_log)` | `11` (`7` `ModelThrottleError`, `4` `Abort triggered`) |
| Tabla A.2 / Codebook | Prueba de sensibilidad de las 42 auxiliares (cota máxima si 100 % → proceso) | `ejecuciones.tsv` | `cr_aux / cr_universo * 100` | `+0,8 pp` global, `+0,5 pp` U1/U2 normales, `+1,0 pp` OTLP |

## 4. Actividad y trazas de los 117 subagentes (Tabla A.6 y §5.1.1–§5.1.4)

| Dimensión | Cifra verificada | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| Cobertura de subagentes | 117 subagentes (111 `success`, 6 `error`) | `subagentes.tsv` | `count()`, `groupby(estado)` | `117` (`111` / `6`) |
| Modelos reales ejecutados (total) | 65 Opus 5.5, 29 Haiku 5.5, 23 Sonnet 5.5 | `subagentes.tsv` | `groupby(modelo_real)` | `65` / `29` / `23` |
| Modelos reales por cohorte | U1/U2 (44): 33/8/3; OTLP (48): 12/14/22; Resto (25): 20/1/4 (Opus/Sonnet/Haiku) | `subagentes.tsv` | `groupby(cohorte, modelo_real)` | `44` / `48` / `25` |
| Esfuerzo en episodios focales | U1/U2: 36 `high`, 5 `medium`, 3 `low`; OTLP: 27 `medium`, 20 `high`, 1 `low` | `subagentes.tsv` | `groupby(cohorte, effort_level)` | `36/5/3` y `27/20/1` |
| Desglose por rol (Tabla A.6-B) | `dev` 63, `reviewer` 44, `product` 6, `composer` 3, `architect` 1 | `subagentes.tsv` | `groupby(rol)` (modelos, herramientas, API, ventanas) | `63 / 44 / 6 / 3 / 1` |
| Ventanas de delegación | Total `32,45 h` (mediana `5,62 min`); U1/U2 `12,15 h` (`6,46 min`), OTLP `18,67 h` (`11,22 min`), Resto `1,63 h` (`3,70 min`) | `subagentes.tsv` | `sum(ventana_s)/3600`, `median(ventana_s)/60` | `32,45 h` / `5,62 min` |
| Herramientas ejecutadas | 7.341 en subagentes (3.857 U1/U2, 2.685 OTLP, 799 resto) + 3.597 conductor = 10.938 | `subagentes.tsv` + `ejecuciones.tsv` | `sum(herramientas_total)` + `sum(n_herramientas_conductor)` | `7.341` + `3.597` = `10.938` |
| Denegaciones en subagentes | 14 totales: 9 `aidlc engine *`, 3 advertencia 2.º plano, 2 error parseo shell | `subagentes-denegaciones.tsv` | `groupby(categoria_denegacion)` | `14` (`9` / `3` / `2`) |
| Llamadas API LLM en `kiro.log` | 103/117 subagentes = 4.057 llamadas (2.011 U1/U2 [72,1 %], 1.815 OTLP [71,7 %], 231 resto) | `subagentes.tsv` + `ejecuciones.tsv` | `llamadas_api_kiro_log != "na"`, proporción frente a `llamadas_api_conductor` | `4.057` (`72,1 %` U1/U2; `71,7 %` OTLP) |
| *Payload* pico por subagente | Mediana 532.603 chars; máximo 2.244.959 chars | `subagentes.tsv` | `median / max(payload_pico_chars)` (`n = 103`) | `532.603` / `2.244.959` |
| Auto-compactación en subagente | 1 evento en subagente desarrollador (ordinal 65, U1/U2) al 80,17 % | `subagentes.tsv` | `autocompactacion == "si"` | `1` (ordinal `65`, `80,17 %`) |

## 5. Contexto y recuperación bajo demanda (M9 — §5.1.4 y Tabla A.7)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| §5.1.4 / Tabla A.7-A | Primera lectura en 27 sesiones comparables (26/27 antes de herramientas) | `contexto-m9-sesiones.tsv` | `primera_lectura_pct != "na"` (`mean`, `min`, `max`) | `7,3 %` (`6,8`–`7,6 %`), `26/27` |
| §5.1.4 / Tabla A.7-A | Última lectura en primeros 5 min (8 sesiones ≥ 20 %: 21,15–36,94 %; 10 activas al min 5: mediana 21,39 %, media 23,41 %) | `contexto-m9-sesiones.tsv` | `lectura_5min_pct`, `activa_al_min5 == "si"` | `16,0 %` (`7,3`–`36,9 %`); `8/27`; `21,39 %` / `23,41 %` |
| §5.1.4 / Tabla A.7-A | Última lectura al cierre de sesión | `contexto-m9-sesiones.tsv` | `cierre_pct` (`n = 27`) | `40,7 %` (`7,5`–`79,6 %`) |
| §5.1.4 / Tabla A.7-B | Lecturas explícitas en primeros 5 min (18 sesiones, 190 relecturas) | `contexto-m9-lecturas-5min.tsv` + `contexto-m9-sesiones.tsv` | `sum(lecturas)`, `sum(bytes_total)/1e6`, por `categoria` | `426` lect., `4,40` MB (`193`/`2,44`, `99`/`1,00`, `36`/`0,30`, `98`/`0,66`) |
| §5.1.4 / Tabla A.7-C | Crecimiento de archivos del *Intent* frente a ocupación inicial por tramo (1–9, 10–19, 20–29) | `contexto-m9-sesiones.tsv` | `groupby(tramo_cronologico)` → `mean(n_archivos_intent)`, `mean(primera_lectura_pct)` | `136` (`8`, `7,25 %`), `294` (`9`, `7,33 %`), `360` (`10`, `7,41 %`) |

## 6. Auditoría ciega de concordancia inter-codificador (Tabla A.3, §3.6 y §5.4)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor verificado |
|---|---|---|---|---:|
| §5.4 / Tabla A.3 | Acuerdo global en muestra estratificada (`n = 56`, semilla `20261127`) | `concordancia-irr.tsv` | `sum(acuerdo) / count()`, promedios ponderados por $n_b$ | `50/56` (`89,29 %`), $\kappa_{\text{pond}} = 0,5807$, $\text{AC1}_{\text{pond}} = 0,8623$ |
| §5.4 / Tabla A.3 | Bloque M3 (fidelidad en auditoría, $q = 2$) | `concordancia-irr.tsv` | `bloque == "M3"` | `14/16` (`87,50 %`), $\kappa = 0,0000$, $\text{AC1} = 0,8584$ |
| §5.4 / Tabla A.3 | Bloque M6 (continuación tras cierres, $q = 3$) | `concordancia-irr.tsv` | `bloque == "M6"` | `20/24` (`83,33 %`), $\kappa = 0,6883$, $\text{AC1} = 0,7730$ |
| §5.4 / Tabla A.3 | Bloque M7 (finalidad y frontera auxiliar, $q = 3$) | `concordancia-irr.tsv` | `bloque == "M7"` | `16/16` (`100,00 %`), $\kappa = 1,0000$, $\text{AC1} = 1,0000$ |
