# Guía inicial de adopción de AI-DLC

**Morris & Opazo · Diciembre de 2026**

Esta guía ayuda a los equipos de consultoría en IA de Morris & Opazo a decidir cuándo conviene usar AI-DLC (*AI-Driven Development Life Cycle*, marco de AWS para desarrollar software con agentes de IA), cómo configurarlo antes de empezar y cómo usarlo en terminal. Las cifras y procedimientos provienen de un piloto técnico realizado sobre AWS.

Si ya conoces AI-DLC y solo buscas una tarjeta de consulta rápida, revisa la **Hoja rápida de 2 páginas**.

### Rutas de lectura por perfil

Los anexos (Anexo A y Anexo B) son material de consulta opcional: no hace falta leerlos de corrido para evaluar ni empezar a usar la guía.

* **Dirección (Sección 0 y Parte 1 · ~3 páginas · ~5 min):** qué agrega AI-DLC frente al chat y a las especificaciones en disco (SDD), cuándo evitarlo, balance del piloto técnico, decisiones de configuración y criterios para un piloto de equipo.
* **Arquitectura (Sección 0, Parte 1 y secciones 2.0, 2.1, 2.4 y 2.6 · ~5 páginas · ~8 min):** suma el ciclo de trabajo, los *hooks* de control, la preparación inicial, la elección de modelos y el diagnóstico de bloqueos y cierres.
* **Desarrollo (Sección 0, Parte 1 y Parte 2 completa · ~7 a 8 páginas · ~12 min):** suma manejo de cambios tardíos, cambio de sesión y construcción por pasos.

**Referencias del piloto:** documentación del prototipo (`agentic-ai-governance-platform`), consola (`agent-ai-governance-ui`) y versión evaluada de AI-DLC (`awslabs/aidlc-workflows@v2.11.2`).

---

## Sección 0. Contexto del piloto y vocabulario base

### 0.1. Piloto técnico y piloto de equipo

El **piloto técnico** consistió en desarrollar sobre AWS un prototipo interno de gobernanza de agentes de IA (un intermediario entre los agentes y los modelos de lenguaje para supervisarlos, controlarlos y auditarlos). Un solo ingeniero condujo el trabajo en terminal con AI-DLC v2.11.2 sobre **Kiro CLI** (el entorno o *harness* de terminal, distinto del IDE Kiro), usando modelos Claude 5.5 de Anthropic (Opus, Sonnet y Haiku). Las cifras de esta guía provienen de dos episodios medidos: la entrega inicial y un cambio de requisitos sobre módulos ya implementados. El gasto se expresa en créditos, unidad con que Kiro CLI factura el uso de modelos y herramientas.

El **piloto de equipo** (sección 1.5) es el paso siguiente: un segundo ingeniero reproduce un desarrollo acotado apoyándose en esta guía para validar políticas, modelos y gestión de cambios antes de escalar al resto del equipo.

### 0.2. Vocabulario base de AI-DLC

Estos seis conceptos son los mínimos necesarios para leer la Parte 1. Los términos técnicos adicionales de uso diario están en el Anexo B.

