#!/usr/bin/env python3
"""Registro de medición no invasivo para hooks de Kiro CLI (observación de 2.º grado).

Contrato, para no alterar el entorno que se mide:
- Solo lee y anota. Nunca escribe dentro del proyecto observado: los datos van al directorio
  externo indicado por MEDICION_DATOS (o ./datos/bronce/<caso>/ relativo a este script).
- Nunca imprime nada por stdout ni stderr. En Kiro CLI, la salida de SessionStart y
  UserPromptSubmit puede inyectarse en el contexto del modelo.
- Siempre termina con código 0, aunque falle. Un hook de medición no puede bloquear ni avisar.
- No guarda el texto de los mensajes humanos: solo su largo en caracteres y si inicia con un
  comando /aidlc (la transcripción queda en el almacenamiento nativo de Kiro CLI, respaldado
  de forma externa por recolectar.py).
- Solo registra eventos cuyo directorio de trabajo está dentro del proyecto observado.
- En session-start y stop lanza recolectar.py en segundo plano, desacoplado del hook, para
  preservar la capa bronce antes de que Kiro CLI rote sus logs o AI-DLC sobrescriba estado.

Uso:
  registrar.py <evento> --caso RUTA
  (o definiendo la variable de entorno MEDICION_CASO=RUTA)

  evento: session-start | prompt | tool | stop
  entrada: carga JSON del hook por stdin
"""
import json
import os
import select
import subprocess
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
STDIN_ESPERA_S = 5  # algunos clientes abren stdin sin cerrarlo inmediatamente


def argumento(nombre: str, defecto=None):
    if nombre in sys.argv:
        i = sys.argv.index(nombre)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return defecto


def resolver_caso():
    ruta = argumento("--caso") or os.environ.get("MEDICION_CASO")
    if not ruta:
        return None
    return Path(ruta)


def resolver_datos(caso: Path) -> Path:
    destino = os.environ.get("MEDICION_DATOS")
    if destino:
        return Path(destino)
    return AQUI / "datos" / "bronce" / caso.resolve().name


def leer_stdin() -> dict:
    try:
        if not select.select([sys.stdin], [], [], STDIN_ESPERA_S)[0]:
            return {}
        texto = sys.stdin.read()
        return json.loads(texto) if texto.strip() else {}
    except Exception:
        return {}


def campo(texto: str, *nombres: str):
    """Valor de la primera línea '**Nombre**: valor' que aparezca, probando cada nombre en orden."""
    for nombre in nombres:
        marca = f"**{nombre}**:"
        for linea in texto.splitlines():
            if marca in linea:
                return linea.split(marca, 1)[1].strip() or None
    return None


def estado_aidlc(caso: Path) -> dict:
    """Etapa activa según aidlc-state.md. Solo lectura."""
    try:
        activo = caso / "aidlc" / "active-space"
        espacio = (activo.read_text(encoding="utf-8").strip() if activo.exists() else "") or "default"
        intents = caso / "aidlc" / "spaces" / espacio / "intents"
        puntero = intents / "active-intent"
        intent = puntero.read_text(encoding="utf-8").strip() if puntero.exists() else None
        if not intent:
            return {"espacio": espacio}
        texto = (intents / intent / "aidlc-state.md").read_text(encoding="utf-8")
        return {
            "espacio": espacio,
            "intent": intent,
            # AI-DLC 2.9.0 usaba "Current Phase"; 2.11.x usa "Lifecycle Phase".
            "fase": campo(texto, "Lifecycle Phase", "Current Phase"),
            "etapa": campo(texto, "Current Stage"),
            "siguiente": campo(texto, "Next Action"),
        }
    except Exception:
        return {}


def commit_actual(caso: Path):
    try:
        head = (caso / ".git" / "HEAD").read_text(encoding="utf-8").strip()
        if head.startswith("ref: "):
            ref = caso / ".git" / head[5:]
            return ref.read_text(encoding="utf-8").strip()[:10] if ref.exists() else None
        return head[:10]
    except Exception:
        return None


def dentro_del_caso(cwd: str, caso: Path) -> bool:
    try:
        return Path(cwd).resolve().is_relative_to(caso.resolve())
    except Exception:
        return False


def lanzar_recolector(caso: Path, datos: Path, motivo: str, sesion) -> None:
    """Copia la capa bronce en segundo plano. El hook no espera y termina de inmediato."""
    try:
        datos.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, str(AQUI / "recolectar.py"), "--caso", str(caso), "--motivo", motivo]
        if sesion:
            cmd += ["--sesion", sesion]
        with open(datos / "recolector.log", "a", encoding="utf-8") as log:
            subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
                start_new_session=True,
                close_fds=True,
            )
    except Exception:
        pass


def main() -> None:
    caso = resolver_caso()
    if caso is None:
        return
    evento = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "desconocido"
    carga = leer_stdin()
    cwd = carga.get("cwd") or os.getcwd()
    if not dentro_del_caso(cwd, caso):
        return
    datos = resolver_datos(caso)
    if datos.resolve().is_relative_to(caso.resolve()):
        return
    sesion = carga.get("session_id") or os.environ.get("KIRO_SESSION_ID")
    fila = {
        "ts": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "evento": evento,
        "evento_kiro": carga.get("hook_event_name"),
        "sesion": sesion,
        "commit": commit_actual(caso),
        **estado_aidlc(caso),
    }
    if evento == "tool":
        fila["herramienta"] = carga.get("tool_name")
    if evento == "prompt":
        texto = carga.get("prompt") or ""
        fila["largo_mensaje"] = len(texto)
        fila["comando_aidlc"] = texto.lstrip().startswith("/aidlc")
    datos.mkdir(parents=True, exist_ok=True)
    with open(datos / "eventos.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    if evento in ("session-start", "stop"):
        lanzar_recolector(caso, datos, evento, sesion)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
