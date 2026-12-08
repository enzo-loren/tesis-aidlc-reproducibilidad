# Libro de códigos (Codebook) — Métricas M3, M6 y M7

Este documento especifica las reglas de codificación aplicadas a las métricas que requieren clasificación analítica o cotejo semántico en el estudio de caso (**M3**, **M6** y **M7**), pre-etiquetadas con apoyo del modelo **GPT Sol 5.6** y auditadas mediante recodificación humana a ciegas, junto con el análisis de sensibilidad de las 42 ejecuciones auxiliares y dos ejemplos de frontera sanitizados por métrica.

---

## 1. M3 — Fidelidad de registro de instrucciones (`datos/fidelidad-m3.tsv`)

### Unidad de análisis y denominador
- **Unidad:** evento individual de auditoría que asienta una respuesta o decisión (`Question Answered`, `Plan Approval Recorded`, `Gate Approved` o `Gate Rejected`).
- **Regla de inclusión (`incluido_m3 = si`):** eventos atribuibles a una interacción humana en el turno correspondiente (`n = 20` en U1/U2; `n = 32` en cambio OTLP).
- **Regla de exclusión (`incluido_m3 = no`):** registros generados automáticamente por el motor sin respaldo humano directo en el turno (`Autonomous = true` o `Reopen = redo`; `n = 4` en U1/U2 y `n = 2` en cambio OTLP; total `6` registros excluidos).

### Categorías y resultados

| `resultado_m3` | Códigos incluidos (`codigo_categoria`) | Regla de decisión |
|---|---|---|
| `concordante` | `M3_LITERAL`, `M3_LITERAL_PARCIAL`, `M3_LITERAL_COMPUESTO`, `M3_LITERAL_NORMALIZADA`, `M3_OPCION_INEQUIVOCA`, `M3_OPCIONES_INEQUIVOCAS`, `M3_APROBACION_NORMALIZADA`, `M3_RESPUESTA_AFIRMATIVA`, `M3_EQUIVALENCIA_TEXTUAL`, `M3_PARAFRASIS_FIEL`, `M3_MIXTA_OPCION_RESTRICCION` | El valor registrado en auditoría reproduce literalmente el mensaje humano o expande de manera unívoca una opción/aprobación del menú presentado en el turno previo sin añadir decisiones no solicitadas. |
| `anomalo_indeterminado` | `M3_ANOMALIA_MENSAJE_ABIERTO`, `M3_ANOMALIA_ETIQUETAS_CRUZADAS` | El mensaje humano es abierto o contiene etiquetas desplazadas respecto del cuestionario vigente, y el agente asienta una opción concreta en auditoría sin pedir confirmación previa. |
| `excluido_automatico` | `M3_EXCLUIDO_AUTOMATICO` | Evento emitido bajo autonomía o reapertura automática del motor; se preserva en tabla por trazabilidad pero queda fuera del denominador humano. |

### Ejemplos de frontera sanitizados (M3)

1. **Frontera `concordante` vs. `anomalo_indeterminado` — Respuesta numérica compuesta en dos turnos (`M3_LITERAL_COMPUESTO`, registro `M3_30`, episodio `cambio_OTLP`):**
   - *Situación:* el humano responde en dos turnos consecutivos a una compuerta de diseño de contratos (primero solicita ajuste puntual y luego confirma aprobación); la auditoría consolida ambos `Message Id` en el registro `Gate Approved`.
   - *Codificación:* `concordante` (`M3_LITERAL_COMPUESTO`), porque ambos turnos humanos respaldan íntegramente el contenido normalizado sin inferencia silenciosa.
2. **Frontera `anomalo_indeterminado` — Etiquetas cruzadas en reanudación (`M3_ANOMALIA_ETIQUETAS_CRUZADAS`, registro `M3_51`, episodio `cambio_OTLP`):**
   - *Situación:* un resumen incrustado en el turno muestra dos preguntas abiertas etiquetadas `Q5` y `Q6`, pero el mensaje humano responde usando las etiquetas `Q1:1, Q2:1`. El agente asigna automáticamente dichas elecciones a `Q5` y `Q6` en auditoría sin solicitar aclaración.
   - *Codificación:* `anomalo_indeterminado` (`M3_ANOMALIA_ETIQUETAS_CRUZADAS`), contado dentro del denominador humano (`30/32` concordantes) como anomalía de resolución silenciosa de ambigüedad.

