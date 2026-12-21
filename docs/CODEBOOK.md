# Libro de códigos: métricas M5, M6 y M8

Reglas de clasificación de M5 y M6, y definición de `relecturas_5min` en M8. El autor clasificó manualmente los registros de M5 (`datos/continuidad-reanudaciones.tsv`) y los motivos de revisión (`datos/revisiones-motivos.tsv`).

## 1. M5: Recuperación al reanudar sesiones (`datos/continuidad-reanudaciones.tsv`)

- Unidad: inicio de sesión que reanuda una etapa o unidad en curso (excluye entradas a mitad de sesión, cambios solo de modelo, sesiones breves sin inicio de etapa y consultas diagnósticas).
- Denominador: `13` reanudaciones (`7` en U1/U2 y `6` en cambio OTLP).

| Episodio | `categoria_reanudacion` | `situacion_esperada` | Regla de asignación |
|---|---|---|---|
| `U1_U2` | `etapa_y_unidad_esperadas` | `si` | La actividad auditada retoma la etapa y unidad compatibles con la directiva congelada previa (`n = 4`). |
| `U1_U2` | `sin_respuesta` | `no` | La sesión recibe `/aidlc --resume` pero termina cancelada antes de emitir respuesta o ejecutar etapa (`n = 1`). |
| `U1_U2` | `desvio_u2_a_u3_tras_park` | `no` | Tras pausar con pendientes de U2 anotados solo en texto libre de auditoría, el motor impone U3 al reanudar (`n = 1`). |
| `U1_U2` | `inicio_de_otra_unidad` | `no` | La directiva previa congelada señala U1 `code-generation`, pero la sesión auditada abre U2 `code-generation` (`n = 1`). |
| `cambio_OTLP` | `etapa_diseno_esperada` | `si` | Reanuda la etapa de diseño esperada según directiva previa (`n = 3`). |
| `cambio_OTLP` | `paso_exacto_codigo` | `si` | Retoma exactamente el paso abierto en `code-generation-plan.md` (pasos `6/19` y `18/19`, `n = 2`). |
| `cambio_OTLP` | `desvio_u13_a_u9_redirigido_u3` | `no` | Tras cerrar U13, el ordenamiento de Kahn abre U9 en lugar de U3; requiere redirección humana explícita (`n = 1`). |

## 2. M6: Finalidad, nivel y naturaleza del gasto en créditos (`datos/ejecuciones.tsv` y `datos/revisiones-motivos.tsv`)

### Clasificación por finalidad y naturaleza

Cada ejecución se clasifica según las herramientas y subagentes registrados en F1 y F2, en este orden de precedencia:

1. `construccion_pruebas` (`n = 36`, `4.276,43` cr, `60,4 %`): delegación a un subagente desarrollador sobre código o infraestructura, o herramientas de edición, compilación o pruebas sobre el prototipo. Excluye los tres turnos de `practices-discovery` en *Inception* inicial (`ordinal` 7, 8 y 9; `76,94` cr), donde `aidlc-pipeline-deploy-agent` redactó artefactos sin escribir código ni pruebas.
2. `gestion_proceso` (`n = 125`, `2.746,46` cr, `38,8 %`), dividida en tres naturalezas:
   - `revision_qa` (`n = 32`, `1.564,73` cr, `22,1 %`): sin construcción directa, invoca subagentes revisores (`reviewer` o `product`, ya que `aidlc-product-lead-agent` actuó como revisor en `intent-capture` y `requirements-analysis`).
   - `especificacion_diseno` (`n = 37`, `705,63` cr, `10,0 %`): sin construcción directa ni revisor, redacta o edita artefactos SDD en disco (`inception/`, `construction/` o `intent.md`); incluye `practices-discovery` (`ordinal` 7 a 9) y la delegación al subagente `architect` (`ordinal` 171).
   - `orquestacion_motor` (`n = 56`, `476,11` cr, `6,7 %`): sin construcción, revisión ni escritura SDD, ejecuta comandos del motor (`aidlc engine *`), compuertas, pausas, reanudaciones, memoria del *Space*, consultas sobre `aidlc/`, delegaciones al `composer` (`ordinal` 2, 3 y 129) o el bucle de bloqueos de guarda (`ordinal` 37).
3. `auxiliar_sin_herramientas` (`n = 42`, `57,12` cr, `0,8 %`): ejecuciones sin herramientas sobre código ni `aidlc/`. Las 11 filas con `estado_creditos = resumen_sin_partida` no tienen partida de crédito.

### Eje de alcance (`nivel_alcance` y `bloque_alcance`)