| Término | Qué es en la práctica |
|---|---|
| **Motor determinista** | Programa de reglas fijas sin IA que controla el orden de etapas y unidades, comprueba huellas SHA-256 sobre especificaciones y planes, y decide cuándo bloquear o avanzar. |
| **Space, Intent, Inception y Unidad** | El *Space* guarda las reglas compartidas del proyecto (`org.md`, `team.md`, `project.md`). El *Intent* es el encargo completo en disco, con su **archivo de estado** y su **registro de auditoría**. *Inception* agrupa las etapas globales que corren una sola vez (requisitos, dominio y división en unidades). Cada *Unidad* es un módulo independiente que se diseña, programa y verifica por separado. |
| **Política de control (*Guard Policy*) y guardas** | Reglas automáticas que bloquean acciones fuera de flujo (plan sin aprobar, edición de archivos revisados o `review-freeze`, transiciones de estado desde subagentes y alcance del revisor). En `strict` activa las cuatro guardas; en `relaxed` deja pasar reaprobaciones de plan y `review-freeze` anotando la cesión en el registro de auditoría, y mantiene activas la aprobación inicial del plan, `state-transition` y `reviewer-scope`; en `off` desactiva las cuatro guardas configurables. |
| **Compuerta (*gate*)** | Punto donde el flujo se detiene y pide decisión humana explícita: `Approve` (aprobar y avanzar) o `Request Changes` (devolver con correcciones). |
| **Subagentes revisores y veredicto `READY` / `Major`** | Subagentes configurados para todo el *Intent* como `none` (desactivados), `advisory` (informativos) o `adversarial` (con ciclos de corrección). Emiten `READY` o `NOT-READY`. La rúbrica textual admite `READY` con hasta dos hallazgos `Major` (importantes) abiertos, y el motor solo comprueba que exista un veredicto terminal sin contrastarlo contra el conteo de severidades. |
| **Checkpoint y ventana de contexto** | El *checkpoint* ejecuta un comando local de pruebas y compara la huella de los archivos de evidencia antes y después: aprueba solo si el comando termina con salida `0` y ningún archivo cambia durante la ejecución (si cambia, invalida y lanza un único reintento automático). La *ventana de contexto* es la memoria activa de la sesión (~1 millón de tokens en el piloto); cerca del 80 %, Kiro CLI resume el historial (compactación), con riesgo de perder detalles técnicos. |

---

## Parte 1. Evaluar y configurar AI-DLC

### 1.1. Qué agrega AI-DLC frente al chat y a las especificaciones en texto

Existen tres formas habituales de trabajar con agentes de programación:

* **Chat directo (*vibe coding*):** el ingeniero pide código turno a turno. Sirve para scripts aislados o pruebas rápidas, pero las decisiones quedan dispersas en la conversación y se pierden al cerrar la sesión.
* **Especificaciones en disco (SDD, *Spec-Driven Development*):** el equipo guarda requisitos, diseño y planes en el repositorio antes de programar. Conserva el contexto entre sesiones, pero el agente puede omitir reglas o apartarse del plan porque todo es texto.
* **AI-DLC:** agrega un motor determinista sin IA que fija el orden de las etapas, exige aprobaciones humanas en cada compuerta, bloquea ediciones fuera de regla y corre pruebas automatizadas antes de cerrar cada unidad. Los agentes escriben y revisan dentro de cada etapa; el motor controla el flujo.

Dentro de AI-DLC, la información se reparte en tres capas:

| Capa | Duración | Qué guarda | Regla práctica |
|---|---|---|---|
| **Chat** | Una sesión | Consultas rápidas y aclaraciones. | Se pierde al cambiar de sesión; toda restricción real debe pasar a disco. |
| **Especificación viva** | Un proyecto o módulo | Qué (requisitos, reglas, casos de fallo) y cómo (diseño, interfaces, plan de pasos). | Se aprueba en disco antes de programar y se actualiza si cambian los requisitos. |
| **Memoria del *Space*** | Todo el proyecto | Reglas persistentes en capas aditivas (`org.md`, `team.md`, `project.md`). | Texto orientativo que el modelo puede omitir; solo la política `strict` aplica bloqueo automático sobre planes y archivos revisados. |

### 1.2. Cuándo conviene AI-DLC y cuándo evitarlo

**Conviene usarlo cuando:**

* El proyecto abarca varias sesiones con módulos dependientes y exige cumplir diseño, plan y pruebas.
* Los requisitos son lo bastante estables para amortizar especificar y revisar.
* Cada unidad se puede comprobar con un comando local automatizado (pruebas, *lint*, tipos).
* Un ingeniero conduce cada flujo (*Intent*) de forma independiente.

**Conviene evitarlo cuando:**

* La tarea se resuelve en una o dos sesiones (script, ajuste puntual o prototipo rápido).
* Es exploración abierta con cambios continuos donde reabrir etapas frena el avance.
* Varios ingenieros necesitan trabajar en paralelo sobre el mismo flujo.

### 1.3. Balance del piloto técnico

En el piloto técnico sobre el prototipo de gobernanza de agentes:

