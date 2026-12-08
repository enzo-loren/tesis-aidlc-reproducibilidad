#!/usr/bin/env python3
"""Pruebas unitarias de integridad, reproducibilidad y sanitización del repositorio."""
from __future__ import annotations

import csv
import json
import py_compile
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
DATOS = RAIZ / "datos"
SCRIPTS = RAIZ / "scripts"
INSTRUMENTO = RAIZ / "instrumento"
RESULTADOS = RAIZ / "resultados"


def leer_tsv(nombre: str) -> list[dict[str, str]]:
    with open(DATOS / nombre, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestReproducibilidad(unittest.TestCase):
    def test_verificar_todo_exit_cero_y_resumen(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "verificar_todo.py")],
            cwd=str(RAIZ),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        resumen_path = RESULTADOS / "resumen_verificado.json"
        self.assertTrue(resumen_path.exists())
        resumen = json.loads(resumen_path.read_text(encoding="utf-8"))
        self.assertEqual(resumen["manifiesto"]["archivos_verificados"], 15)
        self.assertEqual(resumen["recursos_m7_m8"]["total_ejecuciones"], 203)
        self.assertEqual(resumen["recursos_m7_m8"]["creditos_totales"], 7080.02)
        self.assertEqual(resumen["recursos_m7_m8"]["horas_totales"], 47.14)
        self.assertEqual(resumen["recursos_m7_m8"]["u1_u2_fallidas"]["horas"], 5.85)
        self.assertEqual(resumen["recursos_m7_m8"]["gestion_proceso_pct"]["u1_u2_cierres_normales_creditos"], 932.81)
        self.assertEqual(resumen["recursos_m7_m8"]["densidad_creditos_por_hora"]["gestion_proceso_cr_h"], 273.98)
        self.assertEqual(resumen["recursos_m7_m8"]["densidad_creditos_por_hora"]["construccion_pruebas_cr_h"], 117.26)
        self.assertEqual(resumen["recursos_m7_m8"]["densidad_creditos_por_hora"]["construccion_otlp_12_turnos_cr_h"], 48.57)
        self.assertEqual(resumen["recursos_m7_m8"]["densidad_creditos_por_hora"]["auxiliar_facturado_31_turnos_cr_h"], 231.42)
        self.assertEqual(resumen["recursos_m7_m8"]["sensibilidad_42_auxiliares_pp"]["cambio_otlp_exacta_pp"], 1.042)
        self.assertEqual(resumen["recursos_m7_m8"]["conductor_fuera_ventanas_delegadas"]["horas_fuera_ventanas"], 10.45)
        self.assertEqual(resumen["recursos_m7_m8"]["conductor_fuera_ventanas_delegadas"]["pct_fuera_ventanas"], 24.3)
        self.assertEqual(resumen["subagentes"]["total_subagentes"], 117)
        self.assertEqual(resumen["subagentes"]["subagentes_unicos_denegados"]["total"], 12)
        self.assertEqual(resumen["subagentes"]["subagentes_unicos_denegados"]["aidlc_engine"], 9)
        self.assertEqual(resumen["subagentes"]["subagentes_unicos_denegados"]["revisores_aidlc_engine"], 7)
        self.assertEqual(resumen["subagentes"]["ventanas_delegacion"]["total_h"], 32.45)
        self.assertEqual(resumen["subagentes"]["ventanas_delegacion"]["mediana_min"], 5.62)
        self.assertEqual(resumen["subagentes"]["herramientas_total"], 7341)
        self.assertEqual(resumen["subagentes"]["llamadas_api_total"], 4057)
        self.assertEqual(resumen["subagentes"]["llamadas_api_por_subagente"]["mediana"], 26)
        self.assertEqual(resumen["subagentes"]["autocompactaciones_subagentes"]["pct_proyectado"], 80.17)
        self.assertEqual(resumen["concordancia_irr"]["n_total"], 56)
        self.assertEqual(resumen["concordancia_irr"]["acuerdos"], 50)
        self.assertEqual(resumen["concordancia_irr"]["acuerdo_pct"], 89.29)
        self.assertEqual(resumen["concordancia_irr"]["cohen_kappa_ponderado"], 0.5807)
        self.assertEqual(resumen["concordancia_irr"]["gwet_ac1_ponderado"], 0.8623)
        self.assertEqual(resumen["concordancia_irr"]["bloques"]["M3"]["gwet_ac1"], 0.8584)
        self.assertEqual(resumen["concordancia_irr"]["bloques"]["M6"]["cohen_kappa"], 0.6883)
        self.assertEqual(resumen["concordancia_irr"]["bloques"]["M7"]["cohen_kappa"], 1.0)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["guardas_regimen"]["activas_strict_bloqueadas"], 36)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["guardas_regimen"]["tramo_intermedio_cesion_pct"], 53.8)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["guardas_regimen"]["relaxed_cesion_pct"], 98.2)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["compuertas_m1"]["inception_central_devolucion_pct"], 50.0)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["compuertas_m1"]["code_generation_request_changes"], 0)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["checkpoints_m2"]["tasa_invalidez_pct"], 65.2)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["checkpoints_m2"]["mutacion_concurrente_ids"], ["CP22"])
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["revisiones_m4"]["hallazgos_total"], 582)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["revisiones_m4"]["hallazgos_activos"], 454)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["revisiones_m4"]["major_activos_total"], 82)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["revisiones_m4"]["ready_major_activos_total"], 60)
        self.assertEqual(resumen["auditoria_m1_m2_m4"]["revisiones_m4"]["ready_con_3_major_activos"], 4)
        self.assertEqual(resumen["contexto_m9"]["parte_b_lecturas_5min"]["archivos_distintos_pares"], 236)
        self.assertEqual(resumen["contexto_m9"]["parte_b_lecturas_5min"]["segmentos_paginados"], 190)
        self.assertEqual(resumen["concordancia_irr"]["subtotal_cualitativo_m3_m6"]["acuerdos"], 34)
        self.assertEqual(resumen["recursos_m7_m8"]["delegacion_focal"]["mediana_creditos_con_subagentes"], 46.79)
        self.assertEqual(resumen["recursos_m7_m8"]["delegacion_focal"]["mediana_creditos_sin_subagentes"], 5.33)
        self.assertEqual(resumen["recursos_m7_m8"]["delegacion_focal"]["cociente_medianas"], 8.8)
        self.assertEqual(resumen["subagentes"]["denegaciones_aidlc_engine_por_rol"], {"reviewer": 7, "composer": 1, "dev": 1})
        self.assertEqual(resumen["fidelidad_y_continuidad_m3_m6"]["fidelidad_m3"]["concordantes_opciones_numeradas"], 34)
        self.assertEqual(resumen["fidelidad_y_continuidad_m3_m6"]["fidelidad_m3"]["concordantes_literales_o_normalizadas"], 11)

    def test_auditar_sanitizacion_exit_cero(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "auditar_sanitizacion.py")],
            cwd=str(RAIZ),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")

    def test_integridad_referencial_entre_tablas(self) -> None:
        ejec = leer_tsv("ejecuciones.tsv")
        subs = leer_tsv("subagentes.tsv")
        dens = leer_tsv("subagentes-denegaciones.tsv")
        m9_ses = leer_tsv("contexto-m9-sesiones.tsv")
        sin_cr = leer_tsv("ejecuciones-sin-credito.tsv")
        rean = leer_tsv("continuidad-m6-reanudaciones.tsv")
        cierres = leer_tsv("continuidad-m6-cierres.tsv")

        ordinales = {int(r["ordinal"]) for r in ejec}
        self.assertEqual(ordinales, set(range(1, 204)))

        sesiones_validas = {r["sesion_idx"] for r in m9_ses}
        self.assertEqual(len(sesiones_validas), 29)
        self.assertTrue({r["sesion_idx"] for r in ejec}.issubset(sesiones_validas))
        self.assertTrue({r["sesion_idx"] for r in rean}.issubset(sesiones_validas))

        sub_ids = {r["sub_idx"] for r in subs}
        self.assertEqual(len(sub_ids), 117)
        for s in subs:
            self.assertIn(int(s["ordinal_padre"]), ordinales)
        for d in dens:
            self.assertIn(d["sub_idx"], sub_ids)
            self.assertIn(int(d["ordinal_padre"]), ordinales)

        # La suma de subagentes por padre en subagentes.tsv coincide fila a fila con ejecuciones.tsv
        conteo_por_padre: dict[int, int] = {}
        for s in subs:
            op = int(s["ordinal_padre"])
            conteo_por_padre[op] = conteo_por_padre.get(op, 0) + 1
        for r in ejec:
            o = int(r["ordinal"])
            self.assertEqual(int(r["n_subagentes"]), conteo_por_padre.get(o, 0), msg=f"Ordinal {o}")

        # Las 11 filas sin crédito coinciden exactamente
        self.assertEqual(
            {int(r["ordinal"]) for r in sin_cr},
            {int(r["ordinal"]) for r in ejec if r["estado_creditos"] != "registrado"},
        )

        # Todos los ordinales de cierre y reanudación existen en ejecuciones.tsv
        for r in rean:
            self.assertIn(int(r["ordinal_inicio"]), ordinales)
        for r in cierres:
            self.assertIn(int(r["ordinal_cierre"]), ordinales)

        # Integridad de la tabla sanitizada de concordancia ciega IRR
        irr = leer_tsv("concordancia-irr.tsv")
        self.assertEqual(len(irr), 56)
        self.assertEqual(len({r["item_id"] for r in irr}), 56)
        self.assertEqual({r["bloque"] for r in irr}, {"M3", "M6", "M7"})

        # Integridad de las 3 tablas nuevas (guardas, compuertas M1, checkpoints M2)
        guardas = leer_tsv("guardas-regimen.tsv")
        self.assertEqual(len(guardas), 6)
        self.assertEqual(len({(r["regimen_cronologico"], r["guarda"]) for r in guardas}), 6)

        compuertas = leer_tsv("compuertas-m1.tsv")
        self.assertEqual(len(compuertas), 29)
        self.assertEqual(len({r["compuerta_idx"] for r in compuertas}), 29)
        self.assertEqual({r["episodio"] for r in compuertas}, {"resto", "U1_U2", "cambio_OTLP"})

        checkpoints = leer_tsv("checkpoints-verificacion.tsv")
        self.assertEqual(len(checkpoints), 23)
        self.assertEqual(len({r["checkpoint_idx"] for r in checkpoints}), 23)
        self.assertEqual({r["unidad"] for r in checkpoints}, {"u1-s0-esqueleto", "u2-s0-fundacion", "u13-s0-otlp"})

        # Total exacto de columnas en las 15 tablas TSV == 130
        tsvs = sorted(DATOS.glob("*.tsv"))
        self.assertEqual(len(tsvs), 15)
        total_cols = sum(len(p.read_text(encoding="utf-8").splitlines()[0].split("\t")) for p in tsvs)
        self.assertEqual(total_cols, 130)

    def test_instrumento_compila_y_sin_caso_fijo(self) -> None:
        for script in ("registrar.py", "recolectar.py"):
            ruta = INSTRUMENTO / script
            self.assertTrue(ruta.exists())
            py_compile.compile(str(ruta), doraise=True)
            contenido = ruta.read_text(encoding="utf-8")
            self.assertNotIn("CASO_POR_DEFECTO", contenido)
            self.assertNotIn("/home/", contenido)

        # registrar.py sin --caso ni MEDICION_CASO debe terminar silenciosamente con 0
        proc = subprocess.run(
            [sys.executable, str(INSTRUMENTO / "registrar.py"), "stop"],
            input="{}",
            capture_output=True,
            text=True,
            env={"PATH": ""},
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(proc.stderr, "")


if __name__ == "__main__":
    unittest.main()