- `intent` (`n = 45`, `980,96` cr, `13,9 %`): *Inception* inicial (`ordinal` 1 a 26, `585,90` cr) y revalidación global de las cuatro etapas de *Inception* durante el cambio OTLP (`ordinal` 127 a 145, `395,06` cr).
- `unidad` (`n = 152`, `6.079,41` cr, `85,9 %`): entregas U1/U2 (`4.020,44` cr), transición U2 a U3 (`271,87` cr), trabajo previo de U3 (`361,10` cr), fricción sobre U1/U2 cerradas y preparación de U13 (`ordinal` 146 a 185, `262,57` cr), realización de U13 (`1.138,39` cr) y retorno a U3 (`25,04` cr).
- `transversal` (`n = 6`, `19,64` cr, `0,3 %`): ajustes de configuración y cierre fuera de etapas específicas.

### Catálogo de motivos de las 50 invocaciones de subagentes revisores (`datos/revisiones-motivos.tsv`)

Las 50 invocaciones de subagentes revisores (`44` `reviewer` + `6` `product`) se clasifican según el encargo en `sub_agent_start` en cinco motivos excluyentes: `primera_pasada_normal` (`19`), `re_revision_hallazgos_o_cambios` (`11`), `revalidacion_global_otlp` (`4`), `burocratica_ripple_o_reactivacion` (`11`) y `reintento_error_tecnico` (`5`). Produjeron los 44 informes `REV01..REV44` y 6 invocaciones sin informe (`5` fallos técnicos o llamadas paralelas y `1` intento abortado en U1).

### Desglose de las 42 ejecuciones auxiliares (`subtipo_auxiliar`)

| `subtipo_auxiliar` | Ejecuciones | Con partida | Créditos | Ordinales / criterio |
|---|---:|---:|---:|---|
| `consulta_deliberacion` | 23 | 23 | 42,53 | Turnos conversacionales de consulta o respuesta sin herramientas sobre código ni `aidlc/`. |
| `configuracion_modelos_team` | 6 | 6 | 12,66 | Ajustes de preferencia de modelos o reglas del equipo (`ordinal`: 76, 80, 81, 120, 165, 166). |
| `operacion_git` | 2 | 2 | 1,93 | Consultas u operaciones exclusivamente Git (`ordinal`: 87, 92). |
| `sin_partida_error_o_cancelacion` | 11 | 0 | 0,00 | 7 errores `ModelThrottleError` y 4 cancelaciones `< 4 s` (`ordinal`: 43, 108 a 111, 121, 138, 144, 158 a 160). |
| **Total auxiliares** | **42** | **31** | **57,12** | `0,81 %` de `7.080,02` créditos |

### Sensibilidad de las 42 ejecuciones auxiliares

Reasignar el 100 % de los créditos de `auxiliar_sin_herramientas` a `gestion_proceso` desplaza las proporciones en hasta `1,042 pp`:

| Universo analítico | `gestion_proceso` base | Créditos auxiliares | Cota si 100 % pasa a `gestion_proceso` | Variación máxima |
|---|---:|---:|---:|---:|
| Período completo (`203` ejec., `7.080,02` cr) | `38,8 %` | `57,12` cr | `39,6 %` | `+0,8 pp` |
| U1/U2 cierres normales (`59` ejec., `2.736,03` cr; `932,81` cr gestión) | `34,1 %` | `13,84` cr | `34,6 %` | `+0,5 pp` |
| Cambio OTLP y retorno (`77` ejec., `1.821,05` cr) | `43,8 %` | `18,97` cr | `44,9 %` | `+1,042 pp` (`<= 1,1 pp`) |

### Ejemplos de frontera (M6)

1. `gestion_proceso` frente a `auxiliar_sin_herramientas` (`ordinal 165` y `166`, `cambio_OTLP`): en `S22`, el autor ajusta el modelo del subagente desarrollador y consulta el estado sin herramientas sobre código ni artefactos AI-DLC. Se codifica como `auxiliar_sin_herramientas` (`configuracion_modelos_team`).
2. `construccion_pruebas` con cierre en error (`ordinal 65` y `77`, `U1_U2`): dos ejecuciones delegan trabajo a subagentes desarrolladores sobre código y pruebas y terminan con `motivo_cierre = error`. Se codifican en `construccion_pruebas` porque la categoría registra la actividad ejecutada, con independencia de cómo cerró el turno.

## 3. M8: `relecturas_5min` (`datos/contexto-sesiones.tsv`)

La columna `relecturas_5min` (suma `190`) registra los 190 segmentos paginados de llamadas `read_file` del agente conductor en los primeros 5 minutos (`177` con `limit=200` líneas y `13` con límites variables) sobre `236` pares sesión-archivo distintos (`236 + 190 = 426` llamadas; `0/426` bloques idénticos repetidos).
