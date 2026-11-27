#!/usr/bin/env python3
"""Recolector de capa bronce: copia sin modificar el origen todo lo que el caso registra.

Destino: MEDICION_DATOS o ./datos/bronce/<caso>/ (siempre fuera del repositorio observado).

  kiro/sesiones/<hash>/<sess>/...   espejo de las sesiones de Kiro CLI cuyo workspace es el caso
                                    (session.json, messages.jsonl, sub-executions/, tool-outputs/, snapshots/)
  kiro/logs/<dir>/...               espejo de los logs de Kiro que mencionan una sesión del caso
                                    (Kiro conserva solo los últimos ~10 lanzamientos)
  espacio/objetos/<ab>/<sha256>     contenido direccionado por SHA-256 de cada versión de archivo
  espacio/instantaneas.jsonl        una línea por recolección: hora, motivo, sesión, HEAD y cambios
                                    (las del temporizador sin novedades no se anotan)
  git/caso.bundle                   historial completo de Git del caso (con --completo, si cambian refs)
  manifiesto.jsonl                  registro append-only de cada copia o versión nueva con SHA-256
  estado.json                       caché interna (tamaño, mtime y SHA-256 de lo último visto)

Reglas:
- Nunca escribe dentro del proyecto observado ni en $KIRO_HOME (~/.kiro).
- No borra archivos del origen ni de la copia; si un archivo se achica respecto de la copia,
  preserva la versión previa como <nombre>.anterior-<timestamp> antes de actualizar.
- Incluye artefactos que AI-DLC excluye de Git (.aidlc-engine/, .aidlc-sessions/, active-memory/).

Uso:
  recolectar.py --caso RUTA [--motivo TEXTO] [--sesion ID] [--completo]
  (también admite MEDICION_CASO, MEDICION_DATOS y KIRO_HOME por entorno)
"""
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
KIRO = Path(os.environ.get("KIRO_HOME", Path.home() / ".kiro"))
EXCLUIR_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "cdk.out", "dist", "build",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "coverage", ".next", ".turbo", ".cache",
}
EXCLUIR_SUFIJOS = (".pyc", ".pyo", ".lock")
MAX_BYTES = 25 * 1024 * 1024
ESPERA_CANDADO_S = 120


def argumento(nombre: str, defecto=None):
    if nombre in sys.argv:
        i = sys.argv.index(nombre)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return defecto


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