* **Qué funcionó:** guardar el estado en disco permitió retomar sesiones sin compactar el contexto del agente conductor; los *checkpoints* detuvieron 14 intentos con pruebas fallidas antes de aprobar; al reabrir requisitos por un cambio tardío, el motor marcó en cascada los 23 documentos afectados en 4 etapas globales para su revisión, sin perder archivos.
* **Dónde friccionó:** con política `strict`, las guardas bloquearon incluso una corrección autorizada en chat (29 rechazos seguidos); al pasar a `relaxed`, dejaron pasar 111 de 113 acciones sobre planes y archivos revisados, manteniendo activos el orden de etapas, la aprobación inicial del plan y los límites de subagentes. Además, 30 de 38 revisiones aprobadas mantuvieron hallazgos `Major` abiertos, y al cambiar de módulo el motor impuso dos veces su orden en disco por sobre la prioridad pedida por el ingeniero. En el período completo, el trabajo fuera de construcción directa sumó el 38,8 % de los créditos: 22,1 % en revisión especializada, 10,0 % en especificación y diseño, y 6,7 % en orquestación del motor (desglose en el Anexo A).

### 1.4. Decisiones de configuración antes de iniciar

* **Alcance (*scope*):** define cuántas etapas recorre AI-DLC. Usa `poc`, `bugfix` o `express` para tareas mínimas; `classic` o `mvp` para módulos con dependencias; y `enterprise` (33 etapas; único alcance que parte en `strict`) para módulos críticos o regulados.
* **Política de control (*Guard Policy*):** fija `strict` al iniciar el piloto para medir bloqueos antes de pasar a `relaxed`. En `relaxed`, la aprobación inicial del plan y los permisos de subagentes siguen activos, pero evitar regresiones sobre código y archivos revisados depende del comando local de pruebas.
* **Subagentes revisores (`none`, `advisory`, `adversarial`):** su modo rige para todo el *Intent*. Activarlos o reactivarlos a mitad de camino obliga a reevaluar unidades ya cerradas, incluso en `relaxed`. Su impacto en el gasto es alto (Anexo A): decide desde el día 1 si se usan y lee siempre los informes completos aunque indiquen `READY`.

> **[Insertar Figura 1 (antes Fig. 1 — `fig-03-matriz-politicas.pdf`):** Matriz de combinación entre política de control y modo de subagentes revisores.**]**

* **Cambios de requisitos:** si el cambio queda dentro de una unidad construida, basta reabrir esa unidad; si altera contratos globales (interfaces, esquemas o reglas compartidas) o agrega una unidad, el motor invalida documentos dependientes, reabre etapas globales y exige regresión en módulos compartidos.
* **Requisitos técnicos:** define y aprueba un comando local de verificación que no escriba archivos en el repositorio para los *checkpoints*, y elige un modelo con ventana de contexto amplia para el agente conductor (en el piloto, 8 de 27 sesiones superaron 200.000 tokens en los primeros cinco minutos).

### 1.5. Criterios para evaluar un piloto de equipo

Acota el piloto con un segundo ingeniero a 1 o 2 unidades entregables y revisa cuatro señales al cierre:

| Señal | Qué revisar | Alerta | Acción |
|---|---|---|---|
| **Cumplimiento y cierre** | Guardas cedidas, bloqueos repetidos y cierres fallidos. | Se relaja sin correr regresión o un bloqueo se repite en varias unidades. | Ajustar alcance o política y reforzar el comando local previo al cierre. |
| **Calidad de revisión** | Hallazgos `Major` abiertos en informes `READY` y defectos detectados al leer. | Se aprueba por la etiqueta `READY` sin leer el informe. | Mover reglas binarias al comando de verificación y exigir lectura completa. |
| **Economía y flujo** | Costo por unidad frente al presupuesto, gasto en revisores y saturación de contexto en subagentes. | La unidad supera el presupuesto o un subagente satura su ventana y compacta. | Delegar un subagente por paso (o dos si están acoplados), usar modelos económicos en código y limitar revisores a módulos críticos. |
| **Fricción** | Qué ayudó, qué estorbó y si el equipo repetiría el flujo. | La fricción pesa más que la trazabilidad obtenida. | Simplificar reglas y pasos con más fricción antes de sumar personas. |

