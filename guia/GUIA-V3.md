# Guía inicial de adopción: procesos con agentes LLM y AI-DLC v2.11.2

Guía práctica en dos niveles para equipos que incorporan agentes de programación dentro de un proceso estructurado. El **Nivel 1** reúne las decisiones de adopción, gobierno y criterios de piloto; el **Nivel 2** las baja a procedimientos diarios en AI-DLC con plantillas listas para copiar, ejemplo paso a paso, hoja rápida y calibración. Referencia oficial: <https://github.com/awslabs/aidlc-workflows/tree/v2.11.2>.

> **Alcance y convenciones:** basado en **AI-DLC v2.11.2** sobre **Kiro CLI 2.35.1** (en adelante, **AI-DLC** y **Kiro**) en un proyecto *greenfield* monousuario (*Initialization*, *Ideation* acotada a `intent-capture`, *Inception* y *Construction*; niveles *spec-first* y *spec-anchored*). Equivalencias de **Claude Code**, **Codex CLI** e **IDE** según documentación oficial (validar con `aidlc doctor`). Fuera de alcance: *Mob Elaboration*, *Operation*, *brownfield*, *spec-as-source*, política `off` y trabajo paralelo multidesarrollador.
>
> **Rutas de lectura:** **Dirección y arquitectura** → portada, **Nivel 1** y **Anexo técnico**. **Desarrollo día a día** → portada, **Nivel 1 (§1.2–§1.3)** y **Nivel 2**.

### Decisión rápida: cuándo adoptar este enfoque y cuándo evitarlo

| Conviene adoptar un entorno estructurado con agentes LLM cuando | Conviene evitarlo o usar un flujo más ligero cuando |
| --- | --- |
| El proyecto tiene varias unidades interdependientes que exigen trazabilidad en disco (requisitos → diseño → código → pruebas). | Se trata de un *script* aislado, una corrección puntual o un prototipo desechable de pocas horas. |
| El proyecto contempla pruebas automatizadas ejecutables desde terminal desde el día 1 (en *greenfield*, definidas al arrancar) y una regresión cuesta más que revisar. | No hay pruebas automatizadas ejecutables desde terminal: sin red técnica determinista, el proceso suma fricción sin respaldo. |
| Los requisitos tienen estabilidad suficiente para amortizar entre 34 % y 46 % del gasto de créditos en coordinación, especificación y revisión. | Los requisitos cambian continuamente durante exploración abierta y el costo de especificar y reabrir etapas no se justifica. |
| Un único desarrollador conduce el incremento completo o un piloto acotado. | Varios desarrolladores deben modificar en paralelo un mismo *Intent* (fuera del alcance de esta edición). |

# Nivel 1. Principios de adopción y gobierno

Este nivel resume qué cambia al gobernar agentes de programación dentro de un entorno de procesos, cinco decisiones independientes de herramienta para extenderlo al equipo y los criterios para evaluar el primer piloto. Cada decisión incluye un recuadro **En AI-DLC** con su aplicación concreta y un enlace al procedimiento del Nivel 2.

## 1.1. Qué cambia al incorporar agentes LLM en un entorno de procesos

Un entorno centrado en procesos ligero combina tres piezas: un **modelo de proceso en disco** (etapas, entradas, salidas y reglas en archivos versionados), un **motor determinista** que lleva el estado del avance, ordena transiciones y bloquea operaciones no autorizadas, y un **espacio de desempeño** donde se editan archivos y se ejecutan comandos.

Al introducir agentes basados en modelos de lenguaje (LLM) dentro de un *harness* (Kiro, Claude Code o Codex CLI) con puntos de intercepción (*hooks*), cambian dos reglas prácticas: el agente interpreta texto de forma probabilística y pierde su memoria conversacional al cerrar cada sesión, mientras el desarrollador conserva acceso directo al repositorio desde editores o terminal fuera de los *hooks*.

Para que las decisiones no se pierdan en el chat, separa desde el inicio tres capas de documentos en disco:

| Capa documental | Vida útil | Contenido | Regla práctica |
| --- | --- | --- | --- |
| **Prompt efímero** | Un turno de chat | Instrucciones conversacionales o aclaraciones puntuales. | Útil para consultas rápidas; se pierde al cambiar de sesión y no reemplaza un requisito aprobado. |
| **Especificación viva (SDD)** | Una iniciativa, funcionalidad o unidad | **Qué:** requisitos, reglas de negocio, casos de fallo y criterios comprobables. **Cómo:** diseño, interfaces y plan de pasos. | Referencia versionada en disco antes de programar; deja rutas de archivo y detalles volátiles fuera de los requisitos. |
| **Contexto transversal** | Todo el repositorio o equipo | Convenciones de arquitectura, pruebas y operación válidas para todas las sesiones. | Sin bloqueo automático detrás, son orientaciones de texto que el modelo puede omitir. |

**Frontera clave:** el motor determinista impone el orden de etapas, registra eventos y bloquea escrituras en herramientas interceptadas; la calidad de requisitos, diseño, código y revisiones depende del modelo y exige revisión humana.

## 1.2. Cinco decisiones de adopción y gobierno (D1 a D5)

### D1. Extender desde el caso base con un piloto de equipo, presupuesto y red de pruebas

El caso de referencia actuó como piloto técnico inicial: probó el enfoque en un incremento *greenfield* individual y fijó una línea base de configuración y costos. El siguiente paso es comprobar que otro desarrollador replica el flujo sobre una funcionalidad acotada antes de escalar.

