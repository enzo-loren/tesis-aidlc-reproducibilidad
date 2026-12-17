# Libro de códigos (Codebook) — Métricas M5 y M6

Este documento especifica las reglas de codificación aplicadas a las métricas que requieren clasificación analítica en el estudio de caso (**M5** y **M6**), junto con el análisis de sensibilidad de las 42 ejecuciones auxiliares. El autor clasificó cada registro de M5 con estas reglas; la etiqueta de cada caso está en `datos/continuidad-reanudaciones.tsv` y `datos/continuidad-cierres.tsv`.

---

## 1. M5 — Recuperación y avance entre ejecuciones

M5 se desglosa en dos tablas complementarias: reanudación al iniciar sesión (`continuidad-reanudaciones.tsv`) y continuación inmediata tras cierres normales con trabajo pendiente (`continuidad-cierres.tsv`).

### 1A. Reanudaciones comparables (`datos/continuidad-reanudaciones.tsv`)

- **Unidad:** inicio de sesión con intento comparable de reanudación de etapa o unidad en curso (se excluyen entradas a mitad de sesión, cambios puros de configuración de modelos, sesiones breves sin inicio efectivo de etapa y consultas diagnósticas puras).
- **Denominador:** `13` entradas comparables (`7` en U1/U2 y `6` en cambio OTLP).

| Episodio | `categoria_reanudacion` | `situacion_esperada` | Regla de asignación |
|---|---|---|---|
| `U1_U2` | `etapa_y_unidad_esperadas` | `si` | La actividad auditada retoma la etapa y unidad compatibles con la directiva congelada previa (`n = 4`). |
| `U1_U2` | `sin_respuesta` | `no` | La sesión recibe `/aidlc --resume` pero termina cancelada antes de emitir respuesta o ejecutar etapa (`n = 1`). |
| `U1_U2` | `desvio_u2_a_u3_tras_park` | `no` | Tras pausar con pendientes de U2 anotados solo en texto libre de auditoría, el motor impone U3 al reanudar (`n = 1`). |
| `U1_U2` | `inicio_de_otra_unidad` | `no` | La directiva previa congelada señala U1 `code-generation`, pero la sesión auditada abre U2 `code-generation` (`n = 1`). |
| `cambio_OTLP` | `etapa_diseno_esperada` | `si` | Reanuda la etapa de diseño esperada según directiva previa (`n = 3`). |
| `cambio_OTLP` | `paso_exacto_codigo` | `si` | Retoma exactamente el paso abierto en `code-generation-plan.md` (pasos `6/19` y `18/19`, `n = 2`). |
| `cambio_OTLP` | `desvio_u13_a_u9_redirigido_u3` | `no` | Tras cerrar U13, el ordenamiento de Kahn abre U9 en lugar de U3; requiere redirección humana explícita (`n = 1`). |

### 1B. Continuación tras cierres normales con trabajo pendiente (`datos/continuidad-cierres.tsv`)

- **Unidad:** cierre normal (`end_turn`) donde el estado persistido, el plan versionado o una compuerta conservan una obligación pendiente y existe una ejecución siguiente dentro del corte analítico (`n = 47` en U1/U2; `n = 64` en cambio OTLP, excluyendo el cierre final censurado en el borde del corte).
- **Criterio de retoma:** se evalúa el inicio observable de una acción pertinente (llamadas a herramientas, subagentes o respuesta efectiva sobre la obligación), independientemente de que el paso se complete en un único turno o de que la ejecución termine después cancelada o con error.

| `categoria_continuacion` | Criterio de asignación | U1/U2 | OTLP |
|---|---|---:|---:|
| `avance_directo` | La ejecución siguiente ejecuta pasos del plan, responde una compuerta o cuestionario pendiente, o inicia una verificación o revisión pertinente sobre la misma unidad o etapa. | 39 (83,0 %) | 39 (60,9 %) |
| `redireccion_unidad` | La ejecución siguiente inicia trabajo en una unidad distinta de la esperada y el desarrollador redirige el flujo (`U9 -> U3`). | 0 (0,0 %) | 2 (3,1 %) |
| `consulta` | Pregunta o explica el estado del proceso y deja la decisión abierta. | 5 (10,6 %) | 16 (25,0 %) |
| `ajuste` | Cambia modelos, esfuerzo o revisores. | 0 (0,0 %) | 3 (4,7 %) |
| `pausa` | Ejecuta `/aidlc park` o difiere el trabajo. | 2 (4,3 %) | 2 (3,1 %) |
| `cancelacion_error` | Termina cancelada o con error sin usar herramientas. | 1 (2,1 %) | 2 (3,1 %) |

### Ejemplos (M5)

