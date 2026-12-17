# Hoja rápida de adopción de AI-DLC (2 páginas)

**Morris & Opazo · Diciembre de 2026**

Resumen accionable para decidir, configurar y operar AI-DLC v2.11.2 sobre Kiro CLI. Si necesitas definiciones previas, diagramas de flujo, desglose de costos, ejemplos del piloto o plantillas (`team.md`, `Makefile`), consulta la **Guía inicial de adopción completa**.

---

## Página 1 · Decidir y configurar (Dirección y Arquitectura)

### Cuándo usar AI-DLC y cuándo evitarlo

**Conviene usarlo cuando:**

* El proyecto abarca varias sesiones con módulos dependientes y exige cumplir diseño, plan y pruebas.
* Los requisitos son lo bastante estables para amortizar especificar y revisar.
* Cada unidad se puede comprobar con un comando local automatizado (pruebas, *lint*, tipos).
* Un ingeniero conduce cada flujo (*Intent*) de forma independiente.

**Conviene evitarlo cuando:**

* La tarea se resuelve en una o dos sesiones (script, ajuste puntual o prototipo rápido).
* Es exploración abierta con cambios continuos donde reabrir etapas frena el avance.
* Varios ingenieros necesitan trabajar en paralelo sobre el mismo flujo.

### Balance del piloto técnico (AWS · Kiro CLI · Claude 5.5 · 7.080 créditos · 47,1 h)

* **Funcionó:** el archivo de estado en disco permitió retomar sesiones sin compactar el contexto del conductor; los *checkpoints* frenaron 14 cierres con pruebas fallidas; ante un cambio tardío, el motor marcó en cascada los 23 documentos afectados sin perder archivos.
* **Friccionó:** `strict` produjo 29 rechazos seguidos sobre una corrección autorizada en chat; `relaxed` cedió 111 de 113 acciones sobre planes y archivos revisados (manteniendo activos la aprobación inicial del plan, `state-transition` y `reviewer-scope`); 30 de 38 revisiones `READY` conservaron hallazgos `Major` abiertos; el trabajo fuera de construcción directa sumó 38,8 % de los créditos (22,1 % revisión, 10,0 % especificación/diseño, 6,7 % orquestación).

### 5 decisiones antes de iniciar

1. **Alcance (*scope*):** `poc`/`bugfix`/`express` para tareas mínimas; `classic`/`mvp` para módulos con dependencias; `enterprise` (33 etapas, único que parte en `strict`) para módulos críticos.
2. **Política de control:** 10 de los 11 alcances parten en `off`. Fija `strict` al iniciar el piloto para medir bloqueos; si pasas a `relaxed`, la aprobación inicial y los límites de subagentes siguen activos, pero evitar regresiones queda a cargo de las pruebas locales.
3. **Subagentes revisores (`none`, `advisory`, `adversarial`):** rigen para todo el *Intent*. Activarlos a mitad de camino obliga a reevaluar unidades cerradas (en el piloto sumaron 25,7 % del gasto). Decide desde el día 1 y lee siempre el informe completo: el motor no contrasta el veredicto `READY` contra el conteo de hallazgos `Major`.
4. **Comando de verificación:** define y aprueba un comando local (`make verificar`) que ejecute *lint*, tipos y pruebas **sin escribir cachés ni archivos**; el *checkpoint* compara huellas antes y después e invalida el cierre si algún archivo de evidencia cambia.
5. **Modelo del conductor:** usa un modelo con ventana amplia (en el piloto, 8 de 27 sesiones pasaron de 200.000 tokens en los primeros 5 minutos).

### Piloto de equipo (1 o 2 unidades entregables)

| Señal | Alerta | Ajuste |
|---|---|---|
| **Cumplimiento y cierre** | Se relaja sin regresión o un bloqueo se repite entre unidades. | Ajustar alcance/política y reforzar `make verificar`. |
| **Calidad de revisión** | Se aprueba por etiqueta `READY` sin leer el informe. | Pasar reglas binarias a pruebas y exigir lectura completa. |
| **Economía y flujo** | Se supera presupuesto o un subagente compacta su contexto. | Delegar 1 subagente por paso, usar modelo económico en código y acotar revisores. |
| **Fricción** | La fricción pesa más que la trazabilidad obtenida. | Simplificar reglas antes de sumar personas. |