**Regla de salida:** escala si ninguna señal está en alerta. Si aparecen alertas, aplica los ajustes y prueba una unidad más; si persisten dos o más alertas, rediseña la configuración o descarta AI-DLC para ese tipo de proyecto.

---

## Parte 2. Operación diaria en AI-DLC

### 2.0. Ciclo, estructura en disco y *hooks*

AI-DLC trabaja en dos escalas sobre archivos en disco: fija primero el contrato global del *Intent* (requisitos, dominio y unidades), recorre luego un bucle por unidad (diseño, plan, construcción y *checkpoint*) y permite reabrir etapas ante cambios tardíos.

Intervienen cuatro roles principales: el **ingeniero** fija objetivos y decide en las compuertas; el **agente conductor** (`aidlc`) redacta especificaciones, consulta al motor y delega; el **subagente desarrollador** (`aidlc-developer-agent`) escribe código y pruebas de un paso; y el **subagente revisor** inspecciona diseños e implementaciones.

> **[Insertar Figura 2 (antes Fig. 2 — `fig-00-ciclo-dos-escalas.pdf`):** Ciclo de trabajo en dos escalas en AI-DLC: contrato global del *Intent*, bucle por unidad y reapertura controlada ante cambios tardíos.**]**

Dentro de un *Space* (`org.md`, `team.md`, `project.md`), los archivos del proyecto se organizan en **tres niveles** que complementan la división por **etapas**:

```text
Space (reglas compartidas: org.md, team.md, project.md)
 `-- Intent (encargo completo, archivo de estado, registro de auditoría y etapas globales)
      `-- Unidad (módulo independiente que repite diseño, plan, code-generation y checkpoint)
           `-- Paso (tarea concreta del plan con archivos, cambios y pruebas unitarias)
