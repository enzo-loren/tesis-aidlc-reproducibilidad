# Datos y scripts del estudio de caso sobre AI-DLC v2.11.2

Datos anonimizados, libro de códigos, recolector y scripts de cálculo del trabajo de título de **Enzo Francesco Loren Figueroa** (Universidad de La Frontera, diciembre de 2026).

Los scripts en Python 3 recalculan las cifras del Capítulo 4 y del Anexo A desde las 13 tablas TSV, donde ya están codificadas las clasificaciones manuales de M5 y de motivos de revisión.

## Cómo ejecutar

```bash
python3 scripts/verificar_todo.py && python3 -m unittest discover -s scripts/tests -v
```

## Referencias del caso

| Elemento | Referencia |
|---|---|
| AI-DLC | `awslabs/aidlc-workflows` tag `v2.11.2` (`10a9bc9d8`) |
| PR integrada | `awslabs/aidlc-workflows` PR `#3378` (incidencia `#3377`, 5 nov 2026) |
| Harness | Kiro CLI `2.35.1` |
| Modelos | Kiro CLI: Claude Opus 5.5, Sonnet 5.5 y Haiku 5.5. Prototipo AWS (U2): `openai.gpt-oss-20b` en Bedrock |
| Período | 28 oct al 5 nov 2026 (29 sesiones, 203 ejecuciones, 117 subagentes) |
| Versión | `v1.0.0` |

## Contenido

| Ruta | Descripción |
|---|---|
| [`datos/`](datos/) | 13 tablas TSV (`125` campos) y [`MANIFIESTO-SHA256.json`](datos/MANIFIESTO-SHA256.json). |
| [`scripts/verificar_todo.py`](scripts/verificar_todo.py) | Recalcula las cifras del informe desde `datos/`. |
| [`scripts/auditar_sanitizacion.py`](scripts/auditar_sanitizacion.py) | Busca rutas locales, cuentas, correos, llaves o identificadores privados. |
| [`scripts/tests/test_verificar_todo.py`](scripts/tests/test_verificar_todo.py) | Pruebas de cálculo, cruce de IDs entre tablas y compilación del recolector. |
| [`instrumento/`](instrumento/) | Scripts `registrar.py` y `recolectar.py` del recolector propio. |
| [`docs/CODEBOOK.md`](docs/CODEBOOK.md) | Reglas de clasificación de M5 y M6, y definición de `relecturas_5min` en M8. |
| [`docs/DICCIONARIO-CAMPOS.md`](docs/DICCIONARIO-CAMPOS.md) | Tipo, cobertura y origen de los 125 campos. |
| [`docs/MATRIZ-CIFRAS-INFORME.md`](docs/MATRIZ-CIFRAS-INFORME.md) | Relación entre cada cifra del informe, su tabla y su fórmula. |
| [`resultados/resumen_verificado.json`](resultados/resumen_verificado.json) | Salida JSON de `scripts/verificar_todo.py`. |
| [`guia/`](guia/) | Guía inicial de adopción ([`GUIA-ADOPCION.pdf`](guia/GUIA-ADOPCION.pdf), 7 páginas) y fuente LaTeX ([`guia-adopcion.tex`](guia/guia-adopcion.tex)). |

### Tablas en `datos/`

| Archivo | Filas | Contenido |
|---|---:|---|
| `ejecuciones.tsv` | 203 | Ejecuciones (`S01..S29`), episodios, créditos, duración, naturaleza M6 y peticiones al modelo. |
| `subagentes.tsv` | 117 | Subagentes (`SUB001..SUB117`), rol, modelo real, esfuerzo, duración, herramientas, peticiones (`103/117`) y compactación. |
| `subagentes-denegaciones.tsv` | 14 | Comandos denegados a subagentes y motivo. |
| `controles-auditoria.tsv` | 18 | Conteos de eventos M1 a M4 del registro de auditoría. |
| `guardas-regimen.tsv` | 6 | Bloqueos y cesiones por tramo de política y guarda. |
| `compuertas.tsv` | 29 | Decisiones en compuertas (`G01..G29`). |
| `checkpoints-verificacion.tsv` | 23 | Verificaciones de cierre (`CP01..CP23`), salida y causa de rechazo. |
| `revisiones.tsv` | 44 | Informes de revisores (`REV01..REV44`), veredicto y hallazgos. |
| `revisiones-motivos.tsv` | 50 | Motivo de cada invocación de revisor (`44 reviewer`, `6 product`). |
| `continuidad-reanudaciones.tsv` | 13 | Reanudaciones de la Tabla 4.3 (`7` U1/U2, `6` cambio OTLP). |
| `contexto-sesiones.tsv` | 29 | Uso de contexto, archivos del *Intent* y lecturas en los primeros 5 min (`S01..S29`). |
| `contexto-lecturas-5min.tsv` | 4 | Reparto de las 426 lecturas en los primeros 5 min (Tabla A.6, panel B). |
| `ejecuciones-sin-credito.tsv` | 11 | Ejecuciones sin consumo registrado y causa en `kiro.log`. |

## Qué queda privado

Por confidencialidad con Morris & Opazo, quedan fuera del repositorio:

1. Código del prototipo AWS.
2. Transcripciones y logs originales (`messages.jsonl`, `sub-executions/*.jsonl`, `kiro.log`).
3. Instantáneas del espacio de trabajo y respaldo Git.

## Licencia y cita

- `scripts/` e `instrumento/`: MIT.
- `datos/`, `docs/`, `guia/` y `resultados/`: CC BY 4.0.

Ver [`LICENSE`](LICENSE) y [`CITATION.cff`](CITATION.cff).
