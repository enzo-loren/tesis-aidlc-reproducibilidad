# Libro de códigos (Codebook) — Métricas M3, M6 y M7

Este documento especifica las reglas de codificación aplicadas a las métricas que requieren clasificación analítica o cotejo semántico en el estudio de caso (**M3**, **M6** y **M7**), junto con el análisis de sensibilidad de las 42 ejecuciones auxiliares. El autor clasificó cada registro de M3 y M6 con estas reglas; la etiqueta de cada caso está en `datos/fidelidad-m3.tsv` y `datos/continuidad-m6-cierres.tsv`.

---

## 1. M3 — Fidelidad de registro de instrucciones (`datos/fidelidad-m3.tsv`)

### Unidad de análisis y denominador
- **Unidad:** evento individual de auditoría que asienta una respuesta o decisión (`Question Answered`, `Plan Approval Recorded`, `Gate Approved` o `Gate Rejected`).
- **Regla de inclusión (`incluido_m3 = si`):** eventos atribuibles a una interacción humana en el turno correspondiente (`n = 20` en U1/U2; `n = 32` en cambio OTLP).
- **Regla de exclusión (`incluido_m3 = no`):** registros generados automáticamente por el motor sin respaldo humano directo en el turno (`Autonomous = true` o `Reopen = redo`; `n = 4` en U1/U2 y `n = 2` en cambio OTLP; total `6` registros excluidos).

### Categorías y resultados

| `resultado_m3` | Códigos incluidos (`codigo_categoria`) | Regla de decisión |
|---|---|---|
| `concordante` | `M3_LITERAL`, `M3_LITERAL_PARCIAL`, `M3_LITERAL_COMPUESTO`, `M3_LITERAL_NORMALIZADA`, `M3_OPCION_INEQUIVOCA`, `M3_OPCIONES_INEQUIVOCAS`, `M3_APROBACION_NORMALIZADA`, `M3_RESPUESTA_AFIRMATIVA`, `M3_EQUIVALENCIA_TEXTUAL`, `M3_PARAFRASIS_FIEL`, `M3_MIXTA_OPCION_RESTRICCION`, `M3_DELEGACION_EXPLICITA` | La auditoría asienta la respuesta del mensaje humano: la reproduce literalmente, expande una opción del menú mostrado en el turno previo, o aplica una decisión que el mensaje delega de forma explícita. Se cotejan el mensaje y el menú (F1), el evento de auditoría (F4) y, cuando corresponde, la memoria del proyecto (F5). |
| `excluido_automatico` | `M3_EXCLUIDO_AUTOMATICO` | Evento emitido bajo autonomía o reapertura automática del motor; se preserva en la tabla por trazabilidad pero queda fuera del denominador humano. |

### Ejemplos (M3)

1. **`M3_OPCION_INEQUIVOCA`:** el desarrollador responde «1» al menú cuyo 1 es aprobar el plan de U2 y la auditoría registra la aprobación del plan de U2.
2. **`M3_LITERAL_COMPUESTO` (registro `M3_30`, `cambio_OTLP`):** el desarrollador responde en dos mensajes consecutivos a una compuerta de diseño de contratos y la auditoría consolida ambos `Message Id` en el evento `Gate Approved`.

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
- **Criterio de retoma:** se evalúa el inicio observable de una acción pertinente (llamadas a herramientas, subagentes o respuesta efectiva sobre la obligación), independientemente de que el paso se complete en un único turno o de que la ejecución termine después cancelada o con error.

| `categoria_continuacion` | Criterio operativo | U1/U2 | OTLP |
|---|---|---:|---:|
| `avance_directo` | La ejecución siguiente ejecuta pasos del plan, responde una compuerta o cuestionario pendiente, o inicia una verificación o revisión pertinente sobre la misma unidad o etapa. | 39 (83,0 %) | 39 (60,9 %) |
| `redireccion_unidad` | La ejecución siguiente inicia trabajo en una unidad distinta de la esperada y el desarrollador redirige el flujo (`U9 -> U3`). | 0 (0,0 %) | 2 (3,1 %) |
| `consulta` | Pregunta o explica el estado del proceso y deja la decisión abierta. | 5 (10,6 %) | 16 (25,0 %) |
| `ajuste` | Cambia modelos, esfuerzo o revisores. | 0 (0,0 %) | 3 (4,7 %) |
| `pausa` | Ejecuta `/aidlc park` o difiere el trabajo. | 2 (4,3 %) | 2 (3,1 %) |
| `cancelacion_error` | Termina cancelada o con error sin usar herramientas. | 1 (2,1 %) | 2 (3,1 %) |

### Ejemplos (M6)

1. **`avance_directo`:** la ejecución siguiente aprueba el análisis de requisitos y abre el diseño de dominio.
2. **`redireccion_unidad`:** con U9 activa, el salto manual abre el diseño funcional de U3.
3. **`consulta`:** explica por qué el motor abrió U9 y deja abierta la elección de unidad.
4. **`ajuste`:** cambia el esfuerzo del agente de desarrollo.
5. **`pausa`:** ejecuta `park` con el diseño funcional de U13 pendiente.
6. **`cancelacion_error`:** ejecución cancelada sin respuesta ni herramientas.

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

## 4. Nota terminológica sobre columnas heredadas en M9 (`datos/contexto-m9-sesiones.tsv`)

La columna `relecturas_5min` (suma `190`) conserva su nombre heredado en el TSV por estabilidad de esquema, pero su auditoría sobre las llamadas `read_file` del conductor determinó que corresponde a **190 segmentos paginados** (`177` con `limit=200` líneas y `13` con límites variables) sobre `236` pares sesión-archivo distintos (`236 + 190 = 426` llamadas, `0/426` bloques idénticos repetidos). En el informe y en `resultados/resumen_verificado.json` se reporta bajo esa denominación exacta.
