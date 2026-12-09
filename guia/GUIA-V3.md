# Guía inicial de adopción: procesos con agentes LLM y AI-DLC v2.11.2

Guía práctica en dos niveles para equipos que incorporan agentes de programación dentro de un proceso estructurado. El **Nivel 1** reúne las decisiones de adopción, gobierno y criterios de piloto; el **Nivel 2** las baja a procedimientos diarios en AI-DLC con plantillas, un ejemplo paso a paso, hoja rápida y calibración. Referencia oficial: <https://github.com/awslabs/aidlc-workflows/tree/v2.11.2>.

> **Alcance y convenciones:** basado en **AI-DLC v2.11.2** sobre **Kiro CLI 2.35.1** (en adelante, **AI-DLC** y **Kiro**) en un proyecto nuevo (*greenfield*) de un solo desarrollador, desde la captura de la intención hasta *Inception* y *Construction*, con la especificación escrita antes del código y mantenida al día. Equivalencias de **Claude Code**, **Codex CLI** e **IDE** según documentación oficial (validar con `aidlc doctor`). Fuera de alcance: elaboración grupal de requisitos (*Mob Elaboration*), operación, código existente (*brownfield*), generar código solo desde la especificación, política `off` y trabajo en paralelo de varios desarrolladores.
>
> **Rutas de lectura:** **Dirección** → portada, Nivel 1 y Anexo técnico. **Arquitectura** → portada, Nivel 1, Nivel 2 (§1, §4 y §6) y Anexo técnico. **Desarrollo** → la guía completa.

### Decisión rápida: cuándo adoptar este enfoque y cuándo evitarlo

| Conviene adoptar un entorno estructurado con agentes LLM cuando | Conviene evitarlo o usar un flujo más ligero cuando |
| --- | --- |
| El proyecto tiene varias unidades interdependientes que exigen trazabilidad en disco (requisitos → diseño → código → pruebas). | Se trata de un *script* aislado, una corrección puntual o un prototipo desechable de pocas horas. |
| El proyecto tiene pruebas automatizadas ejecutables desde terminal desde el día 1 y una regresión cuesta más que revisar. | No hay pruebas automatizadas ejecutables desde terminal: sin red técnica determinista, el proceso suma fricción sin respaldo. |
| Los requisitos son lo bastante estables para amortizar la **gestión del proceso**: especificar, coordinar y revisar (en el piloto técnico, del 34 % al 46 % de los créditos). | Los requisitos cambian continuamente durante exploración abierta y el costo de especificar y reabrir etapas no se justifica. |
| Un único desarrollador conduce el incremento completo o un piloto acotado. | |

# Nivel 1. Principios de adopción y gobierno

## 1.1. Qué cambia al incorporar agentes LLM en un entorno de procesos

Un entorno centrado en procesos combina un **modelo de proceso en disco** (etapas, entradas, salidas y reglas en archivos versionados), un **motor determinista** que lleva el estado, ordena las transiciones y bloquea operaciones no autorizadas, y un **espacio de trabajo** donde se editan archivos y se ejecutan comandos. Al poner agentes basados en modelos de lenguaje (LLM) dentro de un *harness* (Kiro, Claude Code o Codex CLI), el agente interpreta el texto de forma probabilística y olvida la conversación al cerrar cada sesión, mientras el desarrollador sigue pudiendo editar el repositorio fuera de los puntos de intercepción (*hooks*).

Para que las decisiones no se pierdan en el chat, separa desde el inicio tres capas de documentos en disco:

| Capa documental | Vida útil | Contenido | Regla práctica |
| --- | --- | --- | --- |
| **Prompt efímero** | Un turno de chat | Instrucciones conversacionales o aclaraciones puntuales. | Útil para consultas rápidas; se pierde al cambiar de sesión y no reemplaza un requisito aprobado. |
| **Especificación viva** | Una iniciativa, funcionalidad o unidad | **Qué:** requisitos, reglas de negocio, casos de fallo y criterios comprobables. **Cómo:** diseño, interfaces y plan de pasos. | Referencia versionada en disco antes de programar; deja rutas de archivo y detalles volátiles fuera de los requisitos. |
| **Contexto transversal** | Todo el repositorio o equipo | Convenciones de arquitectura, pruebas y operación válidas para todas las sesiones. | Texto sin bloqueo automático que el modelo puede omitir (salvo `Mode: strict`, §1). |

**Frontera clave:** el motor impone el orden de etapas, registra eventos y bloquea escrituras interceptadas; la calidad de requisitos, diseño, código y revisiones depende del modelo y exige revisión humana.

## 1.2. Cinco decisiones de adopción y gobierno (D1 a D5)

### D1. Extender desde el piloto técnico con un piloto de equipo, presupuesto y red de pruebas