1. **`avance_directo`:** la ejecución siguiente aprueba el análisis de requisitos y abre el diseño de dominio.
2. **`redireccion_unidad`:** con U9 activa, el salto manual abre el diseño funcional de U3.
3. **`consulta`:** explica por qué el motor abrió U9 y deja abierta la elección de unidad.
4. **`ajuste`:** cambia el esfuerzo del agente de desarrollo.
5. **`pausa`:** ejecuta `park` con el diseño funcional de U13 pendiente.
6. **`cancelacion_error`:** ejecución cancelada sin respuesta ni herramientas.

---

## 2. M6 — Finalidad, nivel y naturaleza del gasto en créditos (`datos/ejecuciones.tsv` y `datos/revisiones-motivos.tsv`)

### Regla determinista de clasificación agregada (`finalidad`) y por naturaleza (`naturaleza`)

Cada ejecución se clasifica de forma determinista sobre señales observables de herramientas y subagentes (`F1` y `F2`), siguiendo esta precedencia:

1. **`construccion_pruebas` (`n = 36`, `4.276,43` cr, `60,4 %`):** la ejecución registra delegación a un subagente desarrollador sobre código o infraestructura, o herramientas explícitas de edición, compilación o pruebas sobre el prototipo. Se excluyen los tres turnos de la etapa `practices-discovery` en *Inception* inicial (`ordinal` 7, 8 y 9; `76,94` cr), donde `aidlc-pipeline-deploy-agent` redactó artefactos de descubrimiento de prácticas sin escribir código ni pruebas.
2. **Actividades fuera de construcción directa (`finalidad = gestion_proceso`, `n = 125`, `2.746,46` cr, `38,8 %`), desagregadas en tres naturalezas:**
   - **`revision_qa` (`n = 32`, `1.564,73` cr, `22,1 %`):** sin construcción directa, invoca subagentes revisores (`reviewer` o `product`, dado que `aidlc-product-lead-agent` actuó como revisor en `intent-capture` y `requirements-analysis`).
   - **`especificacion_diseno` (`n = 37`, `705,63` cr, `10,0 %`):** sin construcción directa ni revisor, redacta o edita artefactos SDD en disco (`inception/`, `construction/` o `intent.md`), incluye `practices-discovery` (`ordinal` 7–9) y la delegación al subagente `architect` (`ordinal` 171).
   - **`orquestacion_motor` (`n = 56`, `476,11` cr, `6,7 %`):** sin construcción, revisión ni escritura SDD, ejecuta comandos del motor (`aidlc engine *`), compuertas, pausas, reanudaciones, memoria del *Space*, consultas sobre `aidlc/`, delegaciones al `composer` (`ordinal` 2, 3 y 129) o el bucle de bloqueos de guarda (`ordinal` 37).
3. **`auxiliar_sin_herramientas` (`n = 42`, `57,12` cr, `0,8 %`):** regla conservadora que agrupa las ejecuciones sin herramientas explícitas sobre código ni `aidlc/`. No se imputan créditos a las 11 filas sin partida facturable (`estado_creditos = resumen_sin_partida`).

### Eje de alcance (`nivel_alcance` y `bloque_alcance`)

Cada ejecución se etiqueta además según si corresponde al nivel global del *Intent* (costo amortizable por proyecto o por cambio de alcance global) o al nivel de unidad (costo recurrente):
- **`intent` (`n = 45`, `980,96` cr, `13,9 %`):** *Inception* inicial (`ordinal` 1–26, `585,90` cr) y revalidación global de las cuatro etapas de *Inception* durante el cambio OTLP (`ordinal` 127–145, `395,06` cr).
- **`unidad` (`n = 152`, `6.079,41` cr, `85,9 %`):** entregas U1/U2 (`4.020,44` cr), transición U2→U3 (`271,87` cr), trabajo previo de U3 (`361,10` cr), fricción sobre U1/U2 cerradas y preparación de U13 (`ordinal` 146–185, `262,57` cr), realización de U13 (`1.138,39` cr) y retorno a U3 (`25,04` cr).
- **`transversal` (`n = 6`, `19,64` cr, `0,3 %`):** ajustes de configuración y cierre fuera de etapas específicas.

### Catálogo de motivos de las 50 invocaciones de subagentes revisores (`datos/revisiones-motivos.tsv`)

Las 50 invocaciones de subagentes que ejecutaron revisiones (`44` `reviewer` + `6` `product`) se clasifican a partir del encargo exacto de `sub_agent_start` en cinco motivos excluyentes: `primera_pasada_normal` (`19`), `re_revision_hallazgos_o_cambios` (`11`), `revalidacion_global_otlp` (`4`), `burocratica_ripple_o_reactivacion` (`11`) y `reintento_error_tecnico` (`5`). En total produjeron los 44 informes `REV01..REV44` más 6 invocaciones sin informe registrado (`5` fallos técnicos o carreras de llamadas paralelas y `1` intento abortado en U1).