- **Qué revisar antes de iniciar:** (1) **presupuesto y plazo** para absorber la coordinación (entre un tercio y casi la mitad del gasto de créditos) y la lectura humana de documentos e informes; (2) **pruebas ejecutables desde terminal desde el día 1** (en *greenfield*, definir el comando local al crear el repositorio; en *brownfield*, exigir batería previa en verde) y *commits* pequeños y frecuentes que permitan revertir rápido un cambio fallido; y (3) **qué autoriza el cliente**: si permite agentes de IA sobre su código y sus datos, y con qué herramientas.
- **Cómo acotar el piloto de equipo:** otro desarrollador conduce **una funcionalidad real y acotada** (1 a 2 unidades entregables, como autenticación o una API con persistencia y pruebas) para calibrar el gasto en su entorno y registrar qué reglas estorbaron.

> **En AI-DLC:** el equipo hereda la configuración base y las bandas de costo del caso de referencia (34 %–46 % en coordinación; ver [Anexo técnico](#anexo-técnico-órdenes-de-magnitud-y-calibración)) e inicia el piloto comprobando *hooks*, alcance y un comando local sin mutaciones ([Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles) y [plantillas en §6](#plantillas-mínimas-listas-para-copiar)).

### D2. Elegir el nivel de rigor según el encargo y enfocar la revisión humana

Aplicar el flujo más pesado a cualquier cambio frena el trabajo y empuja atajos. Conviene ajustar la cantidad de etapas al riesgo real del proyecto y concentrar el esfuerzo humano donde el motor determinista no sustituye criterio.

- **Según el encargo:** usa flujos mínimos para pruebas rápidas o correcciones puntuales, flujos intermedios con diseño y construcción para incrementos nuevos con dependencias, y reserva la auditoría completa para módulos críticos o regulados.
- **En requisitos y diseño:** comprueba que toda condición, excepción y acuerdo quedó escrito en el documento en disco (no solo en el chat) y devuelve lo incompleto antes de aprobar.
- **En construcción y cierre:** si el motor ya bloquea escribir código sin plan aprobado, el rigor humano se concentra en **revisar el plan antes de aprobarlo** (pasos breves, archivos compartidos de módulos previos y pruebas explícitas) y **exigir una corrida local determinista limpia** antes de cerrar.

> **En AI-DLC:** existen 11 alcances (*scopes*) predefinidos sobre 33 etapas (`poc` 8/33 sin aprobación de plan, `bugfix` 9/33, `express` 10/33 sin diseño ni revisores, `classic` 18/33 por defecto, `mvp` 23/33 *greenfield* sin operación tardía y `enterprise` 33/33, único que parte con `Guard Policy = strict`). Ver configuración y planes en [Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles) y [§5](#5-aprobar-el-plan-y-construir-por-pasos).

### D3. Gobernar desviaciones controladas y ajustar reglas que friccionan

En proyectos reales aparecen excepciones legítimas: archivos compartidos entre módulos, ajustes de trazabilidad, límites de presupuesto o restricciones del cliente. Cuando un bloqueo no ofrece salida manejable, el desarrollador termina desactivando controles y queda solo frente a regresiones.

- **Ante una excepción justificada:** si relajas un bloqueo del entorno, registra el desvío y aplica de inmediato una comprobación compensatoria explícita (revisión manual de archivos modificados y pruebas de regresión sobre módulos compartidos).
- **Si el desvío se repite:** trátalo como señal de fricción excesiva y ajusta la configuración base del equipo al cierre del piloto o proyecto, en lugar de normalizar excepciones silenciosas.

> **En AI-DLC:** si la guarda `review-freeze` bajo `strict` bloquea reiteradamente ajustes legítimos en archivos compartidos o exige reverificar trabajo ya aprobado, se baja explícitamente a `relaxed` respaldado por regresión local y se ajustan las reglas de `team.md` al cierre; si el costo viene de reevaluaciones globales de revisores, déjalos en `none`, porque `relaxed` no las evita ([Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles) y [§6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

### D4. Usar una puerta determinista local y conservar el modelo mental

Una revisión evaluada por un modelo de lenguaje es probabilística y no tiene referencia interna de corrección: puede aprobar entregas con defectos importantes aún abiertos. Además, aceptar código por etiqueta sin leerlo erosiona la comprensión del equipo sobre el sistema.

- **Puerta determinista:** traslada toda exigencia binaria e innegociable (*lint* sin autoedición, comprobación de tipos y pruebas unitarias y de contrato en CPU) a un comando local reproducible. Ese comando decide si el código pasa; las revisiones por LLM y alertas no bloqueantes son insumo de lectura, nunca sello automático.
- **Conservar el modelo mental:** revisa cada plan antes de programar, lee completos los informes de revisión automática y prueba localmente entregas acotadas para evitar que el código generado se vuelva una caja negra.

> **En AI-DLC:** la puerta determinista es un comando local sin mutaciones como `make verificar` (plantilla en [Nivel 2 §6](#plantillas-mínimas-listas-para-copiar)); los informes `READY` de revisores LLM (que pueden incluir hallazgos `Major` activos) y los sensores informativos exigen lectura íntegra antes de aprobar ([Nivel 2 §6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

\newpage

### D5. Proteger la integridad de los documentos vigilados, acotar sesiones y dimensionar la delegación

Algunos entornos de proceso basados en archivos, como AI-DLC, comprueban la vigencia de los documentos de trabajo mediante huellas criptográficas. Modificar archivos fuera del entorno o superponer escrituras rompe esa correspondencia y provoca reprocesos; a la vez, acumular demasiado contexto o delegar encargos extensos sin división dispara fallos y gasto.

- **Integridad del espacio de trabajo:** evita editar o reformatear documentos vigilados fuera del entorno para no alterar su huella criptográfica ni disparar la reverificación de etapas ya aprobadas, y evita correr comprobaciones de cierre mientras existan agentes escribiendo en paralelo.
- **Sesiones y delegación:** continúa en la misma sesión mientras haya margen de contexto, abre una sesión limpia en hitos o al acercarte al límite preventivo, exige ventana suficiente en el agente principal y divide encargos extensos en pasos breves con modelos económicos en tareas acotadas.

> **En AI-DLC:** las huellas SHA-256 vigilan especificaciones y planes (abrir tablas Markdown en editores externos puede alterar la huella y pedir reverificación) y las escrituras concurrentes de subagentes invalidan el *checkpoint*; usa en el conductor una ventana amplia (el caso usó 1 millón de *tokens* y un tercio de las sesiones superó 200.000 en los primeros cinco minutos) y corta cerca del 70 % ([Nivel 2 §3](#3-cambio-de-sesión-y-reanudación), [§4](#4-modelos-y-esfuerzo-en-subagentes) y [§6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

## 1.3. Tablero mínimo para evaluar el piloto de equipo (criterios de salida)

Al cerrar el piloto de equipo (1 a 2 unidades entregables o dos a cuatro semanas), dirección técnica y desarrollo revisan cuatro señales antes de escalar, ajustar o descartar el enfoque. Decide antes de iniciar qué registros alimentarán cada señal: si se definen al cierre, la evaluación suele quedarse en impresiones del equipo.

| Señal del piloto | Qué revisar en los registros | Criterio de alerta (ajustar antes de escalar) | Acción concreta |
| --- | --- | --- | --- |
| **Cumplimiento y desvíos** | Controles relajados, desvíos repetidos por etapa y cierres fallidos por pruebas o concurrencia. | Relajación habitual sin pruebas de regresión, bloqueos repetidos en la misma etapa o fallos por ediciones concurrentes. | Ajustar el nivel de rigor o la política base del equipo; reforzar la batería local previa al cierre. |
| **Calidad de revisión** | Hallazgos mayores activos dentro de entregas aprobadas por revisores automáticos y defectos hallados solo al leer o probar en local. | Aprobación rutinaria guiada por etiquetas automáticas sin leer hallazgos ni revisar el plan. | Mover reglas binarias al comando determinista local y exigir lectura humana completa de cada informe. |
| **Economía y flujo** | Peso de gestión del proceso frente a construcción, gasto en revisores y costo de ejecuciones fallidas extensas. | Sobrecosto de coordinación que no se amortiza con trazabilidad o recurrencia de encargos monolíticos fallidos. | Acotar encargos por paso, bajar subagentes de código a modelos económicos y restringir revisores a módulos críticos. |
| **Adopción y fricción** | Retroalimentación breve del desarrollador del piloto y liderazgo técnico sobre qué ayudó, qué estorbó y si repetirían el flujo. | Fricción percibida mayor que el beneficio de trazabilidad o rechazo a reutilizar el proceso. | Simplificar las reglas o pasos con más fricción antes de sumar nuevos desarrolladores. |

**Si el piloto aprueba (paso gradual a uso continuo):** extiende el enfoque desarrollador por desarrollador acompañando su primera funcionalidad y compartiendo costos y fricciones reales medidas en el piloto. Publica una política breve que indique qué herramientas de IA se permiten, qué uso se espera y en qué proyectos aplica según lo que autorice cada cliente. Al cierre de cada proyecto, haz una revisión breve de las reglas de equipo, el nivel de rigor por defecto y la política de control para incorporar lo aprendido, manteniendo por ahora módulos independientes por desarrollador.

# Nivel 2. Operación táctica en AI-DLC

## Ciclo en dos escalas, roles y frontera de control

AI-DLC opera en dos escalas sobre una base determinista en disco: fija primero el contrato global del *Intent* (requisitos, dominio y unidades) y luego recorre un bucle por unidad (diseño y plan, construcción y *checkpoint*), permitiendo reabrir etapas ante cambios tardíos.

![Ciclo de trabajo en dos escalas en AI-DLC: contrato global del Intent, bucle por unidad y reapertura controlada ante cambios tardíos.](imagenes/fig-00-ciclo-dos-escalas.pdf){width=6.65in}

**Cuatro roles:**

- **Humano:** fija objetivos, decide en las compuertas (*gates*), revisa documentos y aprueba entregas.
- **Agente conductor (`aidlc`):** consulta al motor determinista, redacta especificaciones y delega tareas.
- **Subagente desarrollador (`aidlc-developer-agent`):** implementa código y pruebas de un encargo acotado.
- **Agente revisor (`advisory`, consultivo, o `adversarial`, crítico):** examina diseño o código, clasifica hallazgos por severidad (*Critical*, *Major* para defectos importantes en requisitos, contratos o pruebas, y menores) y emite un veredicto (`READY` o `NOT-READY`).

**Cinco niveles de trabajo en disco:**

![Jerarquía de los cinco niveles de trabajo en disco, desde las reglas transversales del repositorio hasta cada paso ejecutable.](imagenes/fig-01-niveles-disco.png){width=6.60in}

AI-DLC registra sus ***hooks* deterministas** en el *harness*. En Kiro se activan al iniciar la sesión y en cuatro eventos que intervienen en el flujo:

- **`UserPromptSubmit`:** asigna a cada turno humano un identificador único (`Message Id`) fuera del contexto manipulable por el agente para impedir que reutilice mensajes previos al aprobar compuertas. Puede desactivarse explícitamente en máquina (`AIDLC_SKIP_HUMAN_PRESENCE_GUARD=1` o `aidlc config flags --bypass AIDLC_SKIP_HUMAN_PRESENCE_GUARD`, con aviso visible), comprueba presencia y orden temporal (no autoría) y no detiene *checkpoints* ordinarios si se habilita continuación automática.
- **`PreToolUse`:** intercepta escrituras, comandos y delegaciones antes de ejecutarlos y los bloquea con código de salida `2` si infringen una guarda activa. Protege el estado del motor como control operativo (sin aislamiento a nivel de sistema operativo), exige aprobación inicial del plan en todos los alcances salvo `express` y `poc` (con independencia de `Guard Policy`) y aplica `review-freeze` cuando está activo en `strict`.
- **`PostToolUse` (`write-audit-log`):** registra en la bitácora cada archivo editado mediante herramientas de archivo del agente; no captura archivos modificados por comandos de *shell* ni ediciones directas del humano fuera del *harness*.
- **`Stop` (`aidlc-continue-workflow`):** evalúa directivas pendientes al cierre de cada turno. En ejecución supervisada devuelve el turno al desarrollador sin continuar de forma automática (en modo autónomo sí continúa; en Kiro IDE es solo consultivo y en Kiro CLI con `--no-interactive` tampoco bloquea).

Además, una guarda de transición de estado rechaza los comandos de ciclo de vida del motor que emitan los subagentes, de modo que solo el agente conductor cambia el estado de las etapas. En el caso, Kiro denegó además a los subagentes las invocaciones directas a `aidlc engine`.

![Frontera de control en AI-DLC: los hooks median la ejecución sobre el harness, mientras la edición humana directa y los comandos shell escapan a write-audit-log y el seguimiento SHA-256 cubre especificaciones y planes (no código tras code-generation).](imagenes/fig-02-frontera-control.pdf){width=6.60in}

> **Qué exige siempre revisión humana:** los *hooks* y el motor validan el orden de etapas, registran turnos humanos y comprueban huellas SHA-256 sobre especificaciones y planes (en etapas cerradas solo advierten, y solo bajo `strict`; el código tras `code-generation` no tiene seguimiento pasivo SHA-256), pero no leen por ti. Ante mensajes abiertos, el agente puede asumir decisiones no pedidas; los sensores informativos no detienen el flujo; y un revisor puede devolver `READY` incluso con hallazgos `Major` activos.

## 1. Preparar el proyecto y elegir controles

**Prerrequisito:** instala primero tu *harness* (Kiro, Claude Code o Codex CLI) y el paquete oficial de AI-DLC siguiendo la documentación de `awslabs/aidlc-workflows`. Luego, antes del primer proyecto y tras cada actualización, comprueba la instalación desde la raíz del repositorio:

1. **Comprueba versión e instalación:** ejecuta `aidlc version`. En CLI, revisa cambios previstos con `aidlc config --dry-run`, aplícalos con `aidlc config` y valida con `aidlc doctor`.
2. **Ejecuta el diagnóstico en chat** desde la raíz del proyecto:

| Harness | Diagnóstico inicial | Qué comprobar |
| --- | --- | --- |
| **Kiro CLI** | `kiro-cli chat` → `/aidlc --doctor` | Agente `aidlc` activo, *hooks* del motor y modelo de sesión |
| **Claude Code** | Abrir en el proyecto → `/aidlc --doctor` | Comandos, *hooks* (`UserPromptSubmit`, `PreToolUse`, `PostToolUse` y `Stop`) y permisos |
| **Codex CLI** | `codex` → `$aidlc --doctor` | *Hooks* habilitados y carga de `AGENTS.md` / *skill* |

*(Nota: los hooks fueron probados en Kiro CLI, cuya telemetría solo emite `SESSION_STARTED`. En Claude Code, Codex CLI o IDE verifica que los hooks de AI-DLC figuren activos; en Kiro IDE, `Stop` es consultivo, el rechazo de escritura es parcial y las cesiones en `relaxed` pueden quedar solo en auditoría.)*

3. **Corrige advertencias de *hooks* o permisos antes de partir:** si `--doctor` muestra algún *hook* inactivo, reaplica `aidlc config` hasta pasar limpio; sin `UserPromptSubmit` se rechazan las aprobaciones de compuerta y sin `PreToolUse` desaparecen los bloqueos deterministas.
4. **Comprueba la ventana de contexto del agente conductor:** elige un modelo con ventana amplia en proyectos de varias etapas: el caso usó 1 millón de *tokens* y en un tercio de las sesiones la ocupación superó 200.000 en los primeros cinco minutos (ver §4).
5. **Inicia el *Intent*, elige alcance y fija convenciones:** ejecuta `/aidlc <descripción>` (o `$aidlc <descripción>`), revisa el *scope* propuesto (D2) y copia las reglas base en `team.md` o `project.md` (ver plantillas en §6). Estas reglas Markdown son texto consultivo sin bloqueo automático; una sección `## Guard Policy` con la línea `Mode: strict` en `org.md`, `team.md` o `project.md` impide rebajar la política desde el chat (pero no anula interruptores de máquina como `AIDLC_DISABLE_PLAN_APPROVAL_GUARD=1` o `AIDLC_SKIP_HUMAN_PRESENCE_GUARD=1`). Comprueba siempre `/aidlc --status`, porque 10 de los 11 alcances predefinidos parten con `Guard Policy = off`.

### Política de control y agentes revisores

AI-DLC separa la **política de control** (`strict`, `relaxed` u `off`) del **modo de revisores** (`none`, mostrado como `off` en estado, `advisory` o `adversarial`). Revisa siempre `/aidlc --status` (o `$aidlc --status`) antes de cambiar controles.

![Matriz de combinación entre política de control y modo de agentes revisores, destacando la advertencia de alcance global sobre todo el Intent.](imagenes/fig-03-matriz-politicas.pdf){width=6.65in}

**Diferencia real entre modos:** la aprobación inicial del plan (`plan-approval`) viene activa por defecto en todos los alcances salvo `express` y `poc`, con independencia de `Guard Policy`. En `strict`, el motor bloquea ediciones sobre documentos revisados antes de su compuerta (`review-freeze`) y exige reaprobación si se edita el plan de código. Editar documentos de etapas cerradas emite solo una advertencia no bloqueante, y únicamente bajo `strict`; el código tras `code-generation` no tiene seguimiento pasivo SHA-256. En `relaxed`, las guardas de reaprobación de plan y `review-freeze` ceden casi siempre dejando registro en auditoría (ver Anexo técnico), por lo que debes comprobar manualmente los archivos tocados y correr pruebas de regresión.

**Dos advertencias operativas:**

- **Alcance global de revisores:** activar o reactivar revisores aplica a todo el *Intent* y puede exigir reevaluar unidades ya cerradas incluso en `relaxed`. Lista primero las unidades afectadas y dimensiona el costo (§4); si el impacto es alto, déjalos en `none` y revisa manualmente los cambios críticos.
- **Cómo cambiar controles:** pide el cambio en un nuevo mensaje de chat (`UserPromptSubmit` sella tu autorización) y compruébalo con `/aidlc --status`, salvo que `Mode: strict` esté fijado en la memoria del *Space*.

## 2. Requisitos, diseño y cambios tardíos

Los documentos aprobados en requisitos y diseño son la orden de trabajo para programar y probar. Ábrelos en disco antes de responder en cada compuerta.

1. **Responde sin ambigüedad:** ante respuestas abiertas, el agente puede asumir decisiones no solicitadas o cruzar números de pregunta. Separa opción y condición explícita (ejemplo: *«Opción 2: conservar trazas y reintentar. Condición: mantener la cola de mensajes»*). Las restricciones dichas en chat libre no pasan solas a documentos ni a `team.md`: verifica que quedaron escritas antes de aprobar.
2. **Separa *qué* de *cómo*:** en requisitos pide comportamiento comprobable, reglas de negocio y casos de fallo; deja rutas de archivo, clases y detalles volátiles para diseño y planes.
3. **Devuelve con *Request Changes* ante omisiones:** si falta una regla o hubo mala interpretación, devuelve el documento con la corrección exacta y vuelve a leerlo en disco antes de responder *Approve* (o *Approve, stop here* para pausar).

### Absorber un cambio de requisitos sobre trabajo aprobado

1. Consulta `/aidlc --status` e identifica requisitos afectados, unidades dependientes y archivos compartidos.
2. Pide al agente conductor listar documentos, contratos y pruebas afectados antes de programar.
3. Reabre la etapa con `/aidlc --stage <etapa>` usando el identificador de `/aidlc --status` (global para requisitos de producto; agrega `--unit <unidad>` para acotarlo a una unidad que ya pasó por esa etapa y conserva documentos previos).
4. En cada etapa reabierta, elige *Keep* para lo vigente, *Modify* para ajustes puntuales y *Redo* solo para rediseños profundos.
5. Antes de cerrar el cambio, ejecuta pruebas de regresión sobre toda unidad previa cuyos archivos compartidos hayan cambiado.

## 3. Cambio de sesión y reanudación

Mientras queda trabajo pendiente y la ventana de contexto sigue holgada, conviene continuar en la misma sesión para evitar recargas innecesarias de protocolos. Abre una sesión limpia solo por un motivo operativo concreto: **(a)** cuando el contexto se acerca al ~70 % de la capacidad del modelo, **(b)** al cerrar un hito con el contexto cargado (por ejemplo, al terminar el diseño de una unidad antes de pasar a código), **(c)** al cambiar de modelo o esfuerzo, o **(d)** por fin de jornada o corte por error.

![Cambio controlado de sesión. La sesión nueva recupera estado y especificaciones desde disco sin arrastrar el historial del chat previo.](imagenes/fig-04-cambio-sesion.png){width=6.65in}

1. **Pausa en un punto recuperable:** si la compuerta está lista, responde *Approve, stop here*. Si pausas en una etapa abierta, comprueba en disco archivos y casillas del plan y ejecuta `/aidlc park` (o `$aidlc park`).
2. **Reanuda en una sesión limpia:** abre una sesión nueva en el mismo repositorio, selecciona modelo y esfuerzo y ejecuta `/aidlc --resume` (o `$aidlc --resume`).
3. **Comprueba la unidad propuesta antes de contestar:** el agente conductor obedece al estado guardado en disco por el motor, no a promesas del chat anterior. Vigila dos casos:
   - **Unidad ya cerrada:** las notas libres en chat o `audit.md` tras `park` no frenan el avance al reanudar; el motor abrirá la unidad siguiente. Para corregir pendientes en una unidad cerrada, reábrela con `/aidlc --stage <etapa> --unit <unidad>`.
   - **Orden entre unidades elegibles:** al cerrar una unidad añadida después, el motor puede proponer otra unidad elegible del mismo nivel de dependencia en vez de la esperada. Revisa `/aidlc --status` antes de responder. Si la unidad deseada ya inició etapas previas, reábrela con `/aidlc --stage <etapa> --unit <unidad>`; si aún no inicia, esta versión de AI-DLC no permite reordenar unidades del mismo nivel, por lo que deberás completar la propuesta o pausar el flujo.

**Si la sesión falla o satura el contexto:** no sigas en la misma sesión. Comprueba el repositorio (`git status`) y las casillas del plan, abre una sesión limpia y ejecuta `/aidlc --resume`.

**Margen de contexto al reanudar:** al iniciar una sesión nueva, el agente conductor lee protocolos y documentos bajo demanda y eleva rápido la ocupación de ventana en los primeros minutos; comprueba el porcentaje tras reanudar y respeta la ventana mínima recomendada en §4.

## 4. Modelos y esfuerzo en subagentes

Las ejecuciones que delegan en subagentes desarrolladores y revisores concentran la mayor parte del gasto. Elegir bien su modelo y esfuerzo impacta el presupuesto mucho más que ajustar solo el chat principal.

| Tipo de tarea | Elección recomendada |
| --- | --- |
| Requisitos, contradicciones y diseño entre unidades | Modelo de alta capacidad y esfuerzo suficiente para evaluar dependencias. |
| Conducir una unidad con diseño claro (**agente conductor**) | Modelo equilibrado con **ventana amplia** (el caso usó 1 millón de *tokens*) para absorber protocolos y documentos al reanudar sin compactación temprana. |
| Programar un paso acotado con archivos y pruebas definidos (**subagente desarrollador**) | Modelo económico confiable con herramientas; escala solo tras diagnosticar fallos. |
| Fallos persistentes o revisión de archivos compartidos | Sube capacidad o esfuerzo tras comprobar que especificación y alcance son correctos. |

Comprueba cómo hereda tu *harness* el modelo de los subagentes antes de delegar:

| Harness | Comportamiento de herencia | Acción recomendada |
| --- | --- | --- |
| **Kiro CLI** | `/model` cambia solo el chat visible; subagentes nuevos usan la preferencia guardada. Fijar `--effort` por agente exige indicar también `--model`. | Fija el modelo por defecto con `/model set-current-as-default` o `aidlc config models --session-model <id>`. Para diferenciar por rol usa `aidlc config models --show` y `--help` (siempre `--model` junto con `--effort`), y comprueba con `aidlc doctor`. |
| **Claude Code / Codex CLI** | Conductor y subagentes heredan la sesión salvo excepciones explícitas. | Revisa con `aidlc config models --show` y ajusta por agente solo si necesitas diferenciarlo. |
| **IDE (Kiro IDE, Cursor, Copilot)** | El selector del IDE suele gobernar sesión y subagentes con reglas propias. | Revisa la configuración del IDE antes de atribuir cambios de modelo a AI-DLC. |

**Regla sugerida para `team.md`:** inicia cada paso acotado con un modelo económico y escala a uno de mayor capacidad solo después de diagnosticar la causa de dos fallos consecutivos (ver plantilla en §6).

### Cómo dimensionar el costo antes de delegar o activar revisores

Cada *harness* factura distinto; evita extrapolar tarifas fijas y dimensiona en tres pasos:

1. **Calibra con una unidad piloto:** mide el consumo real de cerrar tu primera unidad en tu *harness* y plan antes de proyectar el proyecto completo.
2. **Pondera las palancas principales:** la delegación concentra la mayor parte del presupuesto, la gestión del proceso absorbe aproximadamente entre un tercio y casi la mitad del gasto (incluidos revisores cuando operan) y activar revisores afecta a todo el *Intent* (ver cifras en el Anexo técnico).
3. **Contén el costo donde más pesa:** mueve subagentes de código acotados a modelos económicos tras cerrar diseño y divide planes extensos por paso (§5) para evitar ejecuciones fallidas que pueden costar más que una unidad completa.

## 5. Aprobar el plan y construir por pasos

Antes de aprobar `code-generation-plan.md`, ábrelo junto con `unit-test-instructions.md` y comprueba tres puntos: cada paso lista archivos, requisitos y pruebas automatizadas; todo archivo compartido de unidades previas aparece explícitamente; y ningún paso acumula demasiado trabajo sin pruebas intermedias (ver plantilla en §6). Si falta algo, usa *Request Changes*.

![Delegación nativa del plan completo frente a encargos secuenciales de un subagente nuevo por paso para acotar la ventana de contexto.](imagenes/fig-05-construccion-pasos.png){width=6.65in}

- **Ruta nativa:** el agente conductor entrega el plan completo a un subagente desarrollador con su contrato de pruebas. Úsala en pasos breves o muy acoplados para ahorrar coordinación.
- **Paso acotado:** si los pasos son extensos o quieres revisar avances uno a uno, registra la regla en `team.md` y pide delegar solo el siguiente paso pendiente a un subagente nuevo. Reduce el riesgo de saturar o compactar la ventana de contexto a cambio de recargar especificaciones por paso.
- **Al terminar o interrumpirse:** contrasta las casillas del plan con los archivos reales y `code-summary.md`, y confirma las pruebas exigidas antes del *checkpoint*.

## 6. Bloqueos, revisiones, *checkpoints* y plantillas

Antes de relajar la política de control frente a un bloqueo, identifica su causa:

| Señal observada | Causa probable | Qué hacer |
| --- | --- | --- |
| Escritura o delegación abortada (código **2**) antes de programar | Falta aprobación del plan (`PreToolUse`) | Revisa y aprueba `code-generation-plan.md` en su compuerta. |
| Edición bloqueada sobre un documento ya revisado | Archivo congelado (`review-freeze`) | Usa *Request Changes* en la etapa abierta o pide desbloquear en un nuevo mensaje de chat para registrar tu autorización. |
| Rechazo al aprobar compuerta o cambiar controles | Guarda de presencia humana (`UserPromptSubmit`) | Envía un nuevo mensaje explícito de aprobación o cambio; el motor rechaza reutilizar un turno previo (salvo `--bypass`, que deja aviso visible). |
| El motor ofrece rehacer una etapa tras abrir o guardar un archivo sin cambiar contenido | Reformateo externo alteró la huella SHA-256 (p. ej. tablas Markdown en Obsidian en v2.11.2) | Comprueba el cambio con `git diff`, restaura el formato con `git checkout` o actualiza a una versión con normalización de tablas (PR `#3378`). |
| Comprobación sale con código **0**, pero no queda en `verified=true` | Un archivo cambió durante la ejecución (huella alterada) | Espera a que terminen los subagentes paralelos, evita comandos que reformateen archivos y repite la ejecución limpia. |
| Agente revisor devuelve `READY` con hallazgos `Major` | La rúbrica admite hasta dos `Major` sin bloquear y el motor no valida aritméticamente ese límite | Lee el informe completo y corrige cualquier defecto real en requisitos, contratos o pruebas antes de avanzar. |

### Lista de comprobación de cierre limpio

1. **Prueba en local primero:** fija en `team.md` correr `make verificar` antes de pedir revisión o *checkpoint*.
2. **Usa un comando sin mutaciones:** agrupa *lint* en modo solo lectura, tipos y pruebas deterministas sin autoformateadores ni reportes que escriban archivos dentro de rutas vigiladas durante la corrida.
3. **Cierra el *checkpoint* sin subagentes paralelos:** espera a que terminen todas las delegaciones activas y lee informes de revisores y alertas de sensores antes de aprobar el cierre, aunque el veredicto indique `READY`.

### Plantillas mínimas listas para copiar

**1. Memoria de equipo mínima (`memory/team.md`):**

```markdown
# Reglas del equipo (texto consultivo: comprobar en compuertas)
- Antes de pedir revisión o checkpoint, ejecutar `make verificar` y confirmar salida 0.
- En planes con más de 3 pasos o módulos extensos, delegar un solo paso pendiente por subagente.
- Iniciar pasos acotados con modelo económico; escalar de modelo solo tras diagnosticar 2 fallos seguidos.
- Al tocar archivos compartidos de unidades previas, ejecutar su batería de regresión antes de cerrar.
```

**2. Comando de verificación sin mutaciones (`Makefile`, adaptar al lenguaje del proyecto):**

```makefile
.PHONY: verificar
verificar:
	ruff check src tests            # Lint solo lectura (o: npx eslint src)
	mypy src                        # Tipos sin emitir archivos (o: npx tsc --noEmit)
	pytest -q -o cache_dir=/tmp/pt  # Pruebas sin escribir cachés ni reportes en el repo
```

**3. Paso bien especificado dentro de `code-generation-plan.md`:**

```markdown
- [ ] **Paso 2: Endpoint de creación de solicitudes (REQ-04, REQ-05)**
  - Crear: `src/requests/handler.py`, `tests/requests/test_handler.py`
  - Archivos compartidos (regresión obligatoria): `src/auth/middleware.py` (U1)
  - Verificación: `pytest tests/requests/test_handler.py tests/auth/` + `make verificar`
```

## 7. Ejemplo completo: sistema web de solicitudes

Para ver los seis procedimientos integrados, considera una aplicación web de solicitudes de servicio en cinco unidades: **U1** (Acceso y roles) → **U2** (Solicitudes: formulario, API y datos sobre U1) → **U3** (Asignación y estados sobre U2) → **U4** (Tablero e informes sobre U2 y U3) → **U5** (Integración extremo a extremo y despliegue).

![Recorrido operativo del ejemplo de cinco unidades: preparación, cierre de U1, pausa controlada en U2, cambio tardío y continuación hacia U3–U5.](imagenes/fig-06-ejemplo-recorrido.png){width=6.65in}

1. **Preparación (§1):** ejecutas `aidlc config`, `aidlc doctor`, `/aidlc --doctor` y `/aidlc --status`; eliges una ventana amplia para el conductor, seleccionas el alcance adecuado (p. ej. `classic` o `mvp`), fijas `strict` con revisores en `advisory` para U1 y copias las plantillas de `team.md` y `make verificar`.
2. **Requisitos y diseño (§2):** respondes numerado separando opción y condición (*«Opción 1: solo el coordinador asigna solicitudes; otro rol recibe rechazo registrado»*), compruebas que todo acuerdo quedó escrito en disco sin rutas internas y apruebas los contratos de U1 a U5.
3. **Construcción y cierre de U1 (§4–§6):** revisas el plan (pasos, archivos compartidos y pruebas) y el modelo heredado por el subagente desarrollador, apruebas el plan, lees completo el informe del revisor (corrigiendo hallazgos `Major` reales aunque diga `READY`) y cierras el *checkpoint* con `make verificar` sin subagentes paralelos. *(Si después bajas a `relaxed` en unidades menos críticas, ejecuta pruebas de regresión compensatorias.)*
4. **Cambio de sesión durante U2 (§3):** si el contexto se acerca al 70 % tras terminar los pasos 1 y 2, ejecutas `/aidlc park`, abres una sesión limpia, compruebas el modelo activo y corres `/aidlc --resume`. Verificas que propone U2 paso 3, completas pasos 3 y 4 y cierras U2. *(Si apareciera un defecto tras cerrar U2, la reabrirías con `/aidlc --stage <etapa> --unit u2` usando el identificador de `--status`.)*
5. **Cambio tardío tras cerrar U2 (§1–§3):** el cliente agrega un estado de aprobación con notificación. Revisas `/aidlc --status`, evalúas el impacto sobre U1–U3 y reabres requisitos con `/aidlc --stage <etapa>`, usando *Keep* en lo vigente y *Modify* en lo afectado. Luego corres pruebas de regresión sobre U1 y U2 y compruebas en `/aidlc --status` qué unidad propone continuar el motor antes de seguir con U3–U5.

## 8. Referencia rápida

### Controles deterministas de AI-DLC y revisiones humanas

| Dimensión | Control determinista de AI-DLC | Revisión humana y práctica recomendada |
| --- | --- | --- |
| **Aprobaciones y política** | `UserPromptSubmit` exige turno humano y `Message Id` único (salvo `--bypass`; valida presencia y orden, no autoría); `PreToolUse` protege el estado del motor como control operativo; `PostToolUse` (`write-audit-log`) registra herramientas de archivo (omite *shell*). | Lee cada documento antes de aprobar, responde numerado y confirma que las condiciones quedaron escritas en disco. |
| **Ejecución de plan** | Salvo `express`, `poc` o interruptor de máquina (§1), `PreToolUse` bloquea escrituras o delegaciones sin plan aprobado (en `relaxed` cede la reaprobación ante cambios posteriores). | Revisa pasos acotados, archivos compartidos de unidades previas, pruebas y modelo heredado por el subagente. |
| **Cambios y vigencia** | Huellas SHA-256 vigilan especificaciones y planes (en etapas cerradas solo advierten bajo `strict`; el código tras `code-generation` no tiene seguimiento pasivo); en `strict`, `review-freeze` bloquea ediciones tras revisión antes de la compuerta (cede en `relaxed` y `off`). | Evita reformatear documentos fuera de AI-DLC y ejecuta pruebas de regresión cuando operes en `relaxed`. |
| **Calidad y cierre** | El *checkpoint* exige salida **0** y huella sin cambios concurrentes. | Usa `make verificar` como puerta determinista, lee todos los hallazgos `Major` aunque el revisor devuelva `READY` y revisa sensores. |
| **Sesiones y enrutamiento** | El motor guarda el estado en disco y enruta según el grafo de dependencias; `Stop` devuelve el turno en ejecución supervisada. | Sigue en la misma sesión si hay margen; revisa la unidad propuesta tras `--resume`, usa una ventana amplia en el conductor y corta cerca del 70 %. |

### Comandos diarios por *harness*

| Momento del flujo | Kiro CLI / Claude Code | Codex CLI | Condición y comprobación |
| --- | --- | --- | --- |
| Instalar y diagnosticar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | `aidlc config` · `aidlc doctor` · `$aidlc --doctor` | *Hooks* activos y sin bloqueos de permisos |
| Consultar estado y controles | `/aidlc --status` | `$aidlc --status` | Política de control, revisores, etapas y unidad vigente |
| Pausar en compuerta lista | `Approve, stop here` | `Approve, stop here` | Aprobación asentada antes de cerrar sesión |
| Pausar etapa en curso | `/aidlc park` | `$aidlc park` | Solo en etapas abiertas; comprobar archivos y casillas en disco |
| Reanudar trabajo | `/aidlc --resume` | `$aidlc --resume` | Comprobar unidad, paso y orden asignado por el motor |
| Reabrir etapa o unidad | `/aidlc --stage <etapa> [--unit <u>]` | `$aidlc --stage <etapa> [--unit <u>]` | Identificador de `--status`; `--unit` requiere documentos previos |
| Fijar modelo de subagentes | `/model set-current-as-default` o `aidlc config models --session-model <m>` (solo Kiro CLI) · `aidlc config models --show` | `aidlc config models --show` | Comprobar modelo del próximo subagente antes de delegar |

*Referencia oficial de comandos y hooks: <https://github.com/awslabs/aidlc-workflows/tree/v2.11.2>.*

## Anexo técnico: órdenes de magnitud y calibración

> **Alcance de estas cifras:** provienen del caso de referencia individual ejecutado en AI-DLC v2.11.2 sobre Kiro CLI 2.35.1 (29 sesiones activas, 203 ejecuciones principales, 117 subagentes, 47,14 h de máquina y 7.080,02 créditos) en dos episodios: una entrega inicial de un prototipo en AWS y un cambio tardío de requisitos para incorporar telemetría *OpenTelemetry Protocol* (OTLP) sobre módulos ya cerrados. No son tarifas fijas en otros *harnesses*; úsalas como **órdenes de magnitud y proporciones relativas** para calibrar presupuestos.

![Resumen visual de palancas de gasto (A; los dos fallos extensos corresponden a un subagente monolítico de 547,63 créd. y una cadena fallida de 7 subagentes de 734,90 créd.), mezcla de modelos entre entrega inicial y cambio tardío (B) y contexto del conductor en 27 sesiones comparables (C; archivos crecieron 2,6× con 426 lecturas bajo demanda en ≤ 5 min).](imagenes/fig-07-anexo-dashboard.pdf){width=6.60in}

**Controles y cierre en el mismo caso:** las guardas activas en `strict` bloquearon **36/36** disparos (**0,0 %** de cesión) frente a **111/113** cesiones en `relaxed` (**98,2 %**); las cuatro etapas centrales de *Inception* concentraron **8/16** devoluciones humanas (**50,0 %**) frente a **0/4** en `code-generation`; **30/38** informes `READY` (**78,9 %**) mantuvieron hallazgos `Major` activos (4/38 con tres); y **15/23** *checkpoints* (**65,2 %**) fallaron antes de cerrar (14 por pruebas y 1 por escritura concurrente).

### Protocolo breve de calibración en tu equipo

1. **Mide una unidad piloto:** registra el gasto real de cerrar tu primera unidad en tu *harness* y plan, anotando si corrió con revisores activos o en `none`.
2. **Proyecta con bandas relativas:** multiplica el costo de la unidad piloto por las unidades previstas considerando **34 % a 46 %** del total en gestión del proceso (con revisores incluidos cuando operan). Si el piloto corrió en `none` y luego activarás revisores sobre el *Intent*, añade un margen orientativo de **+25 % a +35 %** sobre esa base.
3. **Fija un tope por ejecución:** si un turno duplica la mediana de tu piloto o acumula reintentos sin avanzar, detén la delegación, recorta los pasos en `code-generation-plan.md` (§5) y comprueba en local con `make verificar` (§6).

### Respaldo técnico y referencia oficial

- **Código y documentación de la versión evaluada:** AWS Labs, `awslabs/aidlc-workflows` v2.11.2 (<https://github.com/awslabs/aidlc-workflows/tree/v2.11.2>).
- **Fundamentación bibliográfica, metodología y datos completos:** las citas que respaldan el Nivel 1, las definiciones de métricas y el análisis completo del caso figuran en el informe de tesis (*Aplicación y evaluación de AI-DLC: caso de estudio en la construcción de un prototipo de gobernanza de agentes de IA*, UFRO, 2026) y en el repositorio del estudio (<https://github.com/enzo-loren/tesis-aidlc-reproducibilidad>).