El piloto técnico ya se hizo: un desarrollador construyó con AI-DLC tres unidades de un prototipo en AWS e incorporó un cambio tardío de requisitos; sus cifras son el punto de partida del [Anexo técnico](#anexo-técnico-órdenes-de-magnitud-y-calibración). El paso siguiente es el piloto de equipo: que otro desarrollador reproduzca el flujo antes de escalar.

- **Qué revisar antes de iniciar:** (1) **presupuesto y plazo** para la gestión del proceso y la lectura humana de documentos e informes; (2) **pruebas ejecutables desde terminal desde el día 1** (define el comando local al crear el repositorio) y *commits* pequeños y frecuentes que permitan revertir rápido un cambio fallido; y (3) **qué autoriza el cliente**: si permite agentes de IA sobre su código y sus datos, y con qué herramientas.
- **Cómo acotar el piloto de equipo:** otro desarrollador conduce por sí solo **una funcionalidad real y acotada** (1 a 2 unidades entregables, como autenticación o una API con persistencia y pruebas), calibra el gasto en su entorno y registra qué reglas estorbaron.
- **Qué gana el equipo:** cierres que no aceptan pruebas en rojo, defectos detectados al leer las revisiones y cambios tardíos con su impacto listado en disco. El piloto de equipo registra los defectos detenidos antes del cierre y el reproceso evitado.

> **En AI-DLC:** el piloto de equipo parte con `strict` y revisores en `advisory` desde el inicio del *Intent*, para medir los controles activos antes de decidir si relajarlos (D3), y con las [plantillas de §6](#plantillas-mínimas-listas-para-copiar) ([Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles)). En el piloto técnico, 15 de 23 verificaciones de cierre fallaron y obligaron a corregir antes de cerrar, y la lectura de los informes de revisión halló 2 defectos reales.

\newpage

### D2. Elegir el nivel de rigor según el encargo y la etapa, y enfocar la revisión humana

Aplicar el flujo más pesado a cualquier cambio frena el trabajo y empuja atajos: ajusta las etapas al riesgo del encargo y concentra el esfuerzo humano donde el motor no sustituye criterio.

- **Según el encargo:** usa flujos mínimos para pruebas rápidas o correcciones puntuales, flujos intermedios con diseño y construcción para incrementos nuevos con dependencias, y reserva la auditoría completa para módulos críticos o regulados.
- **En requisitos y diseño:** comprueba que toda condición, excepción y acuerdo quedó escrito en el documento en disco (no solo en el chat) y devuelve lo incompleto antes de aprobar.
- **En construcción y cierre:** si el motor ya bloquea escribir código sin plan aprobado, el rigor humano se concentra en **revisar el plan antes de aprobarlo** (pasos breves, archivos compartidos de módulos previos y pruebas explícitas) y **exigir una corrida local determinista limpia** antes de cerrar.

> **En AI-DLC:** el rigor se elige con el alcance (*scope*) al iniciar el *Intent*. Para flujos mínimos, `poc`, `bugfix` o `express` (este último sin diseño, revisores ni aprobación de plan); para incrementos con dependencias, `classic` (predeterminado) o `mvp`; para módulos críticos, `enterprise`, que recorre las 33 etapas y es el único que parte en `strict` ([Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles) y [§5](#5-aprobar-el-plan-y-construir-por-pasos)). En el piloto técnico, la mitad de las compuertas de requisitos, dominio, unidades y contratos volvió con correcciones humanas, y ninguna de generación de código.

### D3. Gobernar desviaciones controladas y ajustar reglas que friccionan

En proyectos reales aparecen excepciones legítimas: archivos compartidos entre módulos, límites de presupuesto o restricciones del cliente. Si un bloqueo no ofrece salida, el desarrollador termina desactivando controles y queda solo frente a regresiones.

- **Ante una excepción justificada:** si relajas un bloqueo del entorno, registra el desvío y aplica de inmediato una comprobación compensatoria explícita (revisión manual de archivos modificados y pruebas de regresión sobre módulos compartidos).
- **Si el desvío se repite:** trátalo como señal de fricción excesiva y ajusta la configuración base del equipo al cierre del piloto o proyecto, en lugar de normalizar excepciones silenciosas.

> **En AI-DLC:** si `review-freeze` bajo `strict` bloquea una y otra vez ajustes legítimos en archivos compartidos o exige reverificar trabajo aprobado, baja explícitamente a `relaxed` con regresión local y ajusta `team.md` al cierre. En `relaxed` las guardas cedieron en 111 de 113 disparos del piloto técnico: desde ese momento, tu regresión local es el control. Si el costo viene de reevaluaciones globales de revisores, déjalos en `none`, porque `relaxed` no las evita ([Nivel 2 §1](#1-preparar-el-proyecto-y-elegir-controles) y [§6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

### D4. Usar una puerta determinista local y conservar el modelo mental

Una revisión hecha por un modelo de lenguaje es probabilística: puede aprobar entregas con defectos importantes abiertos. Además, aceptar código por la etiqueta, sin leerlo, erosiona la comprensión del equipo sobre el sistema.

- **Puerta determinista:** traslada toda exigencia binaria e innegociable (*lint* sin autoedición, comprobación de tipos y pruebas unitarias y de contrato que corren en local sin servicios externos) a un comando local reproducible. Ese comando decide si el código pasa; las revisiones por LLM y las alertas no bloqueantes son insumo de lectura, nunca sello automático.
- **Conservar el modelo mental:** revisa cada plan antes de programar, lee completos los informes de revisión automática y prueba localmente entregas acotadas para que el código generado no se vuelva una caja negra.

> **En AI-DLC:** la puerta determinista es el comando de verificación del *Intent*. El conductor lo propone en *Delivery Planning* (*«Use this command to verify each completed Unit?»*); si apruebas un comando local sin mutaciones como `make verificar` (plantilla en [Nivel 2 §6](#plantillas-mínimas-listas-para-copiar)), el motor lo ejecuta en cada *checkpoint*, solo cierra con salida 0 y exige otra aprobación para cambiarlo. Los informes `READY` de revisores LLM (que pueden incluir hallazgos `Major` activos) y los sensores informativos exigen lectura íntegra antes de aprobar ([Nivel 2 §6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

\newpage

### D5. Proteger la integridad de los documentos vigilados, acotar sesiones y dimensionar la delegación

Los entornos de proceso basados en archivos, como AI-DLC, comprueban la vigencia de los documentos con huellas criptográficas: editar fuera del entorno o superponer escrituras provoca reprocesos. Acumular contexto o delegar encargos extensos sin dividirlos dispara fallos y gasto.

- **Integridad del espacio de trabajo:** evita editar o reformatear documentos vigilados fuera del entorno para no alterar su huella criptográfica ni disparar la reverificación de etapas ya aprobadas, y evita correr comprobaciones de cierre mientras existan agentes escribiendo en paralelo.
- **Sesiones y delegación:** continúa en la misma sesión mientras haya margen de contexto, abre una sesión limpia en hitos o al acercarte al límite preventivo, exige ventana suficiente en el agente principal y divide encargos extensos en pasos breves con modelos económicos en tareas acotadas.

> **En AI-DLC:** las huellas SHA-256 vigilan especificaciones y planes (abrir tablas Markdown en editores externos puede alterar la huella) y las escrituras concurrentes de subagentes invalidan el *checkpoint*. Usa en el conductor una ventana amplia (en el piloto técnico, con 1 millón de *tokens*, 8 de 27 sesiones llegaron a 200.000 o más en los primeros cinco minutos) y corta cerca del 70 %: Kiro compacta por su cuenta al 80 % y el único subagente que llegó a ese punto falló después ([Nivel 2 §3](#3-cambio-de-sesión-y-reanudación), [§4](#4-modelos-y-esfuerzo-en-subagentes) y [§6](#6-bloqueos-revisiones-checkpoints-y-plantillas)).

## 1.3. Tablero mínimo para evaluar el piloto de equipo (criterios de salida)

Al cerrar el piloto de equipo (1 a 2 unidades o dos a cuatro semanas), dirección técnica y desarrollo revisan cuatro señales para escalar, ajustar o descartar el enfoque. Define antes de iniciar de qué registros sale cada una; si se definen al cierre, la evaluación queda en impresiones.

| Señal del piloto | Qué revisar en los registros | Alerta (referencia del piloto técnico) | Acción concreta |
| ---------- | --------------- | ------------------------ | --------------- |
| **Cumplimiento y cierre** | Controles relajados, bloqueos repetidos por etapa y cierres fallidos. | Se relaja sin correr regresión o una etapa se bloquea en varias unidades. *Piloto técnico: 15 de 23 cierres fallaron antes de pasar.* | Ajustar rigor o política base; reforzar la batería local previa al cierre. |
| **Calidad de revisión** | Hallazgos `Major` activos en informes aprobados y defectos hallados al leer o probar en local. | Se aprueba por la etiqueta `READY` sin leer. *Piloto técnico: 30 de 38 informes `READY` con `Major` activos; 2 eran defectos reales.* | Mover reglas binarias al comando de verificación y exigir lectura completa. |
| **Economía y flujo** | Costo por unidad frente al presupuesto, peso de la gestión del proceso, gasto en revisores y fallos largos. | La unidad cuesta más de lo presupuestado (D1) o los fallos suman lo que cuesta una unidad. Un porcentaje alto de gestión con costo bajo no es alerta: sube al abaratar el código. *Piloto técnico: la gestión fue del 34 % y del 46 % en cierres normales; dos fallos costaron casi una unidad.* | Acotar encargos por paso, usar modelos económicos en código y limitar revisores a módulos críticos. |
| **Adopción y fricción** | Qué ayudó, qué estorbó y si el desarrollador y el liderazgo técnico repetirían el flujo. | La fricción pesa más que la trazabilidad o no repetirían el flujo. | Simplificar las reglas o pasos con más fricción antes de sumar desarrolladores. |

**Regla de salida:** escala si ninguna señal está en alerta. Si alguna lo está, aplica su acción y repite con una unidad más; si dos o más siguen en alerta después de ese ajuste, descarta o rediseña el enfoque antes de sumar desarrolladores.

> **En AI-DLC:** la política vigente se ve en `/aidlc --status`; las cesiones de guardas y las verificaciones de cierre, en la bitácora `audit/` del *Intent*; los veredictos y hallazgos de cada revisión, en `reviews/review-NN.md` de su etapa; el gasto y el contexto, en el *harness* ([Nivel 2 §8](#comandos-diarios-por-harness)).

**Al escalar:** extiende el enfoque desarrollador por desarrollador, acompañando su primera funcionalidad con los costos y fricciones medidos. Publica una política breve de herramientas de IA permitidas, uso esperado y proyectos donde aplica según cada cliente, y revisa al cierre de cada proyecto las reglas de equipo, el rigor por defecto y la política de control. Por ahora, cada desarrollador conduce su propio *Intent* sobre módulos que no comparten archivos con los de otro: el trabajo de varias personas en un mismo *Intent* no se probó.

# Nivel 2. Operación táctica en AI-DLC

## Ciclo en dos escalas, roles y frontera de control

AI-DLC opera en dos escalas sobre una base determinista en disco: fija primero el contrato global del *Intent* (requisitos, dominio y unidades) y luego recorre un bucle por unidad (diseño y plan, construcción y *checkpoint*), permitiendo reabrir etapas ante cambios tardíos.

![Ciclo de trabajo en dos escalas en AI-DLC: contrato global del Intent, bucle por unidad y reapertura controlada ante cambios tardíos.](imagenes/fig-00-ciclo-dos-escalas.pdf){width=7.0in}

**Cuatro roles:**

- **Humano:** fija objetivos, decide en las compuertas (*gates*), revisa documentos y aprueba entregas.
- **Agente conductor (`aidlc`):** consulta al motor determinista, redacta especificaciones y delega tareas.
- **Subagente desarrollador (`aidlc-developer-agent`):** implementa código y pruebas de un encargo acotado.
- **Agente revisor (`advisory`, consultivo, o `adversarial`, crítico):** examina diseño o código, clasifica hallazgos por severidad (*Critical*, *Major* para defectos importantes en requisitos, contratos o pruebas, y menores) y emite un veredicto (`READY` o `NOT-READY`).

**Cinco niveles de trabajo en disco:** el *Space* guarda las reglas del equipo; cada *Intent* recorre una vez sus etapas globales (requisitos, dominio y unidades) y luego cada unidad repite sus etapas de diseño y código, divididas en pasos del plan.

![Niveles de trabajo en disco: las etapas globales se recorren una vez por Intent y cada unidad repite sus propias etapas, que se dividen en pasos.](imagenes/fig-01-niveles-disco.pdf){width=7.0in}

AI-DLC registra sus ***hooks* deterministas** en el *harness*. En Kiro actúan al iniciar la sesión y en cuatro eventos del flujo:

- **`UserPromptSubmit`:** sella cada mensaje humano con un identificador único; aprobar una compuerta o cambiar controles exige un mensaje nuevo (comprueba presencia y orden, no autoría).
- **`PreToolUse`:** bloquea con código de salida `2` las escrituras, comandos o delegaciones que infringen una guarda activa: plan sin aprobar (salvo `express` y `poc`) y, en `strict`, `review-freeze`.
- **`PostToolUse` (`write-audit-log`):** registra en la bitácora `audit/` los archivos que el agente edita con sus herramientas; lo que cambian los comandos de *shell* o el humano fuera del *harness* no queda registrado.
- **`Stop` (`aidlc-continue-workflow`):** al cierre de cada turno en ejecución supervisada, devuelve el control al desarrollador.

![Frontera de control en AI-DLC: los hooks median la ejecución sobre el harness, mientras la edición humana directa y los comandos shell escapan a write-audit-log y el seguimiento SHA-256 cubre especificaciones y planes (no código tras code-generation).](imagenes/fig-02-frontera-control.pdf){width=7.0in}

> **Qué exige siempre revisión humana:** el motor no lee por ti. No vigila el código tras `code-generation`, en etapas cerradas solo advierte (y solo bajo `strict`), los sensores informativos no detienen el flujo y un revisor puede devolver `READY` con hallazgos `Major` activos. Ante mensajes abiertos, el agente puede asumir decisiones no pedidas.

## 1. Preparar el proyecto y elegir controles

**Prerrequisito:** instala primero tu *harness* (Kiro, Claude Code o Codex CLI) y el paquete oficial de AI-DLC siguiendo la documentación de `awslabs/aidlc-workflows`. Luego, antes del primer proyecto y tras cada actualización, comprueba la instalación desde la raíz del repositorio:

1. **Comprueba versión e instalación:** ejecuta `aidlc version`. En CLI, revisa cambios previstos con `aidlc config --dry-run`, aplícalos con `aidlc config` y valida con `aidlc doctor`.
2. **Ejecuta el diagnóstico en chat** desde la raíz del proyecto:

| Harness | Diagnóstico inicial | Qué comprobar |
| --- | --- | --- |
| **Kiro CLI** | `kiro-cli chat` → `/aidlc --doctor` | Agente `aidlc` activo, *hooks* del motor y modelo de sesión |
| **Claude Code** | Abrir en el proyecto → `/aidlc --doctor` | Comandos, *hooks* (`UserPromptSubmit`, `PreToolUse`, `PostToolUse` y `Stop`) y permisos |
| **Codex CLI** | `codex` → `$aidlc --doctor` | *Hooks* habilitados y carga de `AGENTS.md` / *skill* |

*(Los hooks se probaron solo en Kiro CLI; en Claude Code, Codex CLI o un IDE, comprueba con `--doctor` que figuren activos. En Kiro IDE, `Stop` es solo consultivo, el rechazo de escritura es parcial y las cesiones en `relaxed` pueden quedar solo en la bitácora.)*

3. **Corrige advertencias de *hooks* o permisos antes de partir:** si `--doctor` muestra algún *hook* inactivo, reaplica `aidlc config` hasta pasar limpio; sin `UserPromptSubmit` se rechazan las aprobaciones de compuerta y sin `PreToolUse` desaparecen los bloqueos deterministas.
4. **Comprueba la ventana de contexto del agente conductor:** elige un modelo con ventana amplia (el piloto técnico usó 1 millón de *tokens*; ver D5).
5. **Inicia el *Intent*, elige alcance y fija convenciones:** ejecuta `/aidlc <descripción>` (o `$aidlc <descripción>`), revisa el alcance propuesto (D2) y copia las reglas base en `team.md` o `project.md` (plantillas en §6). Esas reglas son texto consultivo; para impedir que la política se rebaje desde el chat, agrega una sección `## Guard Policy` con la línea `Mode: strict` en `org.md`, `team.md` o `project.md` (no anula variables de máquina como `AIDLC_DISABLE_PLAN_APPROVAL_GUARD=1`). Comprueba `/aidlc --status`: 10 de los 11 alcances parten con `Guard Policy = off`. Si muestra `off`, envía antes de la primera compuerta un mensaje nuevo como *«fija Guard Policy en strict y revisores en advisory»*: es la configuración base del piloto de equipo (D1).

### Política de control y agentes revisores

AI-DLC separa la **política de control** (`strict`, `relaxed` u `off`) del **modo de revisores** (`none`, mostrado como `off` en estado, `advisory` o `adversarial`). Revisa `/aidlc --status` (o `$aidlc --status`) antes de cambiar controles.

![Matriz de combinación entre política de control y modo de agentes revisores, destacando la advertencia de alcance global sobre todo el Intent.](imagenes/fig-03-matriz-politicas.pdf){width=7.0in}

**Diferencia real entre modos:** en `strict`, el motor bloquea editar documentos ya revisados antes de su compuerta (`review-freeze`) y pide reaprobar el plan si se edita; editar etapas cerradas solo genera una advertencia. En `relaxed`, esas guardas ceden y quedan en la bitácora, así que comprueba tú los archivos tocados y corre regresión. En ambos modos se exige aprobar el plan inicial (salvo `express` y `poc`) y ninguno vigila el código tras `code-generation`.

**Dos advertencias operativas:**

- **Alcance global de revisores:** activar o reactivar revisores aplica a todo el *Intent* y puede exigir reevaluar unidades ya cerradas incluso en `relaxed`. Lista primero las unidades afectadas y dimensiona el costo (§4); si el impacto es alto, déjalos en `none` y revisa manualmente los cambios críticos.
- **Cómo cambiar controles:** pide el cambio en un nuevo mensaje de chat (`UserPromptSubmit` sella tu autorización) y compruébalo con `/aidlc --status`, salvo que `Mode: strict` esté fijado en la memoria del *Space*.

## 2. Requisitos, diseño y cambios tardíos

Los documentos aprobados en requisitos y diseño son la orden de trabajo para programar y probar. Ábrelos en disco antes de responder en cada compuerta.

1. **Deja escritas las restricciones:** las restricciones dichas en chat libre no pasan solas a documentos ni a `team.md`. Antes de aprobar, verifica que quedaron escritas en requisitos o en `team.md`.
2. **Separa *qué* de *cómo*:** en requisitos pide comportamiento comprobable, reglas de negocio y casos de fallo; deja rutas de archivo, clases y detalles volátiles para diseño y planes.
3. **Devuelve con *Request Changes* ante omisiones:** si falta una regla o hubo mala interpretación, devuelve el documento con la corrección exacta y vuelve a leerlo en disco antes de responder *Approve*.

### Absorber un cambio de requisitos sobre trabajo aprobado

1. Consulta `/aidlc --status` e identifica requisitos afectados, unidades dependientes y archivos compartidos.
2. Pide al agente conductor listar documentos, contratos y pruebas afectados antes de programar.
3. Reabre la etapa con `/aidlc --stage <etapa>` usando el identificador de `/aidlc --status` (global para requisitos de producto; agrega `--unit <unidad>` para acotarlo a una unidad que ya pasó por esa etapa y conserva documentos previos).
4. En cada etapa reabierta, elige *Keep* para lo vigente, *Modify* para ajustes puntuales y *Redo* solo para rediseños profundos.
5. Antes de cerrar el cambio, ejecuta pruebas de regresión sobre toda unidad previa cuyos archivos compartidos hayan cambiado.

## 3. Cambio de sesión y reanudación

Mientras queda trabajo pendiente y la ventana de contexto sigue holgada, continúa en la misma sesión para evitar recargas innecesarias de protocolos. Abre una sesión limpia solo por un motivo concreto: **(a)** el contexto se acerca al ~70 % de la capacidad del modelo (porcentaje visible con los comandos de §8), **(b)** cierras un hito con el contexto cargado (por ejemplo, el diseño de una unidad antes de pasar a código), **(c)** cambias de modelo o esfuerzo, o **(d)** termina la jornada o la sesión se cortó por error.

![Cambio controlado de sesión. La sesión nueva recupera estado y especificaciones desde disco sin arrastrar el historial del chat previo.](imagenes/fig-04-cambio-sesion.pdf){width=7.0in}

1. **Pausa en un punto recuperable:** si la compuerta está lista, responde *Approve* y pide pausar en la misma respuesta (*«Approve, but let's stop there for today»*). Si pausas en una etapa abierta, comprueba en disco archivos y casillas del plan y ejecuta `/aidlc park` (o `$aidlc park`).
2. **Reanuda en una sesión limpia:** abre una sesión nueva en el mismo repositorio, selecciona modelo y esfuerzo y ejecuta `/aidlc --resume` (o `$aidlc --resume`). El conductor relee protocolos y documentos y llena rápido la ventana: comprueba el porcentaje de contexto a los pocos minutos.
3. **Comprueba la unidad propuesta antes de contestar:** el agente conductor obedece al estado guardado en disco por el motor, no a promesas del chat anterior. Vigila dos casos:
   - **Unidad ya cerrada:** las notas libres en el chat o en la bitácora `audit/` tras `park` no frenan el avance al reanudar; el motor abrirá la unidad siguiente. Para corregir pendientes en una unidad cerrada, reábrela con `/aidlc --stage <etapa> --unit <unidad>`.
   - **Orden entre unidades elegibles:** al cerrar una unidad añadida después, el motor puede proponer otra unidad elegible del mismo nivel de dependencia en vez de la esperada. Revisa `/aidlc --status` antes de responder. Si la unidad deseada ya inició etapas previas, reábrela con `/aidlc --stage <etapa> --unit <unidad>`; si aún no inicia, esta versión no permite reordenar unidades del mismo nivel: completa la propuesta o pausa el flujo.

**Si la sesión falla o satura el contexto:** no sigas en la misma sesión. Comprueba el repositorio (`git status`) y las casillas del plan, abre una sesión limpia y ejecuta `/aidlc --resume`.

## 4. Modelos y esfuerzo en subagentes

Las ejecuciones que delegan en subagentes concentran la mayor parte del gasto: su modelo y esfuerzo pesan en el presupuesto mucho más que el chat principal.

| Tipo de tarea | Elección recomendada |
| --- | --- |
| Requisitos, contradicciones y diseño entre unidades | Modelo de alta capacidad (p. ej., Opus) y esfuerzo suficiente para evaluar dependencias. |
| Conducir una unidad con diseño claro (**agente conductor**) | Modelo equilibrado con **ventana amplia** para absorber protocolos y documentos al reanudar sin compactación temprana. |
| Programar un paso acotado con archivos y pruebas definidos (**subagente desarrollador**) | Modelo económico confiable con herramientas (p. ej., Haiku o Sonnet); escala solo tras diagnosticar dos fallos seguidos. |
| Fallos persistentes o revisión de archivos compartidos | Sube capacidad o esfuerzo tras comprobar que especificación y alcance son correctos. |

Comprueba cómo hereda tu *harness* el modelo de los subagentes antes de delegar:

| Harness | Comportamiento de herencia | Acción recomendada |
| --- | --- | --- |
| **Kiro CLI** | `/model` cambia solo el chat visible; subagentes nuevos usan la preferencia guardada. Fijar `--effort` por agente exige indicar también `--model`. | Fija el modelo por defecto con `/model set-current-as-default` o `aidlc config models --session-model <id>`. Para diferenciar por rol usa `aidlc config models --show` y `--help` (siempre `--model` junto con `--effort`), y comprueba con `aidlc doctor`. |
| **Claude Code / Codex CLI** | Sin política registrada, conductor y subagentes heredan la sesión, salvo los revisores, que bajan un nivel; el asistente inicial registra el preset `balanced` (esfuerzo medio). | Revisa con `aidlc config models --show` y ajusta por agente solo si necesitas diferenciarlo. |
| **IDE (Kiro IDE, Cursor, Copilot)** | El selector del IDE suele gobernar sesión y subagentes con reglas propias. | Revisa la configuración del IDE antes de atribuir cambios de modelo a AI-DLC. |

### Cómo dimensionar el costo antes de delegar o activar revisores

Antes de delegar o activar revisores, calibra con el protocolo del [Anexo técnico](#anexo-técnico-órdenes-de-magnitud-y-calibración). Para contener el costo, usa modelos económicos en los subagentes de código tras cerrar el diseño y divide los planes extensos por paso (§5): una ejecución fallida larga puede costar media unidad.

## 5. Aprobar el plan y construir por pasos

Antes de aprobar `code-generation-plan.md`, ábrelo junto con `unit-test-instructions.md` y comprueba tres puntos: cada paso lista archivos, requisitos y pruebas automatizadas; todo archivo compartido de unidades previas aparece explícitamente; y ningún paso acumula demasiado trabajo sin pruebas intermedias (ver plantilla en §6). Si falta algo, usa *Request Changes*.

![Delegación nativa del plan completo frente a encargos secuenciales de un subagente nuevo por paso para acotar la ventana de contexto. El 80 % marca el punto en que el harness compacta por su cuenta; la guía corta antes, cerca del 70 % (§3).](imagenes/fig-05-construccion-pasos.png){width=7.0in}

- **Ruta nativa:** el agente conductor entrega el plan completo a un subagente desarrollador con su contrato de pruebas. Úsala en pasos breves o muy acoplados para ahorrar coordinación.
- **Paso acotado:** si el plan tiene algún paso extenso o más de 3 pasos poco acoplados, o quieres revisar avances uno a uno, registra la regla en `team.md` y pide delegar solo el siguiente paso pendiente a un subagente nuevo. Reduce el riesgo de saturar o compactar la ventana de contexto a cambio de recargar especificaciones por paso.
- **Al terminar o interrumpirse:** contrasta las casillas del plan con los archivos reales y `code-summary.md`, y confirma las pruebas exigidas antes del *checkpoint*.

## 6. Bloqueos, revisiones, *checkpoints* y plantillas

Antes de relajar la política de control frente a un bloqueo, identifica su causa:

| Señal observada | Causa probable | Qué hacer |
| --- | --- | --- |
| Escritura o delegación abortada (código **2**) antes de programar | Falta aprobación del plan (`PreToolUse`) | Revisa y aprueba `code-generation-plan.md` en su compuerta. |
| Edición bloqueada sobre un documento ya revisado | Archivo congelado (`review-freeze`) | Usa *Request Changes* en la etapa abierta o pide desbloquear en un nuevo mensaje de chat para registrar tu autorización. |
| Rechazo al aprobar compuerta o cambiar controles | Guarda de presencia humana (`UserPromptSubmit`) | Envía un nuevo mensaje explícito de aprobación o cambio; el motor rechaza reutilizar un turno previo. |
| El motor ofrece rehacer una etapa tras abrir o guardar un archivo sin cambiar contenido | Un editor externo reformateó el archivo y cambió su huella SHA-256 (p. ej., tablas Markdown en Obsidian) | Comprueba el cambio con `git diff`, restaura el formato con `git checkout` y edita esos documentos solo desde el *harness*. |
| Comprobación sale con código **0**, pero no queda en `verified=true` | Un archivo cambió durante la ejecución (huella alterada) | Espera a que terminen los subagentes paralelos, evita comandos que reformateen archivos y repite la ejecución limpia. |
| Agente revisor devuelve `READY` con hallazgos `Major` | La rúbrica admite hasta dos `Major` sin bloquear | Lee el informe completo y corrige cualquier defecto real en requisitos, contratos o pruebas antes de avanzar. |

### Lista de comprobación de cierre limpio

1. **Aprueba `make verificar` como comando de verificación:** cuando el conductor lo pregunte en *Delivery Planning* (o en el primer *checkpoint*, si aún no había comando), aprueba ese comando exacto: el motor lo ejecutará en cada *checkpoint*. Fija además en `team.md` correrlo antes de pedir revisión y córrelo tú antes de aprobar el cierre.
2. **Usa un comando sin mutaciones:** agrupa *lint* en modo solo lectura, tipos y pruebas deterministas sin autoformateadores ni reportes que escriban archivos dentro de rutas vigiladas durante la corrida.
3. **Cierra el *checkpoint* sin subagentes paralelos:** espera a que terminen todas las delegaciones activas y lee informes de revisores y alertas de sensores antes de aprobar el cierre, aunque el veredicto indique `READY`.

### Plantillas mínimas listas para copiar

**1. Memoria de equipo mínima (`aidlc/spaces/<space>/memory/team.md`):**

```markdown
# Reglas del equipo (texto consultivo: comprobar en compuertas)
- Antes de pedir revisión o checkpoint, ejecutar `make verificar` y confirmar salida 0.
- En planes con algún paso extenso o más de 3 pasos poco acoplados, delegar un solo paso pendiente por subagente.
- Iniciar pasos acotados con modelo económico; escalar de modelo solo tras diagnosticar 2 fallos seguidos.
- Al tocar archivos compartidos de unidades previas, ejecutar su batería de regresión antes de cerrar.
```

**2. Comando de verificación sin mutaciones (`Makefile`, adaptar al lenguaje del proyecto):**

```makefile
.RECIPEPREFIX = >   # Sin tabuladores al copiar desde el PDF (GNU Make 3.82+)
.PHONY: verificar
verificar:
> ruff check --no-cache src tests      # Lint solo lectura (o: npx eslint src)
> mypy --cache-dir=/dev/null src       # Tipos sin escribir caché (o: npx tsc --noEmit)
> pytest -q -p no:cacheprovider        # Pruebas sin escribir cachés ni reportes en el repo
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

![Recorrido operativo del ejemplo de cinco unidades: preparación, cierre de U1, pausa controlada en U2, cambio tardío y continuación hacia U3–U5.](imagenes/fig-06-ejemplo-recorrido.png){width=7.0in}

1. **Preparación (§1):** ejecutas `aidlc config`, `aidlc doctor`, `/aidlc --doctor` y `/aidlc --status`; eliges una ventana amplia para el conductor, seleccionas el alcance adecuado (p. ej. `classic` o `mvp`), fijas `strict` con revisores en `advisory` desde el inicio del *Intent* (mantenlos activos: reactivarlos después obliga a reevaluar unidades cerradas) y copias las plantillas de `team.md` y `make verificar`.
2. **Requisitos y diseño (§2):** respondes numerado separando opción y condición (*«Opción 1: solo el coordinador asigna solicitudes; otro rol recibe rechazo registrado»*), compruebas que todo acuerdo quedó escrito en disco sin rutas internas y apruebas los contratos de U1 a U5.
3. **Construcción y cierre de U1 (§4–§6):** revisas el plan (pasos, archivos compartidos y pruebas) y el modelo heredado por el subagente desarrollador, apruebas el plan, lees completo el informe del revisor (corrigiendo hallazgos `Major` reales aunque diga `READY`) y cierras el *checkpoint* con `make verificar` sin subagentes paralelos. *(Si después bajas a `relaxed` en unidades menos críticas, ejecuta pruebas de regresión compensatorias.)*
4. **Cambio de sesión durante U2 (§3):** si el contexto se acerca al 70 % tras terminar los pasos 1 y 2, ejecutas `/aidlc park`, abres una sesión limpia, compruebas el modelo activo y corres `/aidlc --resume`. Verificas que propone U2 paso 3, completas pasos 3 y 4 y cierras U2. *(Si apareciera un defecto tras cerrar U2, la reabrirías con `/aidlc --stage <etapa> --unit u2` usando el identificador de `--status`.)*
5. **Cambio tardío tras cerrar U2 (§1–§3):** el cliente agrega un estado de aprobación con notificación. Revisas `/aidlc --status`, evalúas el impacto sobre U1–U3 y reabres requisitos con `/aidlc --stage <etapa>`, usando *Keep* en lo vigente y *Modify* en lo afectado. Luego corres pruebas de regresión sobre U1 y U2 y compruebas en `/aidlc --status` qué unidad propone continuar el motor antes de seguir con U3–U5.

## 8. Referencia rápida

### Controles deterministas de AI-DLC y revisiones humanas

| Dimensión | Control determinista de AI-DLC | Revisión humana y práctica recomendada |
| --- | --- | --- |
| **Aprobaciones y política** | `UserPromptSubmit` exige un mensaje humano nuevo para aprobar o cambiar controles; `PostToolUse` registra las ediciones del agente (no las de *shell*). | Lee cada documento antes de aprobar, responde numerado y confirma que las condiciones quedaron escritas en disco. |
| **Ejecución de plan** | `PreToolUse` bloquea escrituras o delegaciones sin plan aprobado (salvo `express`, `poc` o variable de máquina, §1); en `relaxed` cede la reaprobación ante cambios posteriores. | Revisa pasos acotados, archivos compartidos de unidades previas, pruebas y modelo heredado por el subagente. |
| **Cambios y vigencia** | Las huellas SHA-256 vigilan especificaciones y planes, no el código tras `code-generation`; en `strict`, `review-freeze` bloquea ediciones de documentos revisados antes de su compuerta. | Evita reformatear documentos fuera de AI-DLC y ejecuta pruebas de regresión cuando operes en `relaxed`. |
| **Calidad y cierre** | El *checkpoint* ejecuta el comando de verificación aprobado y exige salida **0** y huella sin cambios concurrentes. | Usa `make verificar` como puerta determinista, lee todos los hallazgos `Major` aunque el revisor devuelva `READY` y revisa sensores. |
| **Sesiones y enrutamiento** | El motor guarda el estado en disco y enruta según el grafo de dependencias; `Stop` devuelve el turno en ejecución supervisada. | Sigue en la misma sesión si hay margen; revisa la unidad propuesta tras `--resume`, usa una ventana amplia en el conductor y corta cerca del 70 %. |

### Comandos diarios por *harness*

| Momento del flujo | Kiro CLI / Claude Code | Codex CLI | Condición y comprobación |
| --- | --- | --- | --- |
| Instalar y diagnosticar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | `aidlc config` · `aidlc doctor` · `$aidlc --doctor` | *Hooks* activos y sin bloqueos de permisos |
| Consultar estado y controles | `/aidlc --status` | `$aidlc --status` | Política de control, revisores, etapas y unidad vigente |
| Pausar en compuerta lista | *Approve* + pedir pausa en la misma respuesta | *Approve* + pedir pausa en la misma respuesta | Aprobación asentada antes de cerrar sesión |
| Pausar etapa en curso | `/aidlc park` | `$aidlc park` | Solo en etapas abiertas; comprobar archivos y casillas en disco |
| Reanudar trabajo | `/aidlc --resume` | `$aidlc --resume` | Comprobar unidad, paso y orden asignado por el motor |
| Reabrir etapa o unidad | `/aidlc --stage <etapa> [--unit <u>]` | `$aidlc --stage <etapa> [--unit <u>]` | Identificador de `--status`; `--unit` requiere documentos previos |
| Fijar modelo de subagentes | `aidlc config models --show`; en Kiro, además, `/model set-current-as-default` (§4) | `aidlc config models --show` | Comprobar modelo del próximo subagente antes de delegar |
| Ver contexto y consumo | Kiro: `/context show` · `/usage`; Claude Code: `/context` · `/usage` | `/status` | Corte cerca del 70 % y gasto para el tablero (§1.3); en Kiro incluye el de los subagentes |

## Anexo técnico: órdenes de magnitud y calibración {.unnumbered .unlisted}

> **Alcance de estas cifras:** provienen del piloto técnico: un desarrollador, AI-DLC v2.11.2 sobre Kiro CLI 2.35.1, 7.080 créditos y 47 h de máquina en dos episodios (la entrega inicial de un prototipo en AWS y un cambio tardío para exportar telemetría OTLP desde módulos ya cerrados). Úsalas como **órdenes de magnitud**, no como tarifas de otros *harnesses*.

![Palancas de gasto del piloto técnico. A: dónde se concentra el gasto; los turnos que delegan (31,7 % del total) suman el 84,7 % (→ §4 y §5). B: el cambio tardío, con modelos económicos en sus delegaciones (del.), costó un 33,4 % menos que los cierres normales de la entrega inicial (→ §4). C: ocupación de contexto del conductor en 27 sesiones (→ ventana amplia y corte cerca del 70 %, D5).](imagenes/fig-07-anexo-dashboard.pdf){width=7.0in}

### Protocolo breve de calibración en tu equipo

La **gestión del proceso** son los turnos que solo leen o escriben documentos del flujo (`aidlc/`) o ejecutan comandos del motor, sin programar ni probar; el resto es construcción y pruebas.

1. **Mide el piloto de equipo en dos partes:** registra por separado lo que cuesta cerrar las etapas globales de *Inception* (requisitos, dominio, unidades y contratos, que corren una vez por *Intent*) y lo que cuesta cerrar la primera unidad (§8). Anota también si corrió con revisores o en `none` y las horas humanas de lectura y aprobación. En el piloto técnico, sin contar las etapas globales, cada unidad de la entrega inicial costó unos **2.010 créditos** y **9,6 h** de máquina, o unos **1.370 créditos** sin dos ejecuciones fallidas.
2. **Proyecta el proyecto:** etapas globales + unidades previstas × costo de la unidad (multiplicar la primera medición completa, con las etapas globales dentro, sobrestima el total). Si el piloto corrió en `none` y activarás revisores, mide una unidad con revisores antes de proyectar (en el piloto técnico, las ejecuciones con solo revisores sumaron el 23 % del gasto). Registra aparte cada cambio tardío que reabra requisitos. Si la unidad costó más de lo presupuestado, revisa el rigor (D2) antes de proyectar.
3. **Fija un tope por ejecución:** si un turno duplica la mediana del piloto de equipo o reintenta sin avanzar, detén la delegación, recorta los pasos del plan (§5) y comprueba en local con `make verificar`.