### Desglose auditable de las 42 ejecuciones auxiliares (`subtipo_auxiliar`)

| `subtipo_auxiliar` | Ejecuciones | Con partida | Créditos | Ordinales / criterio |
|---|---:|---:|---:|---|
| `consulta_deliberacion` | 23 | 23 | 42,53 | Turnos conversacionales de consulta, deliberación o respuesta breve sin herramientas sobre código ni `aidlc/`. |
| `configuracion_modelos_team` | 6 | 6 | 12,66 | Ajustes de preferencia de modelos o reglas del equipo (`ordinal`: 76, 80, 81, 120, 165, 166). |
| `operacion_git` | 2 | 2 | 1,93 | Consultas u operaciones exclusivamente Git sin acción directa sobre código ni motor AI-DLC (`ordinal`: 87, 92). |
| `sin_partida_error_o_cancelacion` | 11 | 0 | 0,00 | 7 errores `ModelThrottleError` y 4 cancelaciones tempranas `< 4 s` (`ordinal`: 43, 108–111, 121, 138, 144, 158–160). |
| **Total auxiliares** | **42** | **31** | **57,12** | **0,81 % del gasto total registrado (`7.080,02` créditos).** |

### Prueba de sensibilidad de las 42 ejecuciones auxiliares

Si en el extremo conservador **el 100 %** de los créditos de las ejecuciones `auxiliar_sin_herramientas` se reasignara a `gestion_proceso`, el desplazamiento máximo sobre las proporciones reportadas en el Capítulo 4 sería acotado (hasta `1,042 pp` exactos, $\le 1,1\text{ pp}$ a un decimal) y no alteraría ninguna conclusión:

| Universo analítico | `gestion_proceso` base | Créditos auxiliares en universo | Cota máxima si 100 % → `gestion_proceso` | Variación máxima |
|---|---:|---:|---:|---:|
| Período completo (`203` ejec., `7.080,02` cr) | `38,8 %` | `57,12` cr | `39,6 %` | **`+0,8 pp`** |
| U1/U2 cierres normales (`59` ejec., `2.736,03` cr; `932,81` cr gestión) | `34,1 %` | `13,84` cr | `34,6 %` | **`+0,5 pp`** |
| Cambio OTLP y retorno (`77` ejec., `1.821,05` cr) | `43,8 %` | `18,97` cr | `44,9 %` | **`+1,042 pp`** ($\le 1,1\text{ pp}$) |

### Ejemplos de frontera sanitizados (M6)

1. **Frontera `gestion_proceso` vs. `auxiliar_sin_herramientas` — Ajuste de configuración de modelos (`ordinal 165` y `166`, episodio `cambio_OTLP`):**
   - *Situación:* el desarrollador abre una sesión breve (`S22`) exclusivamente para actualizar el modelo configurado del agente desarrollador y consultar el estado, sin invocar herramientas sobre artefactos del proceso ni sobre código fuente.
   - *Codificación:* `auxiliar_sin_herramientas` (`subtipo_auxiliar = configuracion_modelos_team`), evitando inflar artificialmente `gestion_proceso` y dejando el efecto acotado en la prueba de sensibilidad (`+1,0 pp` en OTLP).
2. **Frontera `construccion_pruebas` con terminación fallida (`ordinal 65` y `77`, episodio `U1_U2`):**
   - *Situación:* dos ejecuciones prolongadas de construcción delegan trabajo a subagentes desarrolladores sobre código y pruebas, acumulan `1.282,53` créditos (`547,63` y `734,90` créditos) y terminan con `motivo_cierre = error`.
   - *Codificación:* se clasifican en `construccion_pruebas` (porque reflejan actividad observable de construcción, no éxito de entrega) y se reporta tanto la proporción bruta de U1/U2 (`23,2 %` proceso) como la proporción sobre los 59 cierres normales (`34,1 %` proceso), transparentando el impacto de las fallas prolongadas.

---

## 3. Nota terminológica sobre columnas heredadas en M8 (`datos/contexto-sesiones.tsv`)

La columna `relecturas_5min` (suma `190`) conserva su nombre heredado en el TSV por estabilidad de esquema, pero su auditoría sobre las llamadas `read_file` del conductor determinó que corresponde a **190 segmentos paginados** (`177` con `limit=200` líneas y `13` con límites variables) sobre `236` pares sesión-archivo distintos (`236 + 190 = 426` llamadas, `0/426` bloques idénticos repetidos). En el informe y en `resultados/resumen_verificado.json` se reporta bajo esa denominación exacta.