class Recolector:
    def __init__(self, caso: Path, motivo: str, sesion):
        self.caso = caso.resolve()
        self.motivo = motivo
        self.sesion = sesion
        self.destino = Path(os.environ.get("MEDICION_DATOS") or AQUI / "datos" / "bronce" / self.caso.name)
        if self.destino.resolve().is_relative_to(self.caso):
            raise SystemExit("El destino de la capa bronce no puede estar dentro del caso.")
        self.destino.mkdir(parents=True, exist_ok=True)
        self.ruta_estado = self.destino / "estado.json"
        self.estado = json.loads(self.ruta_estado.read_text(encoding="utf-8")) if self.ruta_estado.exists() else {}
        self.estado.setdefault("espacio", {})
        self.estado.setdefault("sesiones", [])
        self.manifiesto = open(self.destino / "manifiesto.jsonl", "a", encoding="utf-8")
        self.ts = ahora()
        self.sello = datetime.now().strftime("%Y%m%dT%H%M%S")
        self.hubo_cambios = False

    def anotar(self, tipo, origen, destino, nbytes, digest=None):
        self.hubo_cambios = True
        self.manifiesto.write(
            json.dumps(
                {
                    "ts": self.ts,
                    "tipo": tipo,
                    "origen": str(origen),
                    "destino": str(destino),
                    "bytes": nbytes,
                    "sha256": digest,
                },
                ensure_ascii=False,
            )
            + "\n"
        )

    def espejo(self, origen: Path, destino: Path, tipo: str) -> None:
        """Copia origen sobre destino si cambió; preserva copia previa si el origen se achicó."""
        try:
            so = origen.stat()
        except FileNotFoundError:
            return
        if destino.exists():
            sd = destino.stat()
            if sd.st_size == so.st_size and int(sd.st_mtime) == int(so.st_mtime):
                return
            if so.st_size < sd.st_size:
                destino.rename(destino.with_name(f"{destino.name}.anterior-{self.sello}"))
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, destino)
        self.anotar(tipo, origen, destino, so.st_size)

    def sesiones_del_caso(self):
        ids = set(self.estado["sesiones"])
        for meta in (KIRO / "sessions").glob("*/sess_*/session.json"):
            try:
                d = json.loads(meta.read_text(encoding="utf-8"))
            except Exception:
                continue
            for p in d.get("workspacePaths") or []:
                try:
                    if Path(p).resolve().is_relative_to(self.caso):
                        ids.add(d["id"])
                        yield meta.parent
                        break
                except Exception:
                    continue
        self.estado["sesiones"] = sorted(ids)

    def copiar_sesiones(self) -> None:
        for carpeta in list(self.sesiones_del_caso()):
            base = self.destino / "kiro" / "sesiones" / carpeta.parent.name / carpeta.name
            for origen in carpeta.rglob("*"):
                if origen.is_file() and not origen.name.endswith(".lock"):
                    self.espejo(origen, base / origen.relative_to(carpeta), "kiro-sesion")

    def copiar_logs(self) -> None:
        # Filtra solo por ID de sesión para no capturar logs de otros workspaces.
        marcas = [i.encode() for i in self.estado["sesiones"]]
        if not marcas:
            return
        for carpeta in sorted((KIRO / "logs").glob("*/")):
            log = carpeta / "kiro.log"
            ya = (self.destino / "kiro" / "logs" / carpeta.name).exists()
            if not ya:
                try:
                    contenido = log.read_bytes() if log.exists() else b""
                except Exception:
                    continue
                if not any(m in contenido for m in marcas):
                    continue
            for origen in carpeta.iterdir():
                if origen.is_file():
                    self.espejo(origen, self.destino / "kiro" / "logs" / carpeta.name / origen.name, "kiro-log")

    def archivos_del_caso(self):
        for raiz, dirs, archivos in os.walk(self.caso):
            dirs[:] = [d for d in dirs if d not in EXCLUIR_DIRS]
            for nombre in archivos:
                if not nombre.endswith(EXCLUIR_SUFIJOS):
                    yield Path(raiz) / nombre

    def instantanea(self) -> None:
        previo = self.estado["espacio"]
        actual, cambios, omitidos = {}, {}, []
        objetos = self.destino / "espacio" / "objetos"
        for ruta in self.archivos_del_caso():
            rel = str(ruta.relative_to(self.caso))
            try:
                st = ruta.stat()
            except FileNotFoundError:
                continue
            if st.st_size > MAX_BYTES:
                omitidos.append(rel)
                continue
            antes = previo.get(rel)
            if antes and antes[0] == st.st_size and antes[1] == st.st_mtime_ns:
                actual[rel] = antes
                continue
            try:
                digest = sha256(ruta)
            except (FileNotFoundError, PermissionError):
                continue
            actual[rel] = [st.st_size, st.st_mtime_ns, digest]
            if not antes or antes[2] != digest:
                cambios[rel] = digest
                obj = objetos / digest[:2] / digest
                if not obj.exists():
                    obj.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(ruta, obj)
                    self.anotar("espacio-objeto", ruta, obj, st.st_size, digest)
        eliminados = sorted(set(previo) - set(actual))
        self.estado["espacio"] = actual
        if self.motivo == "temporizador" and previo and not cambios and not eliminados:
            return
        self.hubo_cambios = True
        fila = {
            "ts": self.ts,
            "motivo": self.motivo,
            "sesion": self.sesion,
            "head": self.git("rev-parse", "HEAD"),
            "primera": not previo,
            "archivos": len(actual),
            "cambios": cambios,
            "eliminados": eliminados,
            "omitidos_por_tamano": omitidos,
        }
        (self.destino / "espacio").mkdir(parents=True, exist_ok=True)
        with open(self.destino / "espacio" / "instantaneas.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")

    def git(self, *args):
        try:
            r = subprocess.run(["git", "-C", str(self.caso), *args], capture_output=True, text=True, timeout=20)
            return r.stdout.strip() or None
        except Exception:
            return None

    def bundle(self) -> None:
        refs = self.git("for-each-ref", "--format=%(refname) %(objectname)")
        if not refs or refs == self.estado.get("bundle_refs"):
            return
        carpeta = self.destino / "git"
        carpeta.mkdir(parents=True, exist_ok=True)
        nuevo, actual = carpeta / "caso.bundle.tmp", carpeta / "caso.bundle"
        r = subprocess.run(
            ["git", "-C", str(self.caso), "bundle", "create", str(nuevo), "--all"],
            capture_output=True,
            text=True,
            timeout=300,
        )
        if r.returncode != 0:
            nuevo.unlink(missing_ok=True)
            return
        if actual.exists():
            actual.replace(carpeta / "caso.bundle.anterior")
        nuevo.replace(actual)
        self.estado["bundle_refs"] = refs
        self.anotar("git-bundle", self.caso, actual, actual.stat().st_size, sha256(actual))

    def correr(self, completo: bool) -> bool:
        """Devuelve True si quedó algún artefacto nuevo en la capa bronce."""
        self.copiar_sesiones()
        self.copiar_logs()
        self.instantanea()
        if completo:
            self.bundle()
        self.ruta_estado.write_text(json.dumps(self.estado), encoding="utf-8")
        self.manifiesto.close()
        return self.hubo_cambios


def main() -> None:
    caso = argumento("--caso") or os.environ.get("MEDICION_CASO")
    if not caso:
        raise SystemExit("Falta --caso RUTA (o la variable de entorno MEDICION_CASO).")
    motivo = argumento("--motivo", "manual")
    destino = Path(os.environ.get("MEDICION_DATOS") or AQUI / "datos" / "bronce" / Path(caso).resolve().name)
    destino.mkdir(parents=True, exist_ok=True)
    with open(destino / ".recolectar.candado", "w", encoding="utf-8") as candado:
        limite = time.time() + ESPERA_CANDADO_S
        while True:
            try:
                fcntl.flock(candado, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() > limite:
                    print(f"{ahora()} recolección omitida: otra seguía corriendo ({motivo})", file=sys.stderr)
                    return
                time.sleep(1)
        inicio = time.time()
        hubo = Recolector(Path(caso), motivo, argumento("--sesion")).correr("--completo" in sys.argv)
        if hubo or motivo != "temporizador":
            print(f"{ahora()} recolección {motivo} lista en {time.time() - inicio:.1f} s", file=sys.stderr)


if __name__ == "__main__":
    main()
