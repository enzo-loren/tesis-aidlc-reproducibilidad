# Instrumento de observación de segundo grado (Kiro CLI + AI-DLC)

Scripts en Python 3 que registran eventos y respaldan sesiones de Kiro CLI (`2.35.1`) sin modificar la ejecución de AI-DLC (`v2.11.2`).

## Contrato no invasivo

- `registrar.py` y `recolectar.py` nunca escriben dentro del repositorio observado; la capa bronce se guarda en `MEDICION_DATOS` o en `./datos/bronce/<caso>/`.
- `registrar.py` no escribe en `stdout` ni `stderr`, para no inyectar texto en el contexto del agente desde `SessionStart` o `UserPromptSubmit`.
- `registrar.py` captura cualquier excepción y termina con código `0`.
- En eventos `prompt`, `registrar.py` guarda solo el largo en caracteres y si el mensaje inicia con `/aidlc`, sin copiar el texto en `eventos.jsonl`.
- `recolectar.py` almacena cada versión de archivo del espacio de trabajo por su huella SHA-256, espeja las sesiones de Kiro CLI (incluido `sub-executions/`) y respalda `kiro.log` antes de la rotación nativa.

## Variables de entorno y argumentos

| Parámetro / Variable | Obligatorio | Descripción |
|---|---|---|
| `--caso RUTA` / `MEDICION_CASO` | Sí | Ruta absoluta del repositorio observado. |
| `MEDICION_DATOS` | No | Carpeta externa para la capa bronce (por defecto `./datos/bronce/<caso>/`). |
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

En POSIX (Linux y macOS), `recolectar.py` usa `fcntl.flock` para serializar ejecuciones concurrentes.