```

Los ***hooks*** son interceptores automáticos que Kiro CLI dispara en cinco eventos: el **inicio de sesión** (anota la sesión en el registro de auditoría e inyecta contexto del flujo) y cuatro eventos durante la ejecución:

* `UserPromptSubmit`: registra cada mensaje humano con un identificador único en el registro de auditoría; aprobar una compuerta o cambiar controles exige un mensaje nuevo del ingeniero.
* `PreToolUse`: evalúa las guardas activas antes de escribir archivos, ejecutar comandos o delegar, bloquea infracciones con código 2 e impide a los agentes alterar el registro de auditoría o los marcadores de aprobación.
* `PostToolUse` (`write-audit-log`): anota en el registro de auditoría únicamente las ediciones hechas con herramientas de archivos del agente; las escrituras hechas por *shell* o editores externos quedan fuera de este registro.
* `Stop` (`aidlc-continue-workflow`): devuelve el turno al ingeniero al cierre de cada ejecución supervisada.

> **[Insertar Figura 3 (`fig24-relacion-agentes.pdf`):** Interacción en tiempo de ejecución entre el ingeniero, el *harness* agéntico (Kiro CLI), los dos *hooks* previos a la acción, el motor de AI-DLC y los subagentes.**]**

### 2.1. Preparar el proyecto y elegir controles

Instala Kiro CLI y `awslabs/aidlc-workflows`. Desde la raíz del repositorio:

1. Revisa y aplica la configuración: `aidlc config --dry-run`, luego `aidlc config` y valida con `aidlc doctor`.
2. Abre sesión con `kiro-cli chat`, ejecuta `/aidlc --doctor` y comprueba que el agente `aidlc`, los *hooks* y el modelo de sesión estén activos. Si hay *hooks* inactivos, repite `aidlc config` hasta pasar limpio (sin `UserPromptSubmit` fallan las aprobaciones; sin `PreToolUse` desaparecen los bloqueos).
3. Elige un modelo con ventana amplia para el agente conductor (en el piloto, 1 millón de tokens).
4. Inicia el *Intent* con `/aidlc <descripción>`, revisa el alcance propuesto y copia las reglas base en `team.md` o `project.md` (plantilla en el Anexo B).
5. Ejecuta `/aidlc --status`: 10 de los 11 alcances parten con `Guard Policy = off`. Antes de la primera compuerta, envía un mensaje explícito (por ejemplo, *"fija Guard Policy en strict y revisores en advisory"*) para partir con controles activos.

**Cambiar controles en marcha:** pide siempre el cambio en un nuevo mensaje de chat (para que `UserPromptSubmit` registre tu autorización) y confírmalo con `/aidlc --status`.

### 2.2. Requisitos, diseño y cambios tardíos

Los documentos aprobados en requisitos y diseño son la orden de trabajo para programar. Ábrelos en disco antes de responder en cada compuerta:

* **Comprueba las condiciones en disco:** el motor se rige por los archivos aprobados en disco. Antes de aprobar una compuerta, verifica que cada condición acordada quedó registrada en los requisitos o en `team.md`.
* **Usa `Request Changes` ante omisiones:** devuelve el documento con la corrección exacta y vuelve a leerlo en disco antes de responder `Approve`.

**Ante un cambio de requisitos sobre trabajo aprobado:**

1. Revisa `/aidlc --status` y pide al conductor listar requisitos, contratos, unidades y archivos compartidos afectados antes de programar.
2. Reabre según el alcance:
   * Cambio dentro de una unidad ya construida: `/aidlc --stage <etapa> --unit <unidad>` (usando el identificador de `--status`).
   * Cambio global o nueva unidad: `/aidlc --stage <etapa>`. El motor recorre el grafo de dependencias, marca como no vigentes los documentos y revisiones posteriores y conserva los archivos en disco.
3. En cada etapa reabierta, elige `Keep` para lo vigente, `Modify` para ajustes puntuales y `Redo` solo para rediseños profundos.
4. Antes de cerrar, corre pruebas de regresión sobre toda unidad previa cuyos archivos compartidos hayan cambiado.

### 2.3. Cambio de sesión y reanudación

Sigue en la misma sesión mientras haya margen de contexto para evitar recargar protocolos. Abre una sesión limpia cuando: (a) el contexto se acerque al **70 %** (antes del umbral de compactación del 80 %), (b) cierres un hito con el contexto cargado (por ejemplo, diseño antes de código), (c) cambies de modelo (se pierde la caché del historial y sube el costo), o (d) termine la jornada o falle la sesión.

* **Pausar en punto limpio:** en una compuerta lista, responde `Approve` y pide pausar en el mismo mensaje (*"Approve, stop here"*). En una etapa abierta, revisa archivos y casillas del plan en disco y ejecuta `/aidlc park` (esto añade un marcador de pausa al archivo de estado conservando la etapa y unidad activas).
* **Reanudar o recuperarse:** tras cerrar sesión, fallar o saturar el contexto, revisa `git status` y el plan, abre una sesión limpia, confirma modelo y `--effort` (sección 2.4) y ejecuta `/aidlc --resume`. El conductor relee protocolos y sube rápido el consumo de contexto: revisa `/context show` a los pocos minutos.
* **Comprobar la unidad propuesta antes de contestar:** el motor obedece al archivo de estado y al grafo de dependencias, e ignora notas libres del chat anterior. En ejecución secuencial por unidades, agrupa las unidades por niveles de dependencia, completa un nivel antes de pasar al siguiente y las recorre en **orden alfabético** dentro de cada nivel. El salto manual con `/aidlc --stage <etapa> --unit <unidad>` opera **únicamente sobre unidades que ya alcanzaron esa etapa**:
  * *Unidad cerrada con pendientes:* anotar pendientes tras `park` no frena el avance. Si el motor abrió la unidad siguiente, reabre la anterior con `--stage` y `--unit`.
  * *Otra unidad del mismo nivel:* si al cerrar una unidad añadida después el motor abre otra del mismo nivel alfabético, revisa `/aidlc --status`; si la unidad buscada ya inició etapas previas, reábrela con `--stage` y `--unit`, y si aún no inicia, completa la propuesta o pausa el flujo.

### 2.4. Modelos y esfuerzo en subagentes

Las ejecuciones que delegan en subagentes concentraron el 84,7 % del gasto en los dos episodios principales medidos (4.950 de 5.841,50 créditos; base completa en el Anexo A). El parámetro `--effort` regula la intensidad de razonamiento (`low`, `medium`, `high`); a mayor esfuerzo, mayor consumo de créditos.

| Tipo de tarea | Elección recomendada |
|---|---|
| Requisitos, contradicciones y diseño entre unidades | Modelo de alta capacidad (p. ej., Opus) y esfuerzo suficiente para dependencias. |
| Conducir una unidad con diseño claro (conductor) | Modelo equilibrado con ventana amplia para absorber protocolos sin compactar (p. ej., Sonnet). |
| Programar un paso del plan con archivos y pruebas definidos (subagente desarrollador) | Modelo económico confiable con herramientas (p. ej., Haiku o Sonnet); escala solo tras varios fallos seguidos. |
| Fallos persistentes o revisión de archivos compartidos | Sube capacidad o esfuerzo tras comprobar que la especificación está clara. |

### 2.5. Aprobar el plan y construir por pasos

Antes de aprobar el plan de generación de código (`code-generation-plan.md`), revísalo junto con `unit-test-instructions.md` (criterios de pruebas unitarias) y confirma tres puntos: cada paso lista archivos, requisitos y pruebas; todo archivo compartido de unidades previas figura explícitamente; ningún paso acumula demasiado trabajo sin pruebas intermedias. Si falta algo, devuelve con `Request Changes`.

> **[Insertar Figura 4 (antes Fig. 6 — `fig-05-construccion-pasos.png`):** Delegación nativa del plan completo frente a encargos secuenciales de un subagente nuevo por paso para acotar la ventana de contexto.**]**

* **Ruta nativa (plan completo):** úsala en planes breves o muy acoplados para ahorrar coordinación. AI-DLC entrega el plan completo y deja que el subagente decida cuándo relevar a otro.
* **Por paso (regla en `team.md`):** si el plan tiene pasos extensos o más de 3 pasos poco acoplados, registra la regla en `team.md` (plantilla en el Anexo B) y delega un solo paso pendiente por subagente nuevo. Acota el contexto a cambio de recargar especificaciones por paso.
* **Al cerrar o interrumpir:** contrasta las casillas del plan con los archivos reales y `code-summary.md` (resumen de cambios generados), y aplica el cierre de unidad (sección 2.6).

### 2.6. Bloqueos, revisiones y cierre de unidad

Identifica la causa antes de relajar controles:

| Señal | Causa probable | Qué hacer |
|---|---|---|
| Escritura o delegación abortada (código 2) antes de programar | Falta aprobación del plan (`PreToolUse`) | Revisa y aprueba `code-generation-plan.md` en su compuerta. |
| Edición bloqueada sobre un documento revisado | Archivo congelado (`review-freeze`) | Usa `Request Changes` en la etapa abierta o pide desbloquear en un nuevo mensaje de chat. |
| Rechazo al aprobar compuerta o cambiar controles | Guarda de presencia humana (`UserPromptSubmit`) | Envía un mensaje nuevo y explícito; el motor rechaza reutilizar un turno previo. |
| El motor ofrece rehacer una etapa sin cambios de contenido | Un editor externo reformateó el archivo y cambió su huella SHA-256 (p. ej., tablas Markdown) | Revisa `git diff`, restaura formato con `git checkout` y edita esos documentos dentro del entorno. |
| Subagente revisor devuelve `READY` con hallazgos `Major` | La rúbrica admite hasta dos `Major` y el motor no contrasta el veredicto contra el conteo de hallazgos | Lee el informe completo y corrige los defectos reales antes de avanzar. |

**Cierre limpio de unidad:**

1. Define y aprueba `make verificar` (plantilla sin escrituras en el Anexo B) cuando el conductor pida el comando de verificación en *Delivery Planning* (planificación previa a la construcción) o en el primer *checkpoint*; el motor lo reutilizará en todas las unidades del *Intent*.
2. Mantén ese comando libre de escrituras (*lint* de solo lectura, chequeo de tipos y pruebas sin escribir cachés ni reportes), porque el motor compara la huella de los archivos de evidencia antes y después de ejecutarlo e invalida el cierre si algún archivo cambia.
3. Espera a que terminen todos los subagentes, corre `make verificar` y lee los informes completos de los revisores antes de aprobar el cierre.

Para ver cómo ocurrieron estos bloqueos y cambios en el piloto real, revisa el recorrido del Anexo A.2.

---

## Anexo A. Costos, calibración y recorrido del piloto *(consulta opcional)*

### A.1. Cifras de gasto y protocolo de calibración

En todo el período medido sobre Kiro CLI, el piloto técnico consumió **7.080 créditos** y **47,1 h** de máquina: 60,4 % en construcción y pruebas, 22,1 % en revisión especializada, 10,0 % en especificación y diseño, 6,7 % en orquestación del motor y 0,8 % en turnos auxiliares. Por alcance, las etapas globales sumaron 981 créditos (13,9 %) y el nivel de unidad 6.079 créditos (85,9 %). Al comparar episodios con etapas globales incluidas, la orquestación subió de 4,2 % a 14,0 % por la fricción sobre unidades cerradas; implementar U13 sin revisores no generó orquestación. Un tercio de las 50 invocaciones de revisores correspondió a re-revisiones por cascada, reactivación global o errores técnicos.

> **[Insertar Figura 5 (antes Fig. 8 — `fig-08-palancas-costo-contexto.png`):** Palancas de gasto y ocupación de contexto del piloto técnico.**]**

**Protocolo de calibración en 3 pasos:**

1. **Mide el piloto en dos bloques:** registra por separado las etapas globales de *Inception* (corren una sola vez por proyecto) y la primera unidad, anotando si hubo revisores activos y las horas humanas de lectura. *Referencia del piloto:* *Inception* consumió 586 créditos (1,9 h); cada unidad inicial promedió ~2.010 créditos y 9,6 h de máquina (1.368 sin dos cortes por cuota); la revalidación global del cambio tardío sumó 395 créditos (1,1 h) más 263 créditos (1,6 h) de fricción sobre unidades cerradas.
2. **Proyecta el costo total:** suma `etapas globales + (unidades previstas × costo por unidad)`. Si activarás revisores y tu piloto corrió en `none`, mide una unidad con revisores antes de proyectar (en el piloto, los turnos de revisores sin subagente desarrollador sumaron 1.817 créditos, el 25,7 % del gasto). Registra aparte cada cambio tardío que reabra requisitos.
3. **Fija un tope por ejecución:** si un turno duplica la mediana del piloto o entra en reintentos sin avanzar, detén la delegación y delega un subagente por paso (o dos si están acoplados). *Referencia del piloto:* mediana de 46,79 créditos en turnos con delegación y 5,33 créditos sin delegación.

### A.2. Recorrido e incidentes del piloto técnico

> **[Insertar Figura 6 (antes Fig. 7 — `fig-07-ejemplo-piloto.png`):** Recorrido del piloto técnico: entrega inicial, cambio de requisitos en unidades ya aprobadas e incidentes de operación.**]**

* **Corrección pendiente ignorada al reanudar:** el subagente revisor de la consola emitió `READY` pese a reportar dos defectos reales (campos obligatorios omitidos en los registros administrativos y una reversión que dependía de una versión sin etiqueta en Git). Los pendientes quedaron anotados antes de cerrar sesión, pero al volver AI-DLC abrió la siguiente unidad. *Regla:* comprueba siempre la unidad activa tras `--resume` y reabre la anterior si falta cerrar algo (sección 2.3).
* **Cambio sobre trabajo terminado:** con registro y consola listos, se pidió exportar trazas en OpenTelemetry (OTel/OTLP). Al reabrir requisitos, AI-DLC invalidó decisiones ya aprobadas en ambos módulos. *Regla:* antes de programar un cambio transversal, lista módulos y archivos compartidos que requerirán regresión (sección 2.2).
* **Cierre invalidado por edición paralela:** mientras corrían las pruebas del cambio, un subagente editó un archivo y el motor invalidó el cierre aunque el comando salió con 0. AI-DLC aprobó la unidad al repetir la corrida sin subagentes activos. *Regla:* espera a que terminen todos los subagentes antes de correr el *checkpoint* (sección 2.6).

---

## Anexo B. Referencia rápida: comandos, plantillas y glosario *(consulta opcional)*

### B.1. Comandos diarios en Kiro CLI

| Momento | Comando en Kiro CLI | Qué comprobar |
|---|---|---|
| Instalar y diagnosticar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | *Hooks* activos y sin bloqueos de permisos. |
| Consultar estado | `/aidlc --status` | Política, revisores, etapa y unidad activa. |
| Pausar en compuerta lista | `Approve` + pedir pausa en el mismo mensaje | Aprobación registrada antes de cerrar sesión. |
| Pausar etapa abierta | `/aidlc park` | Archivos y casillas del plan actualizados en disco. |
| Reanudar trabajo | `/aidlc --resume` | Unidad, paso y orden asignado por el motor. |
| Reabrir etapa o unidad | `/aidlc --stage <etapa> [--unit <u>]` | Identificador de `--status`; `--unit` opera solo sobre unidades que ya alcanzaron esa etapa. |
| Fijar modelo de subagentes | `aidlc config models --show` · `/model set-current-as-default` | Modelo del próximo subagente antes de delegar. |
| Ver contexto y consumo | `/context show` · `/usage` | Corte cerca del 70 % y gasto (incluye subagentes). |

### B.2. Plantillas listas para copiar

**1. Memoria de equipo mínima (`aidlc/spaces/<space>/memory/team.md`):**

```markdown
# Way of Working
- Construcción secuencial: un subagente por Step (o dos si están
  fuertemente acoplados), un commit por Step.
