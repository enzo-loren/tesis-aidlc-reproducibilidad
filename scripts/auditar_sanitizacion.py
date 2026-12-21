#!/usr/bin/env python3
"""Auditoría automática de sanitización del repositorio público de reproducibilidad.

Recorre todos los archivos del repositorio verificando la ausencia absoluta de:
- Rutas locales de usuario (Unix, macOS o Windows).
- Identificadores privados del equipo de trabajo, cuenta AWS o perfil privado (mediante
  huellas SHA-256 para evitar incluir los literales sensibles en el propio auditor).
- Código fuente o rutas del prototipo AWS excluido del paquete público.
- Direcciones de correo electrónico.
- Credenciales, llaves privadas o tokens de acceso.
- Identificadores crudos de sesiones Kiro CLI o archivos de transcripciones crudas (.jsonl).

Usa únicamente la biblioteca estándar de Python 3. Devuelve código 0 solo si no hay fugas.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

IGNORAR_DIRS = {".git", "__pycache__", ".pytest_cache"}
EXTENSIONES_PROHIBIDAS = {".jsonl", ".sqlite", ".sqlite3", ".bundle", ".pem", ".key"}
NOMBRES_PROHIBIDOS = {"modulo-a", "fuentes-privadas", "kiro.log", "messages.jsonl", "session.json"}

# Huellas SHA-256 (minúsculas) de identificadores privados del entorno original (equipo, cuenta AWS,
# carpeta de práctica y perfil AWS), evitando exponer los literales sensibles en el código público.
HUELLAS_PROHIBIDAS = {
    "fdeadda34fb8afc625da2cb2a49c74acc4bbd27154ddf7dd22c8dfe5333609ad": "hostname_privado_prefijo",
    "f89b81dc668d4b62a757ec7a85343b0e82906f9463b53f7e91fc38546f5c9c69": "hostname_privado_sufijo",
    "ded7f5c16abd71d15b720f56b7be9bc64e146d3630e44003c37c233a23aca5d9": "hostname_privado_completo",
    "9ab8693daca2b8de2928beca2a228dfa466a75d75a62dbc99138cab3b17936a4": "id_cuenta_aws_privada",
    "62ef116ff687b44a4222b30e61ec0b3741cdbdbda6bc65c0f90ae96ba0276a6d": "carpeta_practica_privada",
    "74033da514f65a2e440068d095583290c20d72e99df827ff8e5fa40c89286252": "perfil_aws_privado",
}

PATRONES_PROHIBIDOS: list[tuple[str, re.Pattern[str]]] = [
    ("ruta_local_linux", re.compile(r"/home/[A-Za-z0-9_.-]+/")),
    ("ruta_local_macos", re.compile(r"/Users/[A-Za-z0-9_.-]+/")),
    ("ruta_local_windows", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+\\")),
    ("ruta_prototipo_privado", re.compile(r"\bmodulo-a(?:/|\\|\b)", re.IGNORECASE)),
    ("arn_cuenta_aws", re.compile(r"arn:aws:[a-z0-9-]+:[a-z0-9-]*:\d{12}:")),
    ("correo_electronico", re.compile(r"(?<![/\w])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("clave_aws_access", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("token_github", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("token_api_generico", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("llave_privada_pem", re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("secreto_aws_literal", re.compile(r"aws_secret_access_key\s*=", re.IGNORECASE)),
    ("uuid_sesion_cruda", re.compile(r"\bsess_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-", re.IGNORECASE)),
]

TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{4,}")


def auditar(raiz: Path = RAIZ) -> list[str]:
    hallazgos: list[str] = []
    for ruta in sorted(raiz.rglob("*")):
        partes = set(ruta.relative_to(raiz).parts)
        if partes & IGNORAR_DIRS:
            continue
        rel = str(ruta.relative_to(raiz))
        if ruta.name.lower() in NOMBRES_PROHIBIDOS:
            hallazgos.append(f"[nombre_prohibido] {rel}")
        if ruta.is_dir():
            continue
        if ruta.suffix.lower() in EXTENSIONES_PROHIBIDAS:
            hallazgos.append(f"[extension_prohibida] {rel}")
            continue
        try:
            texto = ruta.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # Archivo binario permitido (p. ej. PDF de la guía en guia/)
            continue
        for num_linea, linea in enumerate(texto.splitlines(), 1):
            for nombre_patron, regex in PATRONES_PROHIBIDOS:
                if regex.search(linea):
                    # Permitir en el propio auditor únicamente la declaración de NOMBRES_PROHIBIDOS/PATRONES_PROHIBIDOS
                    if ruta.resolve() == Path(__file__).resolve() and nombre_patron == "ruta_prototipo_privado":
                        continue
                    hallazgos.append(f"[{nombre_patron}] {rel}:{num_linea}")
            for tok in TOKEN_RE.findall(linea):
                digest = hashlib.sha256(tok.lower().encode("utf-8")).hexdigest()
                if digest in HUELLAS_PROHIBIDAS:
                    hallazgos.append(f"[{HUELLAS_PROHIBIDAS[digest]}] {rel}:{num_linea}")
    return hallazgos


def main() -> int:
    hallazgos = auditar(RAIZ)
    if hallazgos:
        print(f"AUDITORÍA DE SANITIZACIÓN FALLIDA: {len(hallazgos)} posible(s) fuga(s) detectada(s):")
        for h in hallazgos:
            print(f"  - {h}")
        return 1
    print("AUDITORÍA DE SANITIZACIÓN: OK (0 fugas detectadas en todo el repositorio)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