**Regla de salida:** escala con 0 alertas; con alertas, ajusta y prueba 1 unidad más; si persisten 2 o más alertas, rediseña o descarta AI-DLC para ese tipo de proyecto.

---

## Página 2 · Operar en terminal (Desarrollo)

### 6 reglas de uso diario

1. **Preparar y activar controles:** corre `aidlc config`, `aidlc doctor` y `/aidlc --doctor` en `kiro-cli chat`. Verifica `/aidlc --status` y activa `strict` + revisores en un mensaje explícito antes de la primera compuerta.
2. **Especificar y reabrir cambios:** comprueba en disco que cada condición acordada quedó en requisitos o en `team.md` antes de responder `Approve`. Ante un cambio tardío, reabre con `--stage <etapa> --unit <u>` (local) o `--stage <etapa>` (global), elige `Keep`/`Modify`/`Redo` y corre regresión en archivos compartidos.
3. **Pausar y reanudar sesiones:** abre sesión limpia al acercarte al **70 %** de contexto (compacta al 80 %), al cerrar un hito o al cambiar de modelo. Pausa con *"Approve, stop here"* o `/aidlc park`. Tras `/aidlc --resume`, verifica qué unidad propuso el motor (ordena por nivel de dependencia y orden alfabético; `--stage --unit` solo sirve para unidades que ya alcanzaron esa etapa).
4. **Elegir modelo y `--effort`:** las delegaciones concentraron 84,7 % del gasto. Usa alta capacidad (Opus) en requisitos y diseño entre unidades; modelo equilibrado con ventana amplia (Sonnet) para conducir; modelo económico (Haiku o Sonnet) para programar un paso con archivos y pruebas definidos.
5. **Delegar por paso:** antes de aprobar `code-generation-plan.md`, comprueba archivos compartidos y pruebas por paso. En planes de más de 3 pasos poco acoplados, delega **un subagente nuevo por paso** (regla en `team.md`). Si un turno duplica la mediana del piloto (46,79 créditos con delegación) o entra en reintentos, detén la delegación.
6. **Cerrar unidad limpia:** espera a que terminen todos los subagentes, ejecuta `make verificar` sin escrituras en disco y lee los informes completos de los revisores antes de aprobar el cierre.

### Comandos diarios en Kiro CLI

| Momento | Comando | Comprobar |
|---|---|---|
| Instalar y validar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | *Hooks* activos y sin bloqueos. |
| Ver estado | `/aidlc --status` | Política, revisores, etapa y unidad activa. |
| Pausar etapa abierta | `/aidlc park` | Archivos y casillas del plan en disco. |
| Reanudar | `/aidlc --resume` | Unidad y paso asignados por el motor. |
| Reabrir etapa / unidad | `/aidlc --stage <etapa> [--unit <u>]` | ID de `--status` (`--unit` exige que la unidad haya alcanzado esa etapa). |
| Modelo de subagentes | `aidlc config models --show` · `/model set-current-as-default` | Modelo del próximo subagente. |
| Contexto y consumo | `/context show` · `/usage` | Corte cerca del 70 % y créditos totales. |

### 4 bloqueos frecuentes y salida inmediata

| Señal | Causa | Salida |
|---|---|---|
| Bloqueo código 2 antes de programar | Falta aprobar el plan (`PreToolUse`) | Aprueba `code-generation-plan.md` en su compuerta. |
| Edición bloqueada en archivo revisado | `review-freeze` activo | Usa `Request Changes` o pide desbloquear en un nuevo mensaje. |
| Rechazo al aprobar o cambiar controles | Falta turno humano nuevo (`UserPromptSubmit`) | Envía un mensaje nuevo y explícito. |
| Ofrece rehacer etapa sin cambios reales | Editor externo alteró formato y huella SHA-256 | Revisa `git diff`, restaura con `git checkout` y edita dentro del entorno. |

---

*Consulta la **Guía inicial de adopción completa** para vocabulario base, matriz de políticas y revisores, diagramas de ciclo y frontera de control, protocolo de calibración de costos, incidentes del piloto y plantillas listas para copiar (`team.md`, `Makefile`).*