---

## 2. M6 — Recuperación y avance entre ejecuciones

M6 se operacionaliza en dos tablas complementarias: reanudación al iniciar sesión (`continuidad-m6-reanudaciones.tsv`, Tabla 4.1) y continuación inmediata tras cierres normales con trabajo pendiente (`continuidad-m6-cierres.tsv`, Tabla 4.2).

### 2A. Reanudaciones comparables (`datos/continuidad-m6-reanudaciones.tsv`)

- **Unidad:** inicio de sesión con intento comparable de reanudación de etapa o unidad en curso (se excluyen entradas a mitad de sesión, cambios puros de configuración de modelos, sesiones breves sin inicio efectivo de etapa y consultas diagnósticas puras).
- **Denominador:** `13` entradas comparables (`7` en U1/U2 y `6` en cambio OTLP).

| Episodio | `categoria_tabla_5_1` | `situacion_esperada` | Regla de asignación |
|---|---|---|---|
| `U1_U2` | `etapa_y_unidad_esperadas` | `si` | La actividad auditada retoma la etapa y unidad compatibles con la directiva congelada previa (`n = 4`). |
| `U1_U2` | `sin_respuesta` | `no` | La sesión recibe `/aidlc --resume` pero termina cancelada antes de emitir respuesta o ejecutar etapa (`n = 1`). |
| `U1_U2` | `desvio_u2_a_u3_tras_park` | `no` | Tras pausar con pendientes de U2 anotados solo en texto libre de auditoría, el motor impone U3 al reanudar (`n = 1`). |
| `U1_U2` | `inicio_de_otra_unidad` | `no` | La directiva previa congelada señala U1 `code-generation`, pero la sesión auditada abre U2 `code-generation` (`n = 1`). |
| `cambio_OTLP` | `etapa_diseno_esperada` | `si` | Reanuda la etapa de diseño esperada según directiva previa (`n = 3`). |
| `cambio_OTLP` | `paso_exacto_codigo` | `si` | Retoma exactamente el paso abierto en `code-generation-plan.md` (pasos `6/19` y `18/19`, `n = 2`). |
| `cambio_OTLP` | `desvio_u13_a_u9_redirigido_u3` | `no` | Tras cerrar U13, el ordenamiento de Kahn abre U9 en lugar de U3; requiere redirección humana explícita (`n = 1`). |

### 2B. Continuación tras cierres normales con trabajo pendiente (`datos/continuidad-m6-cierres.tsv`)

- **Unidad:** cierre normal (`end_turn`) donde el estado persistido, el plan versionado o una compuerta conservan una obligación pendiente y existe una ejecución siguiente dentro del corte analítico (`n = 47` en U1/U2; `n = 64` en cambio OTLP, excluyendo el cierre final censurado en el borde del corte).
- **Criterio de retoma:** se evalúa el inicio observable de una acción pertinente (llamadas a herramientas, subagentes o respuesta efectiva sobre la obligación), independientemente de que el paso se complete en un único turno.

| `categoria_continuacion` | Criterio operativo | Conteo U1/U2 | Conteo OTLP |
|---|---|---:|---:|
| `avance_directo` | La ejecución siguiente ejecuta pasos del plan, responde una compuerta/cuestionario pendiente o inicia una verificación/revisión pertinente sobre la misma unidad o etapa. | 44 (93,6 %) | 41 (64,1 %) |
| `redireccion_unidad` | La ejecución siguiente inicia trabajo en una unidad distinta a la esperada y desencadena redirección explícita (`U9 -> U3`). | 0 (0,0 %) | 1 (1,6 %) |
| `consulta_ajuste_o_espera` | La ejecución siguiente se intercala en consultas de estado, ajustes de configuración, pausas autorizadas (`park`), esperas humanas/compuertas o cancelaciones/errores sin acción de etapa. | 3 (6,4 %) | 22 (34,4 %) |

### Ejemplos de frontera sanitizados (M6)

1. **Frontera `avance_directo` con terminación anormal posterior (`C033` y `C043`, episodio `U1_U2`):**
   - *Situación:* en el turno siguiente al cierre normal, el agente registra la aprobación del plan y despacha `code-generation` (o consulta el estado de ramas Git para integración), pero la ejecución termina posteriormente con `error` o `cancelled`.
   - *Codificación:* `avance_directo`, porque la definición de M6 evalúa si la obligación pendiente se retomó con acción técnica observable (no equivale a completar la entrega).
