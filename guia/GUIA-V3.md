# Guía inicial de adopción y operación cotidiana de AI-DLC

**Morris & Opazo · Primera edición para equipos de desarrollo**

Guía práctica para equipos que conducen proyectos de software con AI-DLC. Reúne los conceptos mínimos para compartir un vocabulario común (**Parte I**) y los procedimientos operativos cotidianos junto con una hoja de referencia rápida (**Parte II**). Para la especificación completa del marco, consulta la [documentación oficial de AI-DLC Workflows](https://github.com/awslabs/aidlc-workflows).

> **Alcance:** los procedimientos, controles y recomendaciones de contexto y modelos de esta guía fueron validados empíricamente sobre **Kiro CLI 2.35.1** con **AI-DLC v2.11.2**; las equivalencias para **Claude Code**, **Codex CLI** e **IDEs** provienen de la documentación oficial. Comprueba siempre los comandos disponibles en tu versión instalada con `aidlc doctor`.

# Parte I. Conceptos base

## Capas de trabajo en SDD

El desarrollo guiado por especificaciones (*Spec-Driven Development*, SDD) evita que el diseño del software quede disperso en mensajes de chat. Separa la información del proyecto en tres capas:

| Capa | Alcance | Contenido | Regla práctica |
| --- | --- | --- | --- |
| **Prompt efímero** | Un turno de chat | Instrucciones conversacionales puntuales | Sirve para consultas rápidas; se pierde al cambiar de sesión y no opera como contrato revisable. |
| **Especificación SDD** | Una funcionalidad o cambio (*Intent* / unidad) | **Qué:** requisitos, casos de fallo y criterios verificables. **Cómo:** diseño, contratos y plan de tareas | Referencia versionada en disco antes de programar; evita mezclar rutas o detalles volátiles en requisitos. |
| **Contexto transversal** | Todo el repositorio o equipo | Convenciones y normas en `org.md`, `team.md` y `project.md` | Rige todas las sesiones y se inyecta al arrancar cada una. |

## Roles, piezas y frontera de control

AI-DLC organiza el trabajo como una fábrica de software guiada por especificaciones: el ***harness*** (Kiro CLI, Claude Code o Codex CLI) ejecuta el flujo, las etapas actúan como estaciones de trabajo y cada artefacto aprobado habilita la etapa siguiente.

**Cuatro roles:**

- **Humano:** fija objetivos, responde compuertas (*gates*), revisa artefactos y aprueba entregas.
- **Agente conductor (`aidlc`):** consulta al motor determinista, redacta especificaciones y delega tareas.
- **Agente desarrollador (`aidlc-developer-agent`):** implementa código y pruebas de un encargo acotado.
- **Agente revisor (`advisory` o `adversarial`):** examina diseño o código y emite observaciones con severidad y veredicto.

**Cinco piezas en disco:** **Space** (reglas transversales del equipo), **Intent** (encargo con estado, grafo y auditoría), **Etapa** (actividad con entradas y salidas), **Unidad (*Unit*)** (incremento con diseño, código y pruebas) y **Paso (*Step*)** (tarea concreta del plan de programación).

A diferencia de flujos basados solo en instrucciones de texto, AI-DLC instala dos ***hooks* deterministas** en el *harness*:

- **`UserPromptSubmit`:** sella cada turno humano real con un identificador único; el agente no puede autoaprobar compuertas ni reutilizar mensajes previos.
- **`PreToolUse`:** intercepta escrituras, comandos y delegaciones antes de ejecutarse y los bloquea (código `2`) si falta aprobar el plan, si un archivo está congelado tras revisión (`review-freeze`) o si se intenta alterar el estado del motor.

```mermaid
flowchart TD
    H["Humano<br/>(decide y aprueba compuertas)"] -->|"Turno humano"| U["Hook UserPromptSubmit<br/>(presencia humana)"]
    U --> C["Agente conductor<br/>(aidlc)"]
    C -->|"Consulta estado y grafo"| M["Motor determinista<br/>(estado, grafo y SHA-256)"]
    C -->|"Escrituras, delegaciones<br/>y cambios de política"| P{"Hook PreToolUse<br/>(plan, freeze, integridad)"}
    P -->|"Bloqueado (código 2)"| C
    P -->|"Permitido"| S["Agente desarrollador<br/>y Agente revisor"]
    S -->|"Código, pruebas e informes"| M
```

*Figura 1. Frontera de control en AI-DLC. Los hooks impiden omitir aprobaciones humanas, programar sin plan autorizado o alterar el estado del motor.*

> **Límite que siempre debes cubrir tú:** los *hooks* aseguran el orden de etapas, las firmas humanas y la estabilidad de huellas SHA-256, pero **no sustituyen tu revisión donde interviene texto probabilístico**: ante respuestas abiertas el agente puede inferir decisiones no pedidas, los sensores informativos no detienen el flujo y un agente revisor puede emitir `READY` aun con hallazgos `Major` activos.

# Parte II. Consulta diaria

## 1. Preparar el proyecto y elegir controles

Antes del primer proyecto —y tras cada actualización del *harness* o de AI-DLC—, valida la instalación desde la raíz del repositorio:

1. Comprueba la versión con `aidlc version`. Si usas la CLI, revisa cambios con `aidlc config --dry-run`, aplica con `aidlc config` y valida con `aidlc doctor`.
2. Abre el *harness* en la raíz del proyecto y ejecuta el diagnóstico en chat:

| Harness | Diagnóstico inicial | Qué comprobar |
| --- | --- | --- |
| **Kiro CLI** | `kiro-cli chat` → `/aidlc --doctor` | Agente `aidlc` activo, *hooks* del motor y modelo de sesión |
| **Claude Code** | Abrir en el proyecto → `/aidlc --doctor` | Comandos, *hooks* (`PreToolUse`, `UserPromptSubmit`) y permisos |
| **Codex CLI** | `codex` → `$aidlc --doctor` | *Hooks* habilitados y carga de `AGENTS.md` / skill |

3. **No ignores advertencias sobre *hooks* ni permisos:** sin `UserPromptSubmit` y `PreToolUse` activos, AI-DLC pierde cumplimiento determinista y el agente puede saltarse reglas.
4. Confirma que el **agente conductor** use un modelo con **ventana superior a 200.000 *tokens*** en proyectos de varias etapas (ver secciones 3 y 4).
5. Inicia el *Intent* (`/aidlc <descripción>` o `$aidlc <descripción>`), revisa el alcance propuesto y registra convenciones de arquitectura y pruebas en `team.md` o `project.md`. Las reglas en Markdown orientan por texto y requieren inspección humana; `Mode: strict` en memoria sí impide rebajar la política de control.

### Política de control y agentes revisores

AI-DLC separa la **política de control** (`strict`, `relaxed` u `off`) de los **agentes revisores** (`none`, `advisory` o `adversarial`). Consulta siempre `/aidlc --status` (o `$aidlc --status`) antes de modificar controles.

| Situación del proyecto | Configuración recomendada |
| --- | --- |
| Requisitos aún en ajuste frecuente | `relaxed` con pruebas de regresión y revisiones selectivas sobre cambios sensibles. |
| Requisitos cerrados o cambios en permisos, seguridad o contratos | `strict` junto con agentes revisores activos sobre módulos críticos. |

- **En `strict`:** cualquier edición en código o documentos ya revisados exige nueva aprobación o revisión.
- **En `relaxed`:** ceden la reaprobación de plan y `review-freeze`; **tú asumes verificar qué archivos cambiaron y correr las pruebas de regresión**.
- **Al activar o reactivar revisores:** el modo rige sobre todo el *Intent*. Encender revisores a mitad del proyecto puede exigir revisar unidades ya cerradas incluso bajo `relaxed`; lista primero las unidades afectadas y estima el costo antes de activarlos.
- Para rebajar una guarda, indícalo en chat: el motor exigirá tu identificador de mensaje vigente y podrás confirmar el cambio con `/aidlc --status`.

## 2. Requisitos, diseño y cambios tardíos

Los documentos aprobados en requisitos y diseño son la orden de trabajo para construir y probar. Ábrelos en disco antes de responder en cada compuerta.

1. **Responde sin ambigüedad.** Ante respuestas abiertas el agente puede inferir decisiones no pedidas o cruzar números de pregunta. Separa opción y condición explícita (ejemplo: *«Opción 2: conservar trazas y reintentar. Condición: mantener la cola de mensajes»*). Las restricciones dichas en chat libre no pasan solas a requisitos ni a `team.md`: comprueba que quedaron escritas en el documento aprobado.
2. **Separa *qué* de *cómo*.** En requisitos pide comportamiento verificable, reglas de negocio y casos de fallo; deja rutas de archivo, clases y detalles volátiles para diseño y planes.
3. **Usa *Request Changes* sin dudar.** Si falta una regla o el agente interpretó mal una condición, devuelve la compuerta con la corrección concreta y vuelve a leer el archivo antes de responder *Approve* (o *Approve, stop here* para pausar).

### Absorber un cambio de requisitos sobre trabajo aprobado

1. Consulta `/aidlc --status` e identifica requisitos afectados, unidades dependientes y archivos compartidos.
2. Pide al agente conductor mapear documentos, contratos y pruebas impactados antes de programar.
3. Reabre la etapa con `/aidlc --stage <etapa>` (para un requisito del producto, reabre requisitos globalmente; para acotar a una unidad que ya alcanzó esa etapa y conserva artefactos, añade `--unit <unidad>`).
4. En cada etapa reabierta, elige *Keep* para documentos vigentes, *Modify* para ajustes puntuales y *Redo* solo para rediseños profundos.
5. Antes de cerrar el cambio, ejecuta pruebas de regresión sobre cualquier unidad previa cuyos archivos compartidos hayan cambiado.

## 3. Cambio de sesión y reanudación

Abrir una sesión limpia al cerrar el diseño de una unidad y antes de iniciar generación de código suele ser el corte más ordenado cuando la programación será extensa, cambias de modelo o el contexto ya está cargado.

```mermaid
flowchart TD
    A["Trabajo actual"] --> B{"¿Documento listo<br/>y aprobación solicitada?"}
    B -->|"Sí"| C["Approve, stop here"]
    B -->|"No"| D["Guardar avances<br/>y ejecutar park"]
    C --> E["Estado persistido:<br/>grafo y auditoría"]
    D --> E
    E --> F["Nueva sesión en<br/>el mismo proyecto"]
    F --> G["Confirmar modelo<br/>y ejecutar resume"]
    G --> H["Comprobar unidad,<br/>paso y prioridad"]
    H --> I["Continuar trabajo"]
```

*Figura 2. Cambio controlado de sesión. La sesión nueva recupera estado y especificaciones desde disco sin arrastrar el historial del chat previo.*

1. **Pausar en punto recuperable:** en una compuerta lista responde *Approve, stop here*. Si interrumpes una etapa abierta, confirma que los archivos y casillas en disco reflejan el avance y ejecuta `/aidlc park` (o `$aidlc park`).
2. **Reanudar:** abre una sesión nueva en el mismo repositorio, confirma modelo y esfuerzo y ejecuta `/aidlc --resume` (o `$aidlc --resume`).
3. **Comprueba la unidad propuesta antes de responder:** el agente conductor obedece al estado persistido del motor, no a promesas del chat anterior. Vigila dos casos frecuentes:
   - **Unidad ya cerrada:** las notas libres en `audit.md` tras `park` no detienen el avance al reanudar; el motor abrirá la unidad siguiente. Para corregir pendientes en una unidad cerrada, reábrela con `/aidlc --stage <etapa> --unit <unidad>`.
   - **Orden entre unidades elegibles:** al cerrar una unidad insertada tarde, el motor puede proponer otra unidad elegible del mismo nivel de dependencia en vez de la que esperabas retomar. Revisa `/aidlc --status` antes de contestar.

**Margen de contexto al abrir sesiones:** el arranque inicial se mantiene liviano aunque crezca el repositorio, pero en los primeros minutos el agente conductor lee protocolos y artefactos bajo demanda, elevando rápido la ocupación. Usa modelos con **ventana superior a 200.000 *tokens* para el agente conductor** y revisa el uso de contexto tras reanudar.

## 4. Modelos y esfuerzo en subagentes

Los subagentes desarrolladores y revisores concentran la mayor parte del gasto en proyectos de varias unidades. Controlar su modelo y esfuerzo impacta más el presupuesto que cambiar solo el modelo del chat principal.

| Tipo de tarea | Elección recomendada |
| --- | --- |
| Requisitos, contradicciones y diseño entre unidades | Modelo de alta capacidad y esfuerzo suficiente para evaluar dependencias. |
| Conducir una unidad con diseño claro (**agente conductor**) | Modelo equilibrado con **ventana > 200.000 *tokens*** para absorber protocolos y especificaciones al reanudar. |
| Programar un paso acotado con archivos y pruebas definidos (**desarrollador**) | Modelo económico confiable con herramientas; escalar solo tras diagnosticar fallos. |
| Fallos persistentes o revisión de archivos compartidos | Subir capacidad o esfuerzo tras comprobar que la especificación y el alcance son correctos. |

Comprueba cómo hereda tu *harness* el modelo de los subagentes antes de delegar:

| Harness | Comportamiento de herencia | Acción recomendada |
| --- | --- | --- |
| **Kiro CLI** | `/model` cambia solo el chat visible; subagentes nuevos usan la preferencia guardada. Fijar `--effort` por agente exige indicar también `--model`. | Ejecuta `/model set-current-as-default` o `aidlc config models --session-model <id>`, y valida con `aidlc doctor`. |
| **Claude Code / Codex CLI** | Conductor y subagentes heredan la sesión salvo excepciones explícitas. | Verifica con `aidlc config models --show` y ajusta por agente solo si necesitas diferenciarlo. |
| **IDEs (Kiro IDE, Cursor, Copilot)** | El selector del IDE suele gobernar sesión y subagentes con reglas propias. | Revisa la configuración del IDE antes de atribuir cambios de modelo a AI-DLC. |

**Regla sugerida para `team.md`:** inicia cada paso acotado con un modelo económico y escala a uno de mayor capacidad solo tras dos fallos consecutivos cuya causa ya fue diagnosticada.

## 5. Aprobar el plan y construir por pasos

Antes de aprobar `code-generation-plan.md`, ábrelo junto con `unit-test-instructions.md` y verifica tres puntos: (1) cada paso indica archivos, requisitos y pruebas automatizadas; (2) cualquier archivo compartido de unidades previas aparece listado explícitamente para anticipar regresión; y (3) ningún paso concentra demasiado trabajo sin verificación intermedia. Si falta algo, usa *Request Changes*.

```mermaid
flowchart LR
    P["Plan de unidad<br/>aprobado"] --> N["Ruta nativa"]
    P --> L["Paso acotado<br/>(regla en team.md)"]
    N --> N1["1 subagente recibe<br/>el plan completo"]
    N1 --> N2["Ejecuta pasos<br/>secuenciales"]
    N2 --> V["Verificar casillas,<br/>archivos y pruebas"]
    L --> L1["1 subagente nuevo<br/>por cada paso"]
    L1 --> L2["Confirmar resultado<br/>antes del siguiente"]
    L2 --> V
```

*Figura 3. Delegación nativa del plan completo frente a encargos secuenciales de un subagente nuevo por paso.*

- **Ruta nativa:** el agente conductor entrega el plan completo a un desarrollador con su contrato de pruebas; sin plan aprobado, `PreToolUse` bloquea la delegación (código `2`). Conviene cuando los pasos están fuertemente acoplados.
- **Paso acotado:** si quieres inspeccionar avances paso a paso, registra la regla en `team.md` y pide despachar solo el próximo paso pendiente a un subagente nuevo. Esto evita que un único desarrollador acumule cientos de operaciones y sature o compacte su ventana de contexto antes de terminar.
- **Al terminar o interrumpirse:** contrasta las casillas del plan contra los archivos reales y `code-summary.md`, y confirma qué pruebas deben pasar antes del *checkpoint*.

## 6. Bloqueos, revisiones y *checkpoints*

Antes de relajar la política de control frente a un bloqueo, identifica su causa:

| Señal observada | Causa probable | Qué hacer |
| --- | --- | --- |
| Escritura o delegación abortada (código `2`) antes de programar | Falta aprobación del plan (`PreToolUse`) | Revisa y aprueba `code-generation-plan.md` en la compuerta correspondiente. |
| Edición bloqueada sobre un artefacto ya revisado | Archivo congelado (`review-freeze`) | Usa *Request Changes* en la etapa abierta o autoriza el desbloqueo con turno humano (`--message <id>`). |
| Rechazo al aprobar compuerta o cambiar controles | Firma de presencia humana (`UserPromptSubmit`) | Envía un nuevo mensaje humano claro; nunca reutilices un `Message Id` ya usado. |
| Verificación sale con código `0`, pero la unidad no queda verificada | Un archivo cambió durante la verificación (huella alterada) | Espera a que terminen los subagentes paralelos, evita comandos que reformateen archivos y repite la verificación limpia. |
| Agente revisor devuelve `READY` con hallazgos `Major` | La rúbrica admite hallazgos mayores sin bloquear el veredicto | Lee el informe completo y pide corregir cualquier defecto real en requisitos, contratos o pruebas antes de avanzar. |

### Checklist de cierre limpio

1. **Prueba en local primero:** registra en `team.md` ejecutar formato, tipado y pruebas unitarias locales antes de pedir otra ronda de revisión o el *checkpoint* formal.
2. **Usa un comando de verificación sin mutaciones:** agrupa lint, tipado, pruebas y análisis estático (por ejemplo, `make verificar`) sin autoformateadores que modifiquen archivos durante la corrida.
3. **Ejecuta el *checkpoint* sin subagentes paralelos** y revisa siempre informes de revisores y alertas de sensores antes de aprobar el cierre, aunque el veredicto indique `READY`.

## 7. Ejemplo completo: sistema web de solicitudes

Para ver los seis procedimientos integrados, considera una aplicación web de solicitudes de servicio dividida en cinco unidades dependientes: **U1** (Acceso y roles) → **U2** (Solicitudes: formulario, API y datos sobre U1) → **U3** (Asignación y estados sobre U2) → **U4** (Tablero e informes sobre U2 y U3) → **U5** (Integración extremo a extremo y despliegue).

```mermaid
flowchart TB
    subgraph WEB["Interfaz web"]
        W1["Acceso y roles"]
        W2["Formulario y listado"]
        W3["Tablero"]
    end
    subgraph API["API y servicios"]
        A1["Autenticación"]
        A2["Solicitudes"]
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

*Figura 4. Componentes de la aplicación ilustrativa de solicitudes de servicio.*

1. **Preparación (§1):** ejecutas `aidlc config` y `aidlc doctor`, verificas *hooks* con `/aidlc --doctor`, eliges un modelo `> 200.000` *tokens* para el conductor, fijas `relaxed` durante el descubrimiento inicial y anotas en `team.md` correr pruebas locales antes de pedir revisiones.
2. **Requisitos y diseño (§2):** respondes numerado separando condiciones (*«Opción 1: solo el coordinador asigna solicitudes; otro rol recibe rechazo auditable»*), compruebas que requisitos describe comportamiento sin rutas internas y apruebas contratos entre U1 y U5.
3. **Construcción y cierre de U1 (§4–§6):** revisas plan y pruebas, confirmas el modelo heredado por el desarrollador, apruebas el plan, lees el informe del revisor completo (corrigiendo cualquier `Major` real aunque diga `READY`) y cierras el *checkpoint* sin subagentes paralelos.
4. **Cambio de sesión durante U2 (§3):** terminados los pasos 1 y 2 y pendientes los pasos 3 y 4, ejecutas `/aidlc park`, abres una sesión nueva, confirmas modelo y ejecutas `/aidlc --resume`. Compruebas que el motor propone U2 paso 3, completas pasos 3 y 4 y cierras U2. *(Si U2 ya hubiera cerrado y apareciera un defecto, la reabrirías con `/aidlc --stage <etapa> --unit u2`.)*
5. **Cambio tardío tras cerrar U2 (§1–§3):** el cliente solicita un estado de aprobación con notificación. Consultas `/aidlc --status`, mapeas impacto sobre U1, U2 y U3, reabres requisitos con `/aidlc --stage <etapa>` (conservando con *Keep* lo vigente y ajustando con *Modify* lo afectado), corres regresión sobre U1 y U2 y verificas con `/aidlc --status` qué unidad propone continuar el motor antes de seguir hacia U3 y U5.

## 8. Referencia rápida

### Qué cubre AI-DLC frente a lo que revisas tú

| Dimensión | Garantía determinista de AI-DLC | Revisión humana obligatoria |
| --- | --- | --- |
| **Aprobaciones y política** | `UserPromptSubmit` exige turno humano real y `Message Id` único; la integridad del motor permanece siempre activa. | Leer cada documento antes de aprobar, responder numerado y confirmar que las condiciones quedaron escritas en disco. |
| **Ejecución de plan** | `PreToolUse` bloquea escrituras o delegaciones sin plan aprobado. | Verificar pruebas suficientes, archivos compartidos de unidades previas y modelo heredado por el próximo subagente. |
| **Cambios y vigencia** | Huellas SHA-256 detectan modificaciones tras aprobar; `review-freeze` bloquea ediciones tras revisión. | Ejecutar pruebas de regresión cuando trabajas en modo `relaxed`. |
| **Calidad y cierre** | El *checkpoint* exige salida `0` y huella sin cambios concurrentes. | Leer todos los hallazgos `Major` aunque el revisor devuelva `READY`, revisar alertas de sensores y comprobar pruebas pendientes. |
| **Sesiones y enrutamiento** | El motor persiste estado en disco y enruta según el grafo de dependencias. | Verificar la unidad propuesta tras `--resume`, reabrir unidades cerradas con `--stage --unit` y usar ventana `> 200.000` *tokens* en el conductor. |

### Comandos diarios por *harness*

| Momento del flujo | Kiro CLI / Claude Code | Codex CLI | Qué comprobar |
| --- | --- | --- | --- |
| Instalar y diagnosticar | `aidlc config` · `aidlc doctor` · `/aidlc --doctor` | `aidlc config` · `aidlc doctor` · `$aidlc --doctor` | *Hooks* activos y sin bloqueos de permisos |
| Consultar estado y controles | `/aidlc --status` | `$aidlc --status` | Política de control, revisores y unidad vigente |
| Pausar en compuerta lista | `Approve, stop here` | `Approve, stop here` | Aprobación asentada antes de cerrar sesión |
| Pausar etapa en curso | `/aidlc park` | `$aidlc park` | Solo en etapas abiertas; abrir sesión nueva luego |
| Reanudar trabajo | `/aidlc --resume` | `$aidlc --resume` | Comprobar unidad, paso y prioridad del motor |
| Reabrir etapa o unidad | `/aidlc --stage <etapa> [--unit <u>]` | `$aidlc --stage <etapa> [--unit <u>]` | `--unit` solo aplica a unidades que ya pasaron esa etapa |
| Fijar modelo de subagentes | `/model set-current-as-default` (Kiro CLI) · `aidlc config models --show` | `aidlc config models --show` | Verificar modelo del próximo subagente antes de delegar |
