# Instrumento de observación de segundo grado (Kiro CLI + AI-DLC)

Esta carpeta contiene la versión sanitizada y reutilizable de los dos scripts en Python 3 (solo biblioteca estándar) que recolectaron la evidencia primaria del estudio de caso sin interferir en la ejecución del flujo AI-DLC v2.11.2 sobre Kiro CLI 2.35.1.

## Principios de diseño (contrato no invasivo)

1. **Aislamiento de escritura:** el instrumento nunca crea ni modifica archivos dentro del repositorio observado; toda la capa bronce se almacena en `MEDICION_DATOS` (o en `./datos/bronce/<nombre-del-caso>/`).
2. **Silencio en hooks:** `registrar.py` no imprime nada en `stdout` ni `stderr`, evitando inyectar texto en el contexto del agente cuando se dispara en `SessionStart` o `UserPromptSubmit`.
3. **Tolerancia a fallos sin bloqueo:** `registrar.py` captura cualquier excepción y termina siempre con código de salida `0`.
4. **Minimización de datos en eventos:** en `prompt`, el registro de eventos guarda únicamente el largo en caracteres y si el mensaje inicia con `/aidlc`; nunca copia el texto del prompt en `eventos.jsonl`.
5. **Preservación inmutable por contenido:** `recolectar.py` direcciona cada versión de archivo del espacio de trabajo por su huella SHA-256, realiza copias espejo de las sesiones de Kiro CLI (incluyendo `sub-executions/`) y respalda `kiro.log` antes de la rotación nativa.

## Variables de entorno y argumentos

| Parámetro / Variable | Obligatorio | Descripción |
|---|---|---|
| `--caso RUTA` / `MEDICION_CASO` | Sí | Ruta absoluta del repositorio observado. |
| `MEDICION_DATOS` | No | Carpeta externa de destino para la capa bronce (por defecto `./datos/bronce/<caso>/`). |
| `KIRO_HOME` | No | Carpeta de estado de Kiro CLI (por defecto `~/.kiro`). |

## Ejemplo de uso

```bash
export MEDICION_CASO="/ruta/al/proyecto-observado"
export MEDICION_DATOS="/ruta/externa/bronce-caso"

# Invocación desde hooks de Kiro CLI (SessionStart, UserPromptSubmit, PostToolUse, Stop)
python3 instrumento/registrar.py session-start --caso "$MEDICION_CASO" < evento_hook.json

# Recolección manual completa (incluye bundle Git)
python3 instrumento/recolectar.py --caso "$MEDICION_CASO" --motivo manual --completo
```

> **Nota:** `recolectar.py` utiliza bloqueo cooperativo `fcntl.flock` (entornos POSIX/Linux/macOS) para serializar recolecciones concurrentes lanzadas por hooks y tareas periódicas.