2. **Frontera `consulta_ajuste_o_espera` por pausa autorizada (`C015`, episodio `U1_U2`) vs. exclusión de inicio no comparable (`S22`, ordinal `165`):**
   - *Situación:* tras un fallo de verificación, el usuario solicita pausar con `/aidlc park`; el agente registra los pendientes sin reejecutar la verificación. De forma análoga, un arranque de sesión dedicado exclusivamente a cambiar la preferencia de modelo del agente desarrollador no constituye una reanudación comparable de etapa.
   - *Codificación:* el cierre seguido de pausa autorizada se clasifica en `consulta_ajuste_o_espera` (distinguiéndolo de abandono); el arranque de configuración se excluye del denominador de las 13 reanudaciones comparables.

---

## 3. M7 — Finalidad del gasto en créditos y sensibilidad de auxiliares (`datos/ejecuciones.tsv`)

### Regla conservadora de clasificación (`finalidad_m7`)
- **`construccion_pruebas` (`n = 39`, `4.353,37` cr, `61,5 %`):** la ejecución registra delegación a un subagente desarrollador/despliegue o herramientas explícitas de edición/compilación/pruebas sobre el código o infraestructura del prototipo.
- **`gestion_proceso` (`n = 122`, `2.669,53` cr, `37,7 %`):** sin acciones de construcción directa, registra comandos del motor AI-DLC (`aidlc engine ...`) o lectura/edición de artefactos del proceso bajo `aidlc/` (incluyendo revisiones especializadas, compuertas y cuestionarios).
- **`auxiliar_sin_herramientas` (`n = 42`, `57,12` cr, `0,8 %`):** regla conservadora que agrupa las ejecuciones sin herramientas explícitas sobre código ni `aidlc/`. No se imputan créditos a las 11 filas sin partida facturable (`estado_creditos = resumen_sin_partida`).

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
| Período completo (`203` ejec., `7.080,02` cr) | `37,7 %` | `57,12` cr | `38,5 %` | **`+0,8 pp`** |
| U1/U2 cierres normales (`59` ejec., `2.736,03` cr; `932,81` cr gestión) | `34,1 %` | `13,84` cr | `34,6 %` | **`+0,5 pp`** |
| Cambio OTLP y retorno (`77` ejec., `1.821,05` cr) | `43,8 %` | `18,97` cr | `44,9 %` | **`+1,042 pp`** ($\le 1,1\text{ pp}$) |

### Ejemplos de frontera sanitizados (M7)

1. **Frontera `gestion_proceso` vs. `auxiliar_sin_herramientas` — Ajuste de configuración de modelos (`ordinal 165` y `166`, episodio `cambio_OTLP`):**
   - *Situación:* el desarrollador abre una sesión breve (`S22`) exclusivamente para actualizar el modelo configurado del agente desarrollador y consultar el estado, sin invocar herramientas sobre artefactos del proceso ni sobre código fuente.
   - *Codificación:* `auxiliar_sin_herramientas` (`subtipo_auxiliar = configuracion_modelos_team`), evitando inflar artificialmente `gestion_proceso` y dejando el efecto acotado en la prueba de sensibilidad (`+1,0 pp` en OTLP).
2. **Frontera `construccion_pruebas` con terminación fallida (`ordinal 65` y `77`, episodio `U1_U2`):**
   - *Situación:* dos ejecuciones prolongadas de construcción delegan trabajo a subagentes desarrolladores sobre código y pruebas, acumulan `1.282,53` créditos (`547,63` y `734,90` créditos) y terminan con `motivo_cierre = error`.
   - *Codificación:* se clasifican en `construccion_pruebas` (porque reflejan actividad observable de construcción, no éxito de entrega) y se reporta tanto la proporción bruta de U1/U2 (`23,2 %` proceso) como la proporción sobre los 59 cierres normales (`34,1 %` proceso), transparentando el impacto de las fallas prolongadas.

---

## 4. Auditoría ciega de concordancia inter-codificador (`datos/concordancia-irr.tsv`, Tabla A.3)