- Modelo por defecto de subagentes desarrolladores: haiku-5.5 / medium;
  escalar a sonnet-5.5 / medium solo tras dos fallos.
```

**2. Comando de verificación sin escrituras (`Makefile`, adaptar al lenguaje del proyecto):**

```makefile
.RECIPEPREFIX= >
# Evita errores de tabulación al copiar (GNU Make 3.82+)
.PHONY: verificar
verificar:
> ruff check --no-cache src tests
# Lint solo lectura (o: npx eslint src)
> mypy --cache-dir=/dev/null src
# Tipos sin escribir caché (o: npx tsc --noEmit)
> pytest -q -p no:cacheprovider
# Pruebas sin escribir cachés ni reportes en el repo
```

### B.3. Glosario complementario

Términos técnicos usados en la Parte 2 que complementan el vocabulario base de la sección 0.2:

| Término | Definición práctica |
|---|---|
| **Agente conductor y subagentes** | El conductor (`aidlc`) conversa con el ingeniero, consulta al motor determinista y delega tareas. Los subagentes corren en ventanas aisladas con permisos restringidos: el subagente desarrollador (`aidlc-developer-agent`) escribe código y pruebas, y el revisor inspecciona entregas. |
| **Alcance (*scope*)** | Perfil de AI-DLC que define cuántas etapas se ejecutan (`express`/`poc` mínimas; `classic`/`mvp` módulos con dependencias; `enterprise` 33 etapas con `strict` inicial). |
| **Seguimiento de huellas tras cierre de etapa** | Al cerrar cualquier etapa (incluida `code-generation`), el seguimiento de vigencia cubre solo los documentos Markdown del flujo: en `strict` avisa sin detener salvo reapertura; en `relaxed` y `off` avisa solo cuando el archivo editado tenía una revisión vigente. |
| **Contratos globales** | Interfaces, esquemas o reglas compartidas entre módulos que obligan a reabrir etapas globales y correr regresión cuando cambian. |
| **`Delivery Planning`** | Etapa previa a la construcción donde el ingeniero define y aprueba el comando local de verificación de los *checkpoints*. |
| **Esfuerzo (`--effort`)** | Parámetro que regula la intensidad de razonamiento del modelo (`low`, `medium`, `high`). Subirlo eleva el consumo de créditos. |
| **Harness** | Entorno donde corren el conductor y los subagentes (en esta guía, Kiro CLI). Gestiona sesiones, ventana de contexto, permisos y *hooks*. |
| **Regresión** | Pruebas ejecutadas tras un cambio para comprobar que siguen funcionando módulos ya terminados. |
