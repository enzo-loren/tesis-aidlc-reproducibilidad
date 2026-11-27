# Guía inicial de adopción y operación cotidiana de AI-DLC

**Morris & Opazo · Primera edición para equipos de desarrollo**

Esta guía acompaña al desarrollador que conduce un proyecto completo con AI-DLC: preparar el entorno y sus controles, conducir requisitos y diseño, cambiar de sesión, elegir modelos, construir por pasos y verificar antes de entregar. Puedes recorrer el ejemplo trabajado de principio a fin o consultar directamente el procedimiento de la situación que enfrentas.

**Versión de referencia:** AI-DLC Workflows 2.0 ([tag oficial v2.11.2](https://github.com/awslabs/aidlc-workflows/tree/v2.11.2)). Comprueba siempre los comandos disponibles en tu instalación local.

> **Alcance de la evidencia:** los procedimientos, advertencias operativas y recomendaciones de contexto y modelos de esta guía fueron validados empíricamente en un caso de estudio sobre **Kiro CLI 2.35.1** con **AI-DLC v2.11.2**; los comandos equivalentes y reglas de herencia para **Claude Code**, **Codex CLI** e **IDEs** se derivan de la documentación oficial del tag `awslabs/aidlc-workflows@v2.11.2` y deben comprobarse localmente con `aidlc doctor`.

## Fundamentos operativos de SDD y AI-DLC

### Tres artefactos clave en Spec-Driven Development (SDD)

El desarrollo guiado por especificaciones evita que el diseño del software quede disperso en mensajes de chat. Separa la información del proyecto en tres capas (una efímera y dos persistentes):

| Artefacto | Alcance | Contenido | Regla práctica |
| --- | --- | --- | --- |
| **Prompt efímero** | Un turno de chat | Instrucciones conversacionales puntuales | Sirve para consultas rápidas; se diluye al cambiar de sesión y no opera como contrato revisable. |
| **Especificación SDD** | Una funcionalidad o cambio (*Intent* / unidad) | **Qué:** requisitos, casos de fallo y criterios verificables. **Cómo:** diseño, contratos y plan de tareas | Referencia versionada en disco antes de generar código; evita mezclar rutas o detalles volátiles en los requisitos. |
| **Contexto transversal (*steering*)** | Todo el repositorio o equipo | Convenciones y normas en `org.md`, `team.md` y `project.md` | Rige todas las sesiones y se inyecta al arrancar cada sesión. |

### Fábrica de software ejecutable, roles y controles deterministas

La documentación oficial de AI-DLC v2.11.2 ([`AGENTS.md`](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/AGENTS.md)) define el marco como **«una fábrica de software para diseño guiado por especificaciones»**: el ***harness*** (Kiro CLI, Claude Code o Codex CLI) es el entorno de ejecución, los **alcances (*scopes*)** activan etapas como estaciones de trabajo, cada artefacto aprobado actúa como orden de trabajo para la estación siguiente y las reglas de memoria conservan aprendizajes.

En cada ciclo intervienen cuatro roles y cinco elementos básicos:

- **Roles:** el **humano** fija objetivos, decide en compuertas (*gates*) e inspecciona entregas; el **agente conductor** (`aidlc`) consulta al motor determinista, redacta especificaciones y delega trabajo; el **agente desarrollador** (`aidlc-developer-agent`) implementa código y pruebas de un encargo acotado; el **agente revisor** (`advisory` o `adversarial`) examina diseño o código y emite observaciones con severidad y veredicto.
- **Elementos en disco:** **Space** (reglas transversales del equipo), **Intent** (encargo con su estado, grafo y auditoría), **Etapa** (actividad con entradas y salidas), **Unidad (*Unit*)** (incremento implementable con diseño, código y pruebas) y **Paso (*Step*)** (tarea concreta del plan de programación).

A diferencia de flujos basados únicamente en instrucciones de texto, AI-DLC v2.11.2 impone sus reglas mediante dos ***hooks* deterministas** instalados en el *harness*:

- **`UserPromptSubmit` (`human-presence`):** sella cada mensaje real del humano con un *token* interno infalsificable y un `Message Id` de un solo uso; el agente no puede autoaprobar compuertas ni reutilizar mensajes previos.
- **`PreToolUse`:** intercepta escrituras, comandos y delegaciones antes de ejecutarse y los aborta con código de salida `2` si falta aprobar el plan (`plan-approval-guard`), si un archivo está congelado tras revisión (`review-freeze`) o si se vulnera la integridad del motor (`runtime-integrity`, siempre activa).

```mermaid
flowchart TD
    H["Humano<br/>(decide y aprueba compuertas)"] -->|"Turno humano"| U["Hook UserPromptSubmit<br/>(presencia humana y Message Id)"]
    U --> C["Agente conductor<br/>(aidlc)"]
    C -->|"Consulta estado y grafo"| M["Motor determinista<br/>(estado, grafo y SHA-256)"]
    C -->|"Escrituras, delegaciones<br/>y cambios de política"| P{"Hook PreToolUse<br/>(plan, freeze, integridad)"}
    P -->|"Bloqueado (código 2)"| C
    P -->|"Permitido"| S["Agente desarrollador<br/>y Agente revisor"]
    S -->|"Código, pruebas e informes"| M
```

*Figura 1. Frontera de control en AI-DLC v2.11.2. Los hooks del harness impiden omitir aprobaciones humanas, programar sin plan autorizado o alterar el estado del motor.*

> **Límite que siempre debes cubrir tú:** los *hooks* aseguran el orden de etapas, las firmas humanas y la estabilidad de huellas SHA-256, pero **no reemplazan tu lectura donde interviene texto probabilístico**: ante respuestas abiertas el modelo puede inferir decisiones no pedidas, los sensores informativos (`advisory`) no detienen el flujo y los agentes revisores pueden emitir `READY` aun con hasta dos hallazgos `Major` activos.

## Ruta de trabajo

```mermaid
flowchart LR
    A["1. Preparar<br/>proyecto y harness"] --> B["2. Revisar<br/>requisitos y diseño"]
    B --> C{"¿Abrir<br/>otra sesión?"}
    C -->|"Continuar"| D["4. Elegir modelo<br/>para la unidad"]
    C -->|"Cambiar"| R["3. Guardar y<br/>reanudar estado"]
    R --> D
    D --> E["5. Aprobar plan<br/>y ejecutar pasos"]
    E --> F["6. Verificar pruebas<br/>y checkpoint"]
    F --> G["Siguiente unidad<br/>o etapa"]
```

*Figura 2. Recorrido modular para operar AI-DLC. El estado persiste en disco; cambiar de sesión depende del modelo y del margen de contexto.*

| Situación de trabajo | Procedimiento |
| --- | --- |
| Iniciar proyecto, comprobar *hooks* y fijar controles | [1. Preparar el proyecto](#1-preparar-el-proyecto) |
| Revisar especificaciones o absorber cambios de requisitos | [2. Requisitos y diseño](#2-conducir-requisitos-y-diseño) |
| Pausar, abrir otra sesión o recuperar avance | [3. Cambio de sesión](#3-elegir-cuándo-cambiar-de-sesión-y-reanudar) |
| Elegir modelo y esfuerzo para agente conductor y subagentes | [4. Modelos y esfuerzo](#4-elegir-modelo-y-esfuerzo) |
| Aprobar el plan y programar por pasos | [5. Construcción por pasos](#5-aprobar-y-ejecutar-la-generación-de-código-por-pasos) |
| Resolver bloqueos, revisar informes y cerrar *checkpoints* | [6. Bloqueos y *checkpoints*](#6-atender-bloqueos-revisiones-y-checkpoints) |
| Recorrer un caso completo de principio a fin | [7. Ejemplo trabajado](#7-ejemplo-de-aplicación-sistema-web-de-solicitudes-de-servicio) |
| Consultar garantías deterministas y comandos frecuentes | [8. Referencia rápida](#8-hoja-de-referencia-rápida) |

## 1. Preparar el proyecto

Antes del primer proyecto, instala AI-DLC siguiendo la [guía oficial](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/guide/01-getting-started.md) y repite el diagnóstico tras cada actualización del *harness* o del marco.

1. Comprueba la versión con `aidlc version` desde la raíz del repositorio. Si dispones de la CLI, ejecuta `aidlc config --dry-run`, aplica con `aidlc config` y valida con `aidlc doctor`.
2. Abre el *harness* en la raíz del proyecto y ejecuta el diagnóstico en chat según tu entorno:

| Harness | Diagnóstico inicial | Qué comprobar |
| --- | --- | --- |
| **Kiro CLI** | `kiro-cli chat` → `/aidlc --doctor` | Agente `aidlc` activo, *hooks* del motor y modelo de sesión |
| **Claude Code**† | Abrir en el proyecto → `/aidlc --doctor` | Comandos, *hooks* (`PreToolUse`, `UserPromptSubmit`) y permisos |
| **Codex CLI**† | `codex` → `$aidlc --doctor` | Confianza de *hooks* habilitada y carga de `AGENTS.md` / skill |

*† Comandos según documentación oficial de AI-DLC v2.11.2; Kiro CLI fue validado empíricamente.*

3. **No ignores advertencias sobre *hooks* ni permisos:** sin `UserPromptSubmit` y `PreToolUse` activos, AI-DLC pierde cumplimiento determinista y se comporta como un archivo de instrucciones que el agente puede saltarse.
4. Verifica que el **agente conductor** use un modelo con ventana superior a 200.000 *tokens* en proyectos de varias etapas (ver secciones 3 y 4).
5. Inicia el *Intent* (`/aidlc <descripción>` en Kiro CLI/Claude Code o `$aidlc <descripción>` en Codex CLI) y revisa alcance y etapas propuestas antes de aprobar. Durante *Practices Discovery*, registra convenciones de arquitectura y pruebas en `team.md` o `project.md`. Recuerda que las convenciones en Markdown orientan mediante texto y exigen inspección humana, mientras que `Mode: strict` en memoria sí bloquea rebajar la política de control.

### Elegir política de control y agentes revisores

AI-DLC separa la **política de control (*Guard Policy*)** (`strict`, `relaxed` u `off`), que gobierna cinco guardas deterministas, de los **agentes revisores especializados** (`none`, `advisory` o `adversarial`). Consulta siempre `/aidlc --status` (o `$aidlc --status` en Codex CLI) antes de ajustar controles: en v2.11.2, diez de los once alcances predefinidos arrancan en `off` (solo `enterprise` arranca en `strict`).

| Situación del proyecto | Configuración recomendada |
| --- | --- |
| Requisitos todavía en ajuste frecuente con el cliente | `relaxed` con pruebas de regresión y revisiones selectivas sobre cambios sensibles. |
| Requisitos cerrados o cambios sobre permisos, seguridad o contratos | `strict` junto con agentes revisores activos sobre los módulos críticos. |

- **En `strict`:** operan las cinco guardas (aprobación de plan, `review-freeze`, transiciones de estado, alcance del revisor y presencia humana); cualquier cambio en código o documentos ya revisados vuelve a exigir aprobación o revisión.
- **En `relaxed`:** se desactivan la reaprobación automática de plan y `review-freeze`; las guardas ceden el paso registrando la excepción (`CHANGE_ACCEPTED`). **Al bajar controles asumes verificar a mano** qué archivos cambiaron y ejecutar las pruebas de regresión afectadas.
- **Al activar o reactivar agentes revisores:** el modo de revisión rige para todo el *Intent*. Reactivar agentes revisores en mitad del proyecto puede exigir revisar unidades ya construidas incluso bajo `relaxed`, y la dispensa `--over-unfinished-review` solo cubre una revisión iniciada e incompleta, nunca etapas sin revisar. Antes de encender agentes revisores o subir a `strict`, lista las unidades pendientes y estima el costo tomando como referencia una revisión previa de alcance similar en tu propio proyecto.
- Para rebajar cualquier guarda, da una instrucción explícita en chat; el motor pedirá referenciar tu `Message Id` vigente y podrás confirmar el cambio con `/aidlc --status`.

## 2. Conducir requisitos y diseño

Los documentos aprobados en requisitos y diseño funcionan como orden de trabajo para construir y probar. Revísalos siempre en disco antes de responder en la compuerta.

1. **Responde sin ambigüedad.** Cuando una respuesta queda abierta o mezcla preferencias sin numerar, el agente puede inferir decisiones que no pediste o cruzar etiquetas de preguntas. Separa el número de opción y cualquier condición adicional (por ejemplo: «Opción 2: conservar trazas y reintentar. Condición: mantener la cola de mensajes»). Las restricciones dichas en conversación libre fuera de formularios no se trasladan automáticamente a requisitos ni reglas de equipo; confirma siempre que quedaron escritas en el documento aprobado.
2. **Separa *qué* de *cómo*.** En requisitos, exige comportamiento verificable, reglas de negocio, casos de fallo y criterios comprobables por pruebas; deja rutas de archivo, clases y detalles volátiles para diseño y planes, evitando obsolescencia prematura (*spec decay*).
3. **Usa *Request Changes* sin dudar.** Si falta una regla o el agente interpretó mal una condición, devuelve la compuerta pidiendo la corrección concreta y vuelve a leer el archivo antes de elegir *Approve* (o *Approve, stop here* si deseas pausar antes de la etapa siguiente).

### Absorber un cambio de requisitos tras aprobar diseño o código

1. Consulta `/aidlc --status` e identifica el requisito afectado, las unidades dependientes y los archivos compartidos entre unidades.
2. Pide al agente conductor mapear documentos, contratos y pruebas afectados antes de programar.
3. Reabre la etapa correspondiente con `/aidlc --stage <etapa>` (para un requisito del producto, vuelve al análisis de requisitos global; si solo cambia el diseño de una unidad que ya alcanzó esa etapa y conserva artefactos en disco, acota con `--unit <unidad>`).
4. En cada etapa reabierta, elige *Keep* para documentos vigentes, *Modify* para ajustes acotados y *Redo* solo para rediseños profundos.
5. **Evita autoformateadores de tablas Markdown en v2.11.2:** las huellas SHA-256 de vigencia normalizan saltos de línea y casillas del plan, pero no el espaciado interno de tablas (corrección integrada después en `main` mediante PR #3378). Abrir y guardar artefactos aprobados en editores que realinean tablas (como Obsidian) genera falsos avisos de desactualización.
6. Antes de cerrar el cambio, incluye pruebas de regresión sobre cualquier unidad previa cuyos archivos compartidos hayan sido modificados.

## 3. Elegir cuándo cambiar de sesión y reanudar

Abrir una sesión limpia al cerrar el diseño de una unidad y antes de iniciar la generación de código (*Code Generation*) suele ser el corte más limpio cuando la programación será extensa, necesitas cambiar de modelo o el contexto ya superó un margen cómodo.

```mermaid
flowchart TD
    A["Trabajo actual"] --> B{"¿Documento listo<br/>y aprobación solicitada?"}
    B -->|"Sí"| C["Approve, stop here"]
    B -->|"No"| D["Guardar avances<br/>y utilizar park"]
    C --> E["Archivos en disco:<br/>estado, grafo y audit"]
    D --> E
    E --> F["Nueva sesión en<br/>el mismo proyecto"]
    F --> G["Seleccionar modelo<br/>y ejecutar resume"]
    G --> H["Comprobar etapa, unidad<br/>y prioridad del motor"]
    H --> I["Continuar trabajo"]
```

*Figura 3. Cambio controlado de sesión. La nueva sesión recupera estado y especificaciones desde disco, sin heredar el historial del chat anterior.*

### Cómo pausar y evitar las trampas de primacía del motor

1. **Punto recuperable:** si esperas aprobar un documento listo, responde *Approve, stop here*. Si interrumpes una etapa todavía abierta, utiliza `/aidlc park` (o `$aidlc park` en Codex CLI) tras confirmar que los archivos y casillas del plan en disco reflejan el avance real.
2. **Reanudación:** abre una sesión nueva en el mismo repositorio, confirma modelo y esfuerzo y ejecuta `/aidlc --resume` (o `$aidlc --resume`).
3. **Comprueba la unidad propuesta antes de responder:** el agente conductor obedece primero al motor determinista y no a promesas hechas en el chat anterior. Verifica siempre dos casos:
   - **Pendientes tras cerrar una unidad:** si una unidad ya cerró, las notas libres en `audit.md` no detienen el avance al ejecutar `park` y `--resume`; el motor abrirá la unidad siguiente. Para corregir hallazgos en una unidad ya cerrada, reábrela explícitamente con `/aidlc --stage <etapa> --unit <unidad>`.
   - **Orden entre unidades elegibles:** en ejecución serial, el motor prioriza por niveles topológicos de dependencia (Kahn) y orden alfabético. Al cerrar una unidad insertada tarde, puede proponer otra unidad elegible de un nivel anterior en vez de la dependiente que esperabas retomar. Revisa `/aidlc --status` antes de contestar preguntas.

### Margen de contexto al abrir sesiones

Gracias a la separación entre contexto transversal (*steering*) y especificaciones locales, el arranque de cada sesión nueva permanece liviano aunque crezcan los documentos del proyecto. Sin embargo, durante los primeros minutos el agente conductor lee bajo demanda los protocolos de AI-DLC y los artefactos activos de la etapa, generando un pico rápido de ocupación de contexto.

- Utiliza **modelos con ventana superior a 200.000 *tokens* para el agente conductor** en proyectos de varias etapas.
- Revisa la ocupación del contexto en tu *harness* tras reanudar; recuerda que el *prompt caching* sigue ocupando ventana y que `/aidlc-session-cost` reporta actividad del flujo (duración, etapas, sensores), no *tokens* ni créditos.

## 4. Elegir modelo y esfuerzo

Los encargos delegados a agentes desarrolladores y agentes revisores concentran la mayor parte del consumo total en proyectos de varias unidades. Controlar el modelo asignado a subagentes tiene mayor impacto en el presupuesto que ajustar solo el modelo de la sesión principal.

| Tipo de tarea | Elección recomendada |
| --- | --- |
| Requisitos, resolución de contradicciones y diseño entre unidades | Modelo de alta capacidad y esfuerzo suficiente para evaluar dependencias. |
| Conducir una unidad con diseño y plan claros (**agente conductor**) | Modelo equilibrado con **ventana superior a 200.000 *tokens*** para absorber protocolos y especificaciones al reanudar. |
| Programar un paso acotado con archivos y pruebas definidos (**agente desarrollador**) | Modelo económico confiable con herramientas; escalar solo tras diagnosticar fallos. |
| Fallos persistentes o revisión de archivos compartidos | Aumentar capacidad o esfuerzo una vez verificado que la especificación y el alcance son correctos. |

Verifica siempre cómo hereda tu *harness* el modelo de los subagentes nuevos antes de delegar:

| Harness | Comportamiento de herencia | Acción recomendada |
| --- | --- | --- |
| **Kiro CLI** | `/model` cambia solo el chat visible; los subagentes nuevos usan la preferencia guardada. Fijar `--effort` por agente exige declarar también `--model`. | Ejecuta `/model set-current-as-default` o `aidlc config models --session-model <id>`, y comprueba con `aidlc doctor`. |
| **Claude Code / Codex CLI**† | Agente conductor y subagentes heredan la sesión salvo excepciones explícitas. | Verifica con `aidlc config models --show` y ajusta por agente solo cuando necesites diferenciarlo. |
| **IDEs (Kiro IDE, Cursor, Copilot)**† | El selector del IDE suele gobernar sesión y subagentes con reglas propias. | Revisa la configuración del IDE antes de atribuir cambios de modelo a AI-DLC. |

*† Herencia según documentación oficial de AI-DLC v2.11.2; Kiro CLI fue validado empíricamente.*

**Política adaptable para `team.md`:** inicia cada paso acotado con un modelo económico y escala a un modelo equilibrado o de alta capacidad solo tras dos fallos consecutivos cuya causa ya fue diagnosticada (revisando primero contratos y alcance del paso).

## 5. Aprobar y ejecutar la generación de código por pasos

Antes de aprobar `code-generation-plan.md` de una unidad, ábrelo junto con `unit-test-instructions.md` y confirma tres puntos: (1) cada paso especifica archivos, requisitos cubiertos y pruebas automatizadas; (2) cualquier archivo perteneciente a unidades ya aprobadas figura listado explícitamente para anticipar regresión; y (3) ningún paso concentra trabajo excesivo sin verificación intermedia. Si falta algo, elige *Request Changes* antes de aprobar.

```mermaid
flowchart LR
    P["Plan de la unidad<br/>aprobado"] --> N["Ruta nativa"]
    P --> L["Alternativa local<br/>por paso acotado"]
    N --> N1["1 agente desarrollador<br/>recibe el plan completo"]
    N1 --> N2["Ejecuta pasos<br/>secuenciales"]
    N2 --> V["Comprobar casillas,<br/>archivos y pruebas"]
    L --> L1["1 agente desarrollador nuevo<br/>por cada paso pendiente"]
    L1 --> L2["Confirmar resultado<br/>antes del siguiente"]
    L2 --> V
```

*Figura 4. Delegación nativa del plan completo frente a encargos secuenciales de un agente desarrollador nuevo por paso.*

- **Ruta nativa:** el agente conductor envía el plan completo a un agente desarrollador incluyendo el encabezado obligatorio del contrato de pruebas (`aidlc-testing-posture.ts brief`); sin plan aprobado ni contrato, `PreToolUse` aborta la delegación con código `2`.
- **Alternativa acotada por paso:** cuando el *harness* permita controlar despachos individuales y quieras controlar el alcance e inspeccionar cambios paso a paso, registra la regla en `team.md` y pide al agente conductor despachar solo el próximo paso pendiente a un agente desarrollador nuevo, verificando archivos tocados y pruebas antes de lanzar el siguiente. Acotar cada encargo a un paso previene que un único subagente desarrollador acumule cientos de operaciones hasta saturar o auto-compactar su ventana de contexto antes de concluir. Mantén la ruta nativa cuando los pasos estén fuertemente acoplados.
- **Al terminar o interrumpirse:** contrasta las casillas marcadas en el plan contra los archivos reales y `code-summary.md`, y clasifica qué pruebas deben pasar antes del *checkpoint* de la unidad y cuáles pertenecen a integración posterior.

## 6. Atender bloqueos, revisiones y *checkpoints*

Antes de tocar la política de control frente a un error o bloqueo, identifica qué mecanismo lo generó:

| Señal observada | Mecanismo responsable | Acción concreta |
| --- | --- | --- |
| Escritura o delegación abortada (código `2`) antes de programar | `PreToolUse` (`plan-approval-guard`) | Aprueba `code-generation-plan.md` y confirma el contrato de pruebas en la delegación. |
| Edición bloqueada sobre un documento ya revisado | `PreToolUse` (`review-freeze`) | Usa *Request Changes* en la etapa abierta o autoriza el desbloqueo con turno humano explícito (`--message <id>`). |
| Rechazo al aprobar una compuerta o cambiar controles | `UserPromptSubmit` (`human-presence`) | Envía un nuevo mensaje humano claro; nunca reutilices un `Message Id` ya gastado. |
| Verificación sale con código `0`, pero `verified=false` | Comprobación de huella del *checkpoint* (`evidence_unchanged=false`) | Espera a que terminen todos los subagentes paralelos, evita comandos que reformateen archivos y repite una verificación limpia. |
| Agente revisor devuelve `READY` con hallazgos `Major` | Rúbrica de v2.11.2 (admite hasta 2 `Major`) y sensores `advisory` | Lee el informe completo: pide corregir cualquier defecto que afecte requisitos, contratos o pruebas antes de avanzar. |
| Cierre exige aprobación manual aun con autonomía activa | Regla del esqueleto funcional (`human_required=true`) | Verifica la integración mínima de extremo a extremo y aprueba explícitamente. |

### Cerrar la unidad con garantía real

1. **Corrige y prueba en local primero:** registra en `team.md` la práctica de pasar formato, tipado y pruebas unitarias locales antes de lanzar otra ronda de agentes revisores o la verificación formal, evitando repetir ejecuciones costosas por fallos menores.
2. **Define un comando de verificación reproducible y libre de mutaciones** (por ejemplo, `make verificar` con lint, tipado, pruebas, cobertura y análisis estático, sin autoformateadores que alteren archivos durante la verificación).
3. **Ejecuta el *checkpoint* sin subagentes concurrentes:** el motor calcula la huella antes y después del comando autorizado y exige salida `0` junto con huella intacta (`verified=true` y `ready=true`).
4. **Inspecciona siempre los informes de revisión y sensores** antes de aceptar el cierre, aun cuando el veredicto marque `READY`.

## 7. Ejemplo de aplicación: sistema web de solicitudes de servicio

Para ver los seis procedimientos integrados de principio a fin, considera la construcción ilustrativa de una aplicación web donde un solicitante registra solicitudes, un consultor las atiende y un coordinador las asigna y supervisa.

```mermaid
flowchart TB
    subgraph WEB["Interfaz web"]
        W1["Acceso de usuarios"]
        W2["Formulario y listado"]
        W3["Tablero de seguimiento"]
    end
    subgraph API["API y servicios"]
        A1["Autenticación y roles"]
        A2["Gestión de solicitudes"]
        A3["Asignación y estados"]
        A4["Reportes"]
    end
    subgraph BD["Base de datos"]
        B1[("Usuarios")]
        B2[("Solicitudes")]
        B3[("Historial")]
    end
    WEB <--> API
    API <--> BD
```

*Figura 5. Componentes de la aplicación ilustrativa de solicitudes de servicio.*

El proyecto se divide en cinco unidades dependientes en orden creciente: **U1 (Usuarios y acceso)**, **U2 (Solicitudes: formulario, API y datos sobre roles de U1)**, **U3 (Asignación y estados sobre U2)**, **U4 (Tablero e informes sobre U2 y U3)** y **U5 (Integración extremo a extremo y despliegue)**.

### Recorrido paso a paso

1. **Preparación (§1).** Ejecutas `aidlc config` y `aidlc doctor`, confirmas `UserPromptSubmit` y `PreToolUse` en `/aidlc --doctor`, eliges un modelo con ventana `> 200.000` *tokens* para el agente conductor, fijas `relaxed` durante el descubrimiento inicial y escribes en `team.md` la regla de pasar pruebas locales antes de pedir revisiones.
2. **Requisitos y diseño (§2).** Respondes opciones numeradas y condiciones por separado (por ejemplo: «Opción 1: solo el coordinador asigna solicitudes; cualquier otro rol recibe rechazo auditable»), compruebas que los requisitos describen comportamiento sin rutas internas y apruebas contratos y dependencias entre U1 y U5.
3. **Construcción de U1 y cierre (§4–§6).** Revisas `code-generation-plan.md` y `unit-test-instructions.md`, verificas el modelo heredado por el agente desarrollador, apruebas el plan, lees el informe completo del agente revisor (corrigiendo cualquier `Major` real aunque marque `READY`) y cierras el *checkpoint* sin subagentes paralelos (`verified=true`).
4. **Cambio de sesión durante U2 (§3).** En U2 ya terminaron los pasos 1 (modelo de datos) y 2 (API), quedando pendientes el paso 3 (formulario web) y el paso 4 (prueba completa). Como la unidad sigue abierta, ejecutas `/aidlc park`, abres una sesión limpia en el mismo repositorio, confirmas el modelo y ejecutas `/aidlc --resume`. Verificas que el motor propone U2 paso 3, delegas paso 3 y paso 4 comprobando archivos y pruebas tras cada entrega y cierras U2. *(Si U2 ya hubiera cerrado y detectaras un defecto posterior, en vez de anotarlo en auditoría reabrirías U2 con `/aidlc --stage <etapa> --unit u2`.)*
5. **Cambio tardío tras cerrar U2 (§1–§3).** El cliente pide añadir un estado de aprobación con notificación al responsable. Antes de programar: (a) consultas `/aidlc --status` para revisar controles y estimar si conviene reactivar agentes revisores; (b) pides mapear impacto sobre requisitos, API/datos de U2, diseño de U3 y permisos de U1; (c) reabres requisitos con `/aidlc --stage <etapa>`, conservando con *Keep* lo vigente y actualizando con *Modify* los contratos afectados; (d) ejecutas pruebas de regresión sobre U1 y U2; y (e) al terminar, compruebas en `/aidlc --status` qué unidad propone continuar el motor antes de seguir hacia U3 y U5.

### Documentación oficial de referencia (AI-DLC v2.11.2)

Repositorio y *tag* oficial: <https://github.com/awslabs/aidlc-workflows/tree/v2.11.2>

- Arquitectura, *hooks* y motor determinista: [`AGENTS.md`](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/AGENTS.md), [arquitectura](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/reference/01-architecture.md) y [protocolo de etapas](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/reference/04-stage-protocol.md).
- Operación cotidiana: [instalación y modelos](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/guide/18-install-and-lifecycle.md), [sesiones y retornos](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/guide/11-session-management.md), [política de control (*Guard Policy*)](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/guide/13-customization.md#guard-policy) y [reglas persistentes](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/docs/guide/09-rules-and-the-learning-loop.md).
- Protocolos de construcción: [generación de código](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/core/aidlc-common/stages/construction/code-generation.md), [agentes revisores](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/core/aidlc-common/protocols/stage-protocol-reviewer.md) y [*checkpoints*](https://github.com/awslabs/aidlc-workflows/blob/v2.11.2/core/aidlc-common/protocols/stage-protocol-checkpoint.md).

## 8. Hoja de referencia rápida

### Controles deterministas frente a inspección humana obligatoria

| Dimensión | Qué garantiza AI-DLC (determinista) | Qué debes comprobar tú (inspección humana) |
| --- | --- | --- |
| **Aprobaciones y política** | `UserPromptSubmit` exige turno humano real y `Message Id` único; `runtime-integrity` permanece siempre activo. | Leer cada artefacto antes de aprobar, numerar opciones y confirmar que las restricciones quedaron escritas en disco. |
| **Ejecución de plan** | `PreToolUse` (`plan-approval-guard`) bloquea escrituras o delegaciones sin plan aprobado ni contrato de pruebas. | Confirmar pruebas suficientes, archivos compartidos de unidades previas y modelo heredado por el próximo subagente. |
| **Cambios y vigencia** | Huellas SHA-256 detectan modificaciones tras aprobar; `review-freeze` bloquea ediciones tras revisión. | Ejecutar pruebas de regresión al aceptar `CHANGE_ACCEPTED` bajo `relaxed` y evitar autoformateadores de tablas Markdown en v2.11.2. |
| **Calidad y cierre** | El *checkpoint* exige salida `0` y huella sin cambios concurrentes (`verified=true`). | Leer todos los hallazgos `Major` aunque el agente revisor devuelva `READY`, revisar alertas de sensores y comprobar pruebas pendientes. |
| **Sesiones y enrutamiento** | El motor persiste estado en disco y enruta según el grafo de dependencias. | Verificar la unidad propuesta tras `--resume`, reabrir unidades cerradas con `--stage --unit` y usar ventana `> 200.000` *tokens* en el agente conductor. |

### Comandos frecuentes

| Momento del flujo | Kiro CLI / Claude Code† | Codex CLI† | Comprobación clave |
| --- | --- | --- | --- |
| Instalar y diagnosticar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | `aidlc config` · `aidlc doctor` · `$aidlc --doctor` | *Hooks* activos y sin bloqueos de permisos |
| Consultar estado y controles | `/aidlc --status` | `$aidlc --status` | Política de control, agentes revisores y unidad vigente |
| Pausar en compuerta lista | `Approve, stop here` | `Approve, stop here` | Aprobación asentada antes de cerrar la sesión |
| Pausar etapa en curso | `/aidlc park` | `$aidlc park` | Solo en etapas incompletas; abrir sesión nueva luego |
| Reanudar trabajo | `/aidlc --resume` | `$aidlc --resume` | Comprobar unidad, paso y prioridad del motor |
| Reabrir etapa o unidad | `/aidlc --stage <etapa> [--unit <u>]` | `$aidlc --stage <etapa> [--unit <u>]` | `--unit` solo aplica a unidades que ya alcanzaron esa etapa |
| Fijar modelo de subagentes | `/model set-current-as-default` (Kiro CLI) · `aidlc config models --show` | `aidlc config models --show` | Verificar modelo del próximo subagente antes de delegar |

*† Equivalencias según documentación oficial de AI-DLC v2.11.2; Kiro CLI fue validado empíricamente.*