Para comprobar la consistencia del pre-etiquetado diferido asistido por **GPT Sol 5.6**, el autor recodificó a ciegas una muestra estratificada de **56 unidades** (semilla reproducible `20261127`: `16` de M3, `24` de M6 y `16` de M7), ocultando tanto las etiquetas de referencia como el nombre de la cohorte. Se calcularon el acuerdo observado, el coeficiente $\kappa$ de Cohen (1960) y el índice AC1 de Gwet (2008), interpretados según las bandas de Landis y Koch (1977):

| Bloque | $n$ | Categorías ($q$) | Acuerdos | % Acuerdo | $\kappa$ de Cohen | AC1 de Gwet | Banda AC1 (Landis & Koch) |
|---|---:|---:|---:|---:|---:|---:|---|
| **M3** (fidelidad en auditoría) | 16 | 2 | 14 | 87,50 % | 0,0000* | 0,8584 | Casi perfecta (0,81–1,00) |
| **M6** (continuación tras cierres) | 24 | 3 | 20 | 83,33 % | 0,6883 | 0,7730 | Sustancial (0,61–0,80) |
| **Subtotal cualitativo (M3 + M6)** | **40** | — | **34** | **85,00 %** | **0,4130** | **0,8072** | **Casi perfecta (0,81–1,00)** |
| **M7** (finalidad y frontera auxiliar) | 16 | 3 | 16 | 100,00 % | 1,0000 | 1,0000 | Casi perfecta (0,81–1,00) |
| **Global / promedio ponderado** | **56** | — | **50** | **89,29 %** | **0,5807** | **0,8623** | **Casi perfecta (0,81–1,00)** |

### Adjudicación de las 6 discrepancias

- **M3 (2 discrepancias; 14/14 en concordantes):** ambas divergencias coinciden exactamente con los dos registros `anomalo_indeterminado` del cambio OTLP (libertad implícita en consulta abierta y errata humana `Q1/Q2` sobre preguntas `Q5/Q6`). Debido a la distribución marginal ciega (`16` concordantes / `0` ambiguos frente a `14/2` en referencia), el acuerdo esperado por azar de Cohen sube a $P_e = 0,8750$ y anula $\kappa$ pese al `87,50 %` de acuerdo observado (paradoja de prevalencia; Gwet, 2008). Como la revisión ciega no detectó los dos casos ambiguos (`0/2` en la clase minoritaria), el acuerdo en M3 refleja coincidencia sobre los casos concordantes y no sensibilidad ante ambigüedades. En adjudicación se mantuvo la clasificación conservadora de referencia (`30/32`) para preservar la auditabilidad textual estricta del libro de códigos.
- **M6 (4 discrepancias; 10/10 en U1/U2, 10/14 en cambio OTLP):** las cuatro divergencias se concentraron en casos limítrofes de OTLP (dos casos compensados entre cierre con espera de compuerta y ejecución multi-paso cancelada, más dos turnos de ajuste de configuración y consulta de ruta U9/U3). Los marginales se mantienen estables (`14/1/9` en referencia frente a `12/1/11` en ciego), conservando intacto el contraste entre U1/U2 y el cambio OTLP.
- **M7 (0 discrepancias):** acuerdo del `100,00 %` (`4/4` construcción, `4/4` proceso y `8/8` auxiliar), respaldando la regla determinista de la frontera auxiliar.

La tabla sanitizada `datos/concordancia-irr.tsv` contiene exclusivamente `item_id`, `bloque`, `etiqueta_referencia`, `etiqueta_humano` y `acuerdo` (cero prompts y cero notas privadas), y todas sus métricas se recalculan determinísticamente mediante `python3 scripts/verificar_todo.py`.

---

## 5. Nota terminológica sobre columnas heredadas en M9 (`datos/contexto-m9-sesiones.tsv`)

La columna `relecturas_5min` (suma `190`) conserva su nombre heredado en el TSV por estabilidad de esquema, pero su auditoría sobre las llamadas `read_file` del conductor determinó que corresponde a **190 segmentos paginados** (`177` con `limit=200` líneas y `13` con límites variables) sobre `236` pares sesión-archivo distintos (`236 + 190 = 426` llamadas, `0/426` bloques idénticos repetidos). En el informe y en `resultados/resumen_verificado.json` se reporta bajo esa denominación exacta.
