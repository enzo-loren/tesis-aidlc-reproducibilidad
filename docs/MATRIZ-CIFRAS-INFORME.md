# Matriz de cifras del informe

Relación entre las cifras del informe, su tabla en `datos/` (`13` tablas, `125` campos), el filtro aplicado y el valor calculado por `scripts/verificar_todo.py`.

## 1. Controles, cambios, checkpoints y revisiones (M1, M2, M3 y M4)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor recalculado |
|---|---|---|---|---:|
| §4.1.1 / Tabla A.3 | Bloqueos `PreToolUse` por falta de plan aprobado (3 escrituras, 6 delegaciones) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "bloqueos_plan_aprobado"` → `sum(registros)` | `9` (`3` + `6`) |
| §4.1.1 / Tabla A.3 | Bloqueos `PreToolUse` por `review-freeze` en U1 | `controles-auditoria.tsv` | `grupo_tabla_a2 == "bloqueos_review_freeze"` | `29` |
| §4.1.1 / Tabla A.3 | Cesión de guardas por régimen cronológico: `strict` íntegro (`0/30`), tramo tras `GUARD_DISABLED` (`0/6` plan + `7/7` freeze = `7/13`, `53,8 %`), `relaxed` (`46/48` plan + `65/65` freeze = `111/113`, `98,2 %`), global (`118/156`, `75,6 %`); `36/36` bloqueos (`0,0 %` cesión) en guardas activas bajo `strict` | `guardas-regimen.tsv` + `controles-auditoria.tsv` | `groupby(regimen_cronologico, guarda)` → `cedidos / disparos_total * 100` | `0,0 %` activas `strict`; `53,8 %` intermedio; `98,2 %` `relaxed`; `75,6 %` global (`38` bloq., `118` ced.) |
| §4.1.1 / Tabla A.3 | Aprobaciones de compuertas (`GATE_APPROVED`): 14 humanas y 4 autónomas | `compuertas.tsv` + `controles-auditoria.tsv` | `tipo_decision in {"aprobada_humana", "aprobada_autonoma"}` | `18` (`14` + `4`) |
| §4.1.1 / Tabla A.3 | Rechazos en compuertas (`GATE_REJECTED`): 8 *Request Changes* humanos (`8/16 = 50,0 %` en *Inception* central frente a `0/4` en `code-generation`), 2 *Redo* U1, 1 salto U3 | `compuertas.tsv` + `controles-auditoria.tsv` | `groupby(fase_grupo, tipo_decision)` | `11` (`8` + `2` + `1`); `50,0 %` *Inception*, `0,0 %` `code-gen` |
| §4.1.1 / Tabla A.3 | Eventos `CHANGE_ACCEPTED` bajo política `relaxed` | `controles-auditoria.tsv` | `grupo_tabla_a2 == "cambios_aceptados_relaxed"` | `4` |
| §4.1.1 / Tabla A.3 | Documentos dependientes invalidados al retornar a requisitos (cambio OTLP) | `controles-auditoria.tsv` | `grupo_tabla_a2 == "invalidaciones_otlp"` | `23` |
| §4.1.1 / Tabla A.3 | Comprobaciones de *checkpoints* (`CHECKPOINT_VERIFICATION_RECORDED`): `15/23` (`65,2 %`) no verificados (`14` fallo de comando + `1` mutación concurrente `CP22`), `8/23` verificados; `16` U1, `3` U2, `4` U13 | `checkpoints-verificacion.tsv` | `groupby(verified, causa_invalidez, unidad, exit_code)` | `23` (`15` no verif. [`65,2 %`]: `14` comando + `1` `CP22`; `8` verif.) |
| §4.1.2 / Tabla A.3 | Informes de revisores: 38 `READY` (34 con `Major`; `30/38 = 78,9 %` con `60 Major` activos; `4/38 = 10,5 %` con 3 `Major` activos) y 6 `NOT-READY` (2 con 3 `Major`, 4 con 4 `Major`); `454/582` (`78,0 %`) hallazgos activos y `82/125` (`65,6 %`) `Major` activos | `revisiones.tsv` | `count()`, `sum(hallazgos_total)`, `sum(activos)`, `sum(major)`, `sum(major_activos)`, por `veredicto` | `44` (`38`/`6`; `454/582` [`78,0 %`]; `82/125` `Major` [`65,6 %`]; `60` en `READY`; `4` con `3`) |
| §4.1.3 / Tabla A.3 | Reactivaciones del flujo tras pausa en 29 sesiones activas | `controles-auditoria.tsv` + `contexto-sesiones.tsv` | `grupo_tabla_a2 == "reactivaciones_flujo"`; `count(sesiones)` | `13` en `29` sesiones |

## 2. Recuperación al reanudar sesiones (M5: §4.1.3, Tabla 4.3)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor recalculado |
|---|---|---|---|---:|
| §4.1.3 / Tabla 4.3 | Reanudaciones registradas (7 U1/U2 y 6 OTLP; 9 en el punto esperado) | `continuidad-reanudaciones.tsv` | `count()`, `situacion_esperada == "si"`, por `categoria_reanudacion` | `13` (`9` esperadas; `4+1+1+1` y `3+2+1`) |

## 3. Créditos, tiempo y finalidad (M6 y M7: §4.1.4 y Tabla A.4)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor recalculado |
|---|---|---|---|---:|
| §4.1.4 / Tabla A.4 | Total período observado: ejecuciones (con reporte), créditos y horas | `ejecuciones.tsv` | `count()`, `estado_creditos == "registrado"`, `sum(creditos)`, `sum(elapsed_s)/3600` | `203` (`192`), `7.080,02` cr, `47,14` h |
| Tabla A.4 | Bloque Entrega inicial U1/U2 | `ejecuciones.tsv` | `cohorte == "U1_U2"` | `65` ejec., `4.020,44` cr, `19,15` h |
| Tabla A.4 | Bloque Cambio OTLP y retorno a U3 (total) | `ejecuciones.tsv` | `cohorte == "cambio_OTLP"` | `77` ejec., `1.821,05` cr, `23,80` h |
| §4.1.4 / Tabla A.4 | Subbloque OTLP: Preparación y revisión | `ejecuciones.tsv` | `bloque_cambio == "preparacion_revision"` | `59` (`76,6 %`), `657,63` cr (`36,1 %`), `2,64` h (`11,1 %`) |
| §4.1.4 / Tabla A.4 | Subbloque OTLP: Implementación y pruebas de U13 | `ejecuciones.tsv` | `bloque_cambio == "implementacion_pruebas"` | `15` (`19,5 %`), `1.138,39` cr (`62,5 %`), `21,08` h (`88,6 %`) |
| Tabla A.4 | Subbloque OTLP: Retorno a U3 | `ejecuciones.tsv` | `bloque_cambio == "retorno_u3"` | `3` ejec., `25,04` cr, `0,08` h |
| §4.1.4 / Tabla A.4 | Otras actividades del período observado (y % fuera de construcción) | `ejecuciones.tsv` | `cohorte == "resto"` | `61` ejec., `1.238,52` cr (`81,9 %` fuera de construcción), `4,19` h |
| §4.1.4 / Tabla A.4 nota | Finalidad global: construcción y pruebas / actividades fuera de construcción / auxiliares | `ejecuciones.tsv` | `groupby(finalidad)` sobre créditos registrados | `60,4 %` (`36`; `4.276,43` cr), `38,8 %` (`125`; `2.746,46` cr), `0,8 %` (`42`; `57,12` cr) |
| §4.1.4 / Fig. 4.3 | Desglose por naturaleza M6 (período completo) | `ejecuciones.tsv` | `groupby(naturaleza)` | construcción `60,4 %` (`4.276,43`), revisión/QA `22,1 %` (`1.564,73`), especificación/diseño `10,0 %` (`705,63`), orquestación `6,7 %` (`476,11`), auxiliar `0,8 %` (`57,12`) |
| §4.1.4 / Fig. 4.3 | Separación por alcance M6 (*Intent* vs. Unidad vs. Transversal) | `ejecuciones.tsv` | `groupby(nivel_alcance, bloque_alcance)` | *Intent* `980,96` cr (`13,9 %`: `585,90` inicial + `395,06` revalidación OTLP); Unidad `6.079,41` cr (`85,9 %`, `70,3 %` construcción y `6,1 %` orquestación); Transversal `19,64` cr (`0,3 %`) |
| §4.1.4 | Catálogo de las 50 invocaciones de subagentes revisores (`44 reviewer` + `6 product`) | `revisiones-motivos.tsv` | `groupby(motivo_invocacion)` | `19` primera pasada (`949,17` cr sin `dev`), `11` re-revisión (`378,81`), `4` revalidación OTLP (`162,72`), `11` burocrática/*ripple* (`317,78`), `5` error técnico (`8,63` en turno exclusivo); `44` informes + `6` sin informe |
| §4.1.4 / Tabla A.4 nota | Densidad de créditos por hora-reloj en turnos facturados (fuera de construcción frente a construcción; construcción OTLP; auxiliares facturados) | `ejecuciones.tsv` | `sum(creditos) / (sum(elapsed_s)/3600)` con `estado_creditos == "registrado"` | `275,72` frente a `115,86 cr/h` (`2,38×`); `48,57 cr/h` (`12` turnos OTLP); `231,42 cr/h` (`31` aux.) |
| §4.1.4 / Tabla 4.4 | Peso de subagentes en los 2 episodios principales (`142` ejec.; `136` con reporte) y multiplicador por mediana | `ejecuciones.tsv` | `cohorte in {U1_U2, cambio_OTLP}` y `n_subagentes > 0` frente a `== 0` (`estado_creditos == "registrado"`) | `45 / 142` (`31,7 %`) → `84,7 %` (`4.950,05 / 5.841,50` cr); mediana `46,79` frente a `5,33` cr (`8,8×`; medias `110,00` y `9,80`) |
| Tabla A.5 nota | Tiempo del conductor fuera de ventanas de subagentes (`68` turnos delegados, `0/68` solapamientos) | `ejecuciones.tsv` + `subagentes.tsv` | `1 - sum(ventana_s) / sum(elapsed_s[n_subagentes > 0])` | `10,45 h` sobre `42,90 h` (`24,3 %`; mediana por turno `50,1 %`) |
| §4.1.4 / Tabla 4.5 nota | Ejecuciones donde los revisores fueron los únicos subagentes | `ejecuciones.tsv` + `subagentes.tsv` | Padres con conjunto de roles `== {"reviewer"}` | `31` ejec., `1.652,16` cr (`23,3 %` total) |
| Tabla A.4 nota | Ejecuciones sin partida de crédito y causas en `kiro.log` | `ejecuciones-sin-credito.tsv` | `count()`, `groupby(causa_kiro_log)` | `11` (`7` `ModelThrottleError`, `4` `Abort triggered`) |

## 4. Actividad y trazas de los 117 subagentes (Tabla A.5 y §4.1.1 a §4.1.4)

| Dimensión | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor recalculado |
|---|---|---|---|---:|
| Cobertura de subagentes | 117 subagentes (111 `success`, 6 `error`) | `subagentes.tsv` | `count()`, `groupby(estado)` | `117` (`111` / `6`) |
| Modelos reales ejecutados (total) | 65 Opus 5.5, 29 Haiku 5.5, 23 Sonnet 5.5 | `subagentes.tsv` | `groupby(modelo_real)` | `65` / `29` / `23` |
| Modelos reales por cohorte | U1/U2 (44): 33/8/3; OTLP (48): 12/14/22; Resto (25): 20/1/4 (Opus/Sonnet/Haiku) | `subagentes.tsv` | `groupby(cohorte, modelo_real)` | `44` / `48` / `25` |
| Esfuerzo en episodios focales | U1/U2: 36 `high`, 5 `medium`, 3 `low`; OTLP: 27 `medium`, 20 `high`, 1 `low` | `subagentes.tsv` | `groupby(cohorte, effort_level)` | `36/5/3` y `27/20/1` |
| Desglose por rol (Tabla A.5-B) | `dev` 63, `reviewer` 44, `product` 6, `composer` 3, `architect` 1 | `subagentes.tsv` | `groupby(rol)` (modelos, herramientas, peticiones al modelo, ventanas) | `63 / 44 / 6 / 3 / 1` |
| Ventanas de delegación | Total `32,45 h` (mediana `5,62 min`); U1/U2 `12,15 h` (`6,46 min`), OTLP `18,67 h` (`11,22 min`), Resto `1,63 h` (`3,70 min`) | `subagentes.tsv` | `sum(ventana_s)/3600`, `median(ventana_s)/60` | `32,45 h` / `5,62 min` |
| Herramientas ejecutadas | 7.341 en subagentes (3.857 U1/U2, 2.685 OTLP, 799 resto) + 3.597 conductor = 10.938 (`67,1 %` sub.) | `subagentes.tsv` + `ejecuciones.tsv` | `sum(herramientas_total)` + `sum(n_herramientas_conductor)` | `7.341` + `3.597` = `10.938` |
| Denegaciones en subagentes | 14 totales en `12/117` (`10,3 %`) subagentes únicos: 9 `aidlc engine *` en `9/117` (`7,7 %`) únicos (`7/44` [`15,9 %`] revisores, 1 `composer`, 1 `dev`), 3 advertencia 2.º plano, 2 parseo shell | `subagentes-denegaciones.tsv` | `groupby(categoria_denegacion)`, `nunique(sub_idx)` por categoría y rol | `14` en `12` únicos (`9` [`7`/`1`/`1`] / `3` / `2`) |
| Peticiones al modelo LLM en `kiro.log` | 103/117 subagentes = 4.057 peticiones (2.011 U1/U2 [72,1 %], 1.815 OTLP [71,7 %], 231 resto) | `subagentes.tsv` + `ejecuciones.tsv` | `peticiones_modelo_kiro_log != "na"`, proporción frente a `peticiones_modelo_conductor` | `4.057` (`72,1 %` U1/U2; `71,7 %` OTLP) |
| *Payload* pico por subagente | Mediana 532.603 chars; máximo 2.244.959 chars | `subagentes.tsv` | `median / max(payload_pico_chars)` (`n = 103`) | `532.603` / `2.244.959` |
| Auto-compactación en subagente | 1 evento en subagente desarrollador (ordinal 65, U1/U2) al 80,17 % | `subagentes.tsv` | `autocompactacion == "si"` | `1` (ordinal `65`, `80,17 %`) |

## 5. Contexto y lecturas bajo demanda (M8: §4.1.5, Fig. 4.5 y Tabla A.6)

| Sección / Tabla | Cifra en el informe | Archivo TSV | Filtro / Fórmula | Valor recalculado |
|---|---|---|---|---:|
| §4.1.5 / Tabla A.6-A | Primera lectura en 27 sesiones con registro de contexto (26/27 antes de herramientas) | `contexto-sesiones.tsv` | `primera_lectura_pct != "na"` (`mean`, `min`, `max`) | `7,3 %` (`6,8` a `7,6 %`), `26/27` |
| §4.1.5 / Tabla A.6-A | Última lectura en primeros 5 min (8 sesiones ≥ 20 %: 21,15 a 36,94 %; 10 activas al min 5: mediana 21,39 %, media 23,41 %) | `contexto-sesiones.tsv` | `lectura_5min_pct`, `activa_al_min5 == "si"` | `16,0 %` (`7,3` a `36,9 %`); `8/27`; `21,39 %` / `23,41 %` |
| §4.1.5 / Tabla A.6-A | Última lectura al cierre de sesión | `contexto-sesiones.tsv` | `cierre_pct` (`n = 27`) | `40,7 %` (`7,5` a `79,6 %`) |
| §4.1.5 / Tabla A.6-B | Llamadas de lectura en primeros 5 min (`18` sesiones; `236` pares archivo-sesión + `190` segmentos paginados) y reparto porcentual | `contexto-lecturas-5min.tsv` + `contexto-sesiones.tsv` | `sum(lecturas)`, `pct_bytes` por categoría | `426` llamadas (`55,4 %` protocolos AI-DLC, `22,7 %` *Inception*, `6,8 %` *Construction*, `15,1 %` otros) |
| §4.1.5 / Tabla A.6 nota | Crecimiento de archivos del *Intent* en disco en las 29 sesiones | `contexto-sesiones.tsv` | `min(n_archivos_intent)`, `max(n_archivos_intent)` | `0` a `394` archivos |
