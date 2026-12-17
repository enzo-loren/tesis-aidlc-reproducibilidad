#!/usr/bin/env python3
"""Verificación reproducible integral de las cifras del estudio de caso AI-DLC.

Valida:
1. Integridad criptográfica (SHA-256 y número de filas) de las 14 tablas en datos/ contra
   datos/MANIFIESTO-SHA256.json (130 campos individuales).
2. Recálculo completo de todas las métricas (M1-M8), tablas del informe (4.1, 4.2 y A.1-A.8),
   desglose de M6 por nivel (Intent vs. unidad) y naturaleza (construcción, revisión/QA,
   especificación/diseño, orquestación y auxiliar), catálogo de motivos de las 50
   invocaciones de subagentes revisores (revisiones-motivos.tsv), guardas por régimen cronológico,
   compuertas M1, comprobaciones de checkpoints, desglose por episodio y rol de los 117 subagentes,
   14 denegaciones, 4.057 peticiones al modelo en kiro.log, 1 auto-compactación al 80,17 %, 11 ejecuciones
   sin crédito y prueba de sensibilidad de las 42 ejecuciones auxiliares.
3. Escritura de resultados/resumen_verificado.json con todos los agregados verificados.

Usa únicamente la biblioteca estándar de Python 3. Termina con código 0 solo si todas las
aserciones estrictas se cumplen.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean, median

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
RESULTADOS = RAIZ / "resultados"


def r4(val: Decimal | float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def r3(val: Decimal | float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def r2(val: Decimal | float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r1(val: Decimal | float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def leer_tsv(nombre: str) -> list[dict[str, str]]:
    ruta = DATOS / nombre
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def verificar_manifiesto() -> dict:
    ruta_man = DATOS / "MANIFIESTO-SHA256.json"
    assert ruta_man.exists(), "Falta datos/MANIFIESTO-SHA256.json"
    manifiesto = json.loads(ruta_man.read_text(encoding="utf-8"))
    archivos_esperados = manifiesto["archivos"]
    archivos_en_disco = sorted(p.name for p in DATOS.glob("*.tsv"))
    assert sorted(archivos_esperados.keys()) == archivos_en_disco, (
        f"Desajuste entre MANIFIESTO-SHA256.json y archivos TSV en datos/: "
        f"manifiesto={sorted(archivos_esperados.keys())} disco={archivos_en_disco}"
    )
    verificados = 0
    for nombre, meta in archivos_esperados.items():
        raw = (DATOS / nombre).read_bytes()
        sha_actual = hashlib.sha256(raw).hexdigest()
        filas_actuales = len(raw.decode("utf-8").splitlines()) - 1
        assert sha_actual == meta["sha256"], (
            f"SHA-256 inválido en {nombre}: esperado {meta['sha256']}, actual {sha_actual}"
        )
        assert len(raw) == meta["bytes"], (
            f"Tamaño inválido en {nombre}: esperado {meta['bytes']}, actual {len(raw)}"
        )
        assert filas_actuales == meta["filas"], (
            f"Conteo de filas inválido en {nombre}: esperado {meta['filas']}, actual {filas_actuales}"
        )
        verificados += 1
    return {"archivos_verificados": verificados, "estado": "OK"}


def verificar_ejecuciones_y_recursos(
    ejecuciones: list[dict[str, str]],
    subagentes: list[dict[str, str]],
    sin_credito: list[dict[str, str]],
) -> dict:
    assert len(ejecuciones) == 203, f"Se esperaban 203 ejecuciones, hay {len(ejecuciones)}"
    con_cr = [r for r in ejecuciones if r["estado_creditos"] == "registrado"]
    sin_cr = [r for r in ejecuciones if r["estado_creditos"] != "registrado"]
    assert len(con_cr) == 192
    assert len(sin_cr) == 11
    assert len(sin_credito) == 11
    assert {int(r["ordinal"]) for r in sin_cr} == {int(r["ordinal"]) for r in sin_credito}

    causas_sin_cr = Counter(r["causa_kiro_log"] for r in sin_credito)
    assert causas_sin_cr["ModelThrottleError"] == 7
    assert causas_sin_cr["Abort triggered"] == 4
    assert all(int(r["n_herramientas_conductor"]) == 0 and int(r["n_subagentes"]) == 0 for r in sin_credito)

    def suma_cr(filas: list[dict[str, str]]) -> Decimal:
        return sum((Decimal(r["creditos"]) for r in filas if r["estado_creditos"] == "registrado"), Decimal("0"))

    def suma_h(filas: list[dict[str, str]]) -> Decimal:
        return sum((Decimal(r["elapsed_s"]) for r in filas), Decimal("0")) / Decimal("3600")

    tot_cr = suma_cr(ejecuciones)
    tot_h = suma_h(ejecuciones)
    assert r2(tot_cr) == 7080.02, f"Total créditos esperado 7080.02, obtenido {r2(tot_cr)}"
    assert r2(tot_h) == 47.14, f"Total horas esperado 47.14, obtenido {r2(tot_h)}"

    # Bloques Tabla A.4
    u12 = [r for r in ejecuciones if r["cohorte"] == "U1_U2"]
    otlp = [r for r in ejecuciones if r["cohorte"] == "cambio_OTLP"]
    resto = [r for r in ejecuciones if r["cohorte"] == "resto"]
    assert (len(u12), len(otlp), len(resto)) == (65, 77, 61)
    assert r2(suma_cr(u12)) == 4020.44 and r2(suma_h(u12)) == 19.15
    assert r2(suma_cr(otlp)) == 1821.05 and r2(suma_h(otlp)) == 23.80
    assert r2(suma_cr(resto)) == 1238.52 and r2(suma_h(resto)) == 4.19

    prep = [r for r in otlp if r["bloque_cambio"] == "preparacion_revision"]
    impl = [r for r in otlp if r["bloque_cambio"] == "implementacion_pruebas"]
    ret = [r for r in otlp if r["bloque_cambio"] == "retorno_u3"]
    assert (len(prep), len(impl), len(ret)) == (59, 15, 3)
    assert r2(suma_cr(prep)) == 657.63 and r2(suma_h(prep)) == 2.64
    assert r2(suma_cr(impl)) == 1138.39 and r2(suma_h(impl)) == 21.08
    assert r2(suma_cr(ret)) == 25.04 and r2(suma_h(ret)) == 0.08

    # Porcentajes asimetría OTLP (§5.1.4)
    assert r1(Decimal(len(prep)) / Decimal(len(otlp)) * 100) == 76.6
    assert r1(suma_cr(prep) / suma_cr(otlp) * 100) == 36.1
    assert r1(suma_h(prep) / suma_h(otlp) * 100) == 11.1
    assert r1(suma_cr(impl) / suma_cr(otlp) * 100) == 62.5
    assert r1(suma_h(impl) / suma_h(otlp) * 100) == 88.6

    # Finalidad global M6 (agregada: construcción vs. actividades fuera de construcción vs. auxiliar)
    prod = [r for r in ejecuciones if r["finalidad"] == "construccion_pruebas"]
    proc = [r for r in ejecuciones if r["finalidad"] == "gestion_proceso"]
    aux = [r for r in ejecuciones if r["finalidad"] == "auxiliar_sin_herramientas"]
    assert (len(prod), len(proc), len(aux)) == (36, 125, 42)
    assert r1(suma_cr(prod) / tot_cr * 100) == 60.4
    assert r1(suma_cr(proc) / tot_cr * 100) == 38.8
    assert r1(suma_cr(aux) / tot_cr * 100) == 0.8
    assert r2(suma_cr(prod)) == 4276.43
    assert r2(suma_cr(proc)) == 2746.46
    assert r2(suma_cr(aux)) == 57.12

    # Desglose de M6 por naturaleza (5 categorías) y nivel (Intent vs. Unidad vs. Transversal)
    nat_esperado = {
        "construccion_pruebas": (36, 4276.43, 60.4, 36.91),
        "revision_qa": (32, 1564.73, 22.1, 5.97),
        "especificacion_diseno": (37, 705.63, 10.0, 1.90),
        "orquestacion_motor": (56, 476.11, 6.7, 2.09),
        "auxiliar_sin_herramientas": (42, 57.12, 0.8, 0.27),
    }
    naturaleza_global = {}
    for nat, (n_esp, cr_esp, pct_esp, h_esp) in nat_esperado.items():
        filas_nat = [r for r in ejecuciones if r["naturaleza"] == nat]
        assert len(filas_nat) == n_esp, f"naturaleza {nat}: esperado {n_esp}, actual {len(filas_nat)}"
        assert r2(suma_cr(filas_nat)) == cr_esp, f"naturaleza {nat} cr: esperado {cr_esp}, actual {r2(suma_cr(filas_nat))}"
        assert r1(suma_cr(filas_nat) / tot_cr * 100) == pct_esp
        assert r2(suma_h(filas_nat)) == h_esp
        naturaleza_global[nat] = {
            "n": len(filas_nat),
            "creditos": cr_esp,
            "pct": pct_esp,
            "horas": h_esp,
        }

    niv_esperado = {
        "intent": (45, 980.96, 13.9, 2.95),
        "unidad": (152, 6079.41, 85.9, 44.10),
        "transversal": (6, 19.64, 0.3, 0.09),
    }
    nivel_global = {}
    for niv, (n_esp, cr_esp, pct_esp, h_esp) in niv_esperado.items():
        filas_niv = [r for r in ejecuciones if r["nivel_alcance"] == niv]
        assert len(filas_niv) == n_esp
        assert r2(suma_cr(filas_niv)) == cr_esp
        assert r1(suma_cr(filas_niv) / tot_cr * 100) == pct_esp
        assert r2(suma_h(filas_niv)) == h_esp
        por_nat_niv = {}
        for nat in nat_esperado:
            fn = [r for r in filas_niv if r["naturaleza"] == nat]
            por_nat_niv[nat] = {
                "n": len(fn),
                "creditos": r2(suma_cr(fn)),
                "pct": r1(suma_cr(fn) / suma_cr(filas_niv) * 100),
            }
        nivel_global[niv] = {
            "n": len(filas_niv),
            "creditos": cr_esp,
            "pct_total": pct_esp,
            "horas": h_esp,
            "por_naturaleza": por_nat_niv,
        }

    # Sub-bloques de alcance clave (Intent inicial vs. Revalidacion global OTLP vs. Friccion U1/U2 vs. U13)
    intent_ini = [r for r in ejecuciones if r["bloque_alcance"] == "intent_inception_inicial"]
    intent_otlp = [r for r in ejecuciones if r["bloque_alcance"] == "intent_revalidacion_otlp"]
    otlp_fric = [r for r in ejecuciones if r["bloque_alcance"] == "unidad_friccion_u1_u2_prep_u13"]
    u12_con_intent = intent_ini + u12
    assert (len(intent_ini), r2(suma_cr(intent_ini)), r2(suma_h(intent_ini))) == (26, 585.90, 1.88)
    assert (len(intent_otlp), r2(suma_cr(intent_otlp)), r2(suma_h(intent_otlp))) == (19, 395.06, 1.07)
    assert (len(otlp_fric), r2(suma_cr(otlp_fric)), r2(suma_h(otlp_fric))) == (40, 262.57, 1.57)
    assert (len(u12_con_intent), r2(suma_cr(u12_con_intent)), r2(suma_h(u12_con_intent))) == (91, 4606.35, 21.03)
    assert r2(suma_cr([r for r in u12_con_intent if r["naturaleza"] == "orquestacion_motor"])) == 195.58
    assert r1(suma_cr([r for r in u12_con_intent if r["naturaleza"] == "orquestacion_motor"]) / suma_cr(u12_con_intent) * 100) == 4.2
    assert r2(suma_cr([r for r in otlp if r["naturaleza"] == "orquestacion_motor"])) == 255.67
    assert r1(suma_cr([r for r in otlp if r["naturaleza"] == "orquestacion_motor"]) / suma_cr(otlp) * 100) == 14.0
    assert r2(suma_cr([r for r in otlp_fric if r["naturaleza"] == "orquestacion_motor"])) == 197.16
    assert r1(suma_cr([r for r in otlp_fric if r["naturaleza"] == "orquestacion_motor"]) / suma_cr(otlp_fric) * 100) == 75.1

    # Desglose exacto de las 42 auxiliares
    por_sub = defaultdict(list)
    for r in aux:
        por_sub[r["subtipo_auxiliar"]].append(r)
    assert len(por_sub["consulta_deliberacion"]) == 23
    assert len(por_sub["configuracion_modelos_team"]) == 6
    assert len(por_sub["operacion_git"]) == 2
    assert len(por_sub["sin_partida_error_o_cancelacion"]) == 11
    assert {int(r["ordinal"]) for r in por_sub["configuracion_modelos_team"]} == {76, 80, 81, 120, 165, 166}
    assert {int(r["ordinal"]) for r in por_sub["operacion_git"]} == {87, 92}
    assert {int(r["ordinal"]) for r in por_sub["sin_partida_error_o_cancelacion"]} == {
        43, 108, 109, 110, 111, 121, 138, 144, 158, 159, 160
    }
    cr_cons = suma_cr(por_sub["consulta_deliberacion"])
    cr_cfg = suma_cr(por_sub["configuracion_modelos_team"])
    cr_git = suma_cr(por_sub["operacion_git"])
    cr_sinp = suma_cr(por_sub["sin_partida_error_o_cancelacion"])
    assert r2(cr_cons + cr_cfg + cr_git + cr_sinp) == 57.12
    assert r2(cr_cons) == 42.53
    assert r2(cr_cfg) == 12.66
    assert r2(cr_git) == 1.93
    assert cr_sinp == Decimal("0")

    # U1/U2 cierres normales, errores y canceladas + gestión del proceso por cohorte
    u12_norm = [r for r in u12 if r["motivo_cierre"] == "end_turn"]
    u12_err = [r for r in u12 if r["motivo_cierre"] == "error"]
    u12_can = [r for r in u12 if r["motivo_cierre"] == "cancelled"]
    assert (len(u12_norm), len(u12_err), len(u12_can)) == (59, 2, 4)
    assert r2(suma_cr(u12_err)) == 1282.53
    assert r2(suma_h(u12_err)) == 5.85, f"Horas fallidas U1/U2 esperadas 5.85, obtenidas {r2(suma_h(u12_err))}"
    assert r2(suma_cr(u12_can)) == 1.88
    assert r2(suma_cr(u12_norm)) == 2736.03

    u12_proc_cr = suma_cr([r for r in u12 if r["finalidad"] == "gestion_proceso"])
    u12_norm_proc_cr = suma_cr([r for r in u12_norm if r["finalidad"] == "gestion_proceso"])
    otlp_proc_cr = suma_cr([r for r in otlp if r["finalidad"] == "gestion_proceso"])
    resto_proc_cr = suma_cr([r for r in resto if r["finalidad"] == "gestion_proceso"])
    assert r2(u12_proc_cr) == 933.96
    assert r2(u12_norm_proc_cr) == 932.81
    assert r1(u12_proc_cr / suma_cr(u12) * 100) == 23.2
    assert r1(u12_norm_proc_cr / suma_cr(u12_norm) * 100) == 34.1
    assert r2(otlp_proc_cr) == 798.16
    assert r1(otlp_proc_cr / suma_cr(otlp) * 100) == 43.8
    assert r1(resto_proc_cr / suma_cr(resto) * 100) == 81.9

    # Densidad de créditos por hora-reloj en turnos facturados (estado_creditos == registrado)
    prod_reg = [r for r in prod if r["estado_creditos"] == "registrado"]
    proc_reg = [r for r in proc if r["estado_creditos"] == "registrado"]
    aux_reg = [r for r in aux if r["estado_creditos"] == "registrado"]
    otlp_prod_reg = [r for r in otlp if r["finalidad"] == "construccion_pruebas" and r["estado_creditos"] == "registrado"]
    dens_prod = r2(suma_cr(prod_reg) / suma_h(prod_reg))
    dens_proc = r2(suma_cr(proc_reg) / suma_h(proc_reg))
    dens_aux = r2(suma_cr(aux_reg) / suma_h(aux_reg))
    dens_otlp_prod = r2(suma_cr(otlp_prod_reg) / suma_h(otlp_prod_reg))
    ratio_dens_proc_prod = r2((suma_cr(proc_reg) / suma_h(proc_reg)) / (suma_cr(prod_reg) / suma_h(prod_reg)))
    assert len(otlp_prod_reg) == 12
    assert (dens_proc, dens_prod, ratio_dens_proc_prod) == (275.72, 115.86, 2.38)
    assert (dens_otlp_prod, dens_aux) == (48.57, 231.42)

    # Tiempo del conductor fuera de ventanas de subagentes (68 turnos delegados, 0/68 solapamientos)
    turnos_del = [r for r in ejecuciones if int(r["n_subagentes"]) > 0]
    assert len(turnos_del) == 68
    vent_por_ord: dict[int, Decimal] = defaultdict(Decimal)
    for s in subagentes:
        vent_por_ord[int(s["ordinal_padre"])] += Decimal(s["ventana_s"])
    el_del_s = sum((Decimal(r["elapsed_s"]) for r in turnos_del), Decimal("0"))
    vent_tot_s = sum((Decimal(s["ventana_s"]) for s in subagentes), Decimal("0"))
    fuera_vent_h = r2((el_del_s - vent_tot_s) / Decimal("3600"))
    fuera_vent_pct = r1((Decimal("1") - vent_tot_s / el_del_s) * Decimal("100"))
    fuera_vent_med_pct = r1(
        median([float((Decimal("1") - vent_por_ord[int(r["ordinal"])] / Decimal(r["elapsed_s"])) * 100) for r in turnos_del])
    )
    assert (r2(el_del_s / Decimal("3600")), fuera_vent_h, fuera_vent_pct, fuera_vent_med_pct) == (42.90, 10.45, 24.3, 50.1)

    # Prueba de sensibilidad de las 42 ejecuciones auxiliares (cota máxima si 100% fueran proceso)
    u12_norm_aux_cr = suma_cr([r for r in u12_norm if r["finalidad"] == "auxiliar_sin_herramientas"])
    otlp_aux_cr = suma_cr([r for r in otlp if r["finalidad"] == "auxiliar_sin_herramientas"])
    sens_global_pp = r1(suma_cr(aux) / tot_cr * 100)
    sens_u12_norm_pp = r1(u12_norm_aux_cr / suma_cr(u12_norm) * 100)
    sens_otlp_pp = r1(otlp_aux_cr / suma_cr(otlp) * 100)
    sens_otlp_exacta_pp = r3(otlp_aux_cr / suma_cr(otlp) * 100)
    assert sens_global_pp == 0.8, f"Sensibilidad global esperada 0.8 pp, obtenida {sens_global_pp}"
    assert sens_u12_norm_pp == 0.5, f"Sensibilidad U1/U2 normales esperada 0.5 pp, obtenida {sens_u12_norm_pp}"
    assert sens_otlp_pp == 1.0, f"Sensibilidad OTLP esperada 1.0 pp, obtenida {sens_otlp_pp}"
    assert sens_otlp_exacta_pp == 1.042, f"Sensibilidad OTLP exacta esperada 1.042 pp, obtenida {sens_otlp_exacta_pp}"

    # Peso de delegación en episodios focales y solo-revisores
    focal = u12 + otlp
    focal_con_cr = [r for r in focal if r["estado_creditos"] == "registrado"]
    focal_del = [r for r in focal if int(r["n_subagentes"]) > 0]
    focal_nodel_cr = [r for r in focal_con_cr if int(r["n_subagentes"]) == 0]
    assert len(focal) == 142 and len(focal_con_cr) == 136 and len(focal_del) == 45 and len(focal_nodel_cr) == 91
    assert r1(Decimal(len(focal_del)) / Decimal(len(focal)) * 100) == 31.7
    assert r2(suma_cr(focal_del)) == 4950.05 and r2(suma_cr(focal)) == 5841.50
    assert r1(suma_cr(focal_del) / suma_cr(focal) * 100) == 84.7
    focal_del_vals = [float(r["creditos"]) for r in focal_del]
    focal_nodel_vals = [float(r["creditos"]) for r in focal_nodel_cr]
    med_del = r2(median(focal_del_vals))
    mean_del = r2(mean(focal_del_vals))
    med_nodel = r2(median(focal_nodel_vals))
    mean_nodel = r2(mean(focal_nodel_vals))
    ratio_med_del = r1(median(focal_del_vals) / median(focal_nodel_vals))
    assert (med_del, mean_del) == (46.79, 110.00)
    assert (med_nodel, mean_nodel) == (5.33, 9.80)
    assert ratio_med_del == 8.8

    roles_por_padre: dict[int, set[str]] = defaultdict(set)
    for s in subagentes:
        roles_por_padre[int(s["ordinal_padre"])].add(s["rol"])
    solo_rev = [r for r in ejecuciones if roles_por_padre.get(int(r["ordinal"])) == {"reviewer"}]
    assert len(solo_rev) == 31
    assert r2(suma_cr(solo_rev)) == 1652.16
    assert r1(suma_cr(solo_rev) / tot_cr * 100) == 23.3

    herramientas_padre = sum(int(r["n_herramientas_conductor"]) for r in ejecuciones)
    assert herramientas_padre == 3597

    api_conductor_u12 = sum(int(r["peticiones_modelo_conductor"]) for r in u12)
    api_conductor_otlp = sum(int(r["peticiones_modelo_conductor"]) for r in otlp)
    assert api_conductor_u12 == 778
    assert api_conductor_otlp == 715

    return {
        "total_ejecuciones": len(ejecuciones),
        "ejecuciones_con_credito": len(con_cr),
        "ejecuciones_sin_credito": len(sin_cr),
        "causas_sin_credito": dict(causas_sin_cr),
        "creditos_totales": r2(tot_cr),
        "horas_totales": r2(tot_h),
        "u1_u2_fallidas": {"ejecuciones": len(u12_err), "creditos": r2(suma_cr(u12_err)), "horas": r2(suma_h(u12_err))},
        "bloques_tabla_a4": {
            "U1_U2": {"ejecuciones": len(u12), "creditos": r2(suma_cr(u12)), "horas": r2(suma_h(u12))},
            "cambio_OTLP_total": {"ejecuciones": len(otlp), "creditos": r2(suma_cr(otlp)), "horas": r2(suma_h(otlp))},
            "cambio_OTLP_preparacion_revision": {"ejecuciones": len(prep), "creditos": r2(suma_cr(prep)), "horas": r2(suma_h(prep))},
            "cambio_OTLP_implementacion_pruebas": {"ejecuciones": len(impl), "creditos": r2(suma_cr(impl)), "horas": r2(suma_h(impl))},
            "cambio_OTLP_retorno_u3": {"ejecuciones": len(ret), "creditos": r2(suma_cr(ret)), "horas": r2(suma_h(ret))},
            "resto": {"ejecuciones": len(resto), "creditos": r2(suma_cr(resto)), "horas": r2(suma_h(resto))},
        },
        "finalidad_global": {
            "construccion_pruebas": {"n": len(prod), "creditos": r2(suma_cr(prod)), "pct": r1(suma_cr(prod) / tot_cr * 100)},
            "gestion_proceso": {"n": len(proc), "creditos": r2(suma_cr(proc)), "pct": r1(suma_cr(proc) / tot_cr * 100)},
            "auxiliar_sin_herramientas": {"n": len(aux), "creditos": r2(suma_cr(aux)), "pct": r1(suma_cr(aux) / tot_cr * 100)},
        },
        "naturaleza_global": naturaleza_global,
        "nivel_alcance_global": nivel_global,
        "bloques_alcance_clave": {
            "intent_inception_inicial": {"n": len(intent_ini), "creditos": r2(suma_cr(intent_ini)), "horas": r2(suma_h(intent_ini))},
            "intent_revalidacion_otlp": {"n": len(intent_otlp), "creditos": r2(suma_cr(intent_otlp)), "horas": r2(suma_h(intent_otlp))},
            "unidad_friccion_u1_u2_prep_u13": {"n": len(otlp_fric), "creditos": r2(suma_cr(otlp_fric)), "horas": r2(suma_h(otlp_fric))},
            "entrega_inicial_con_intent": {"n": len(u12_con_intent), "creditos": r2(suma_cr(u12_con_intent)), "horas": r2(suma_h(u12_con_intent))},
        },
        "desglose_42_auxiliares": {
            "consulta_deliberacion": {"n": len(por_sub["consulta_deliberacion"]), "creditos": r2(cr_cons)},
            "configuracion_modelos_team": {"n": len(por_sub["configuracion_modelos_team"]), "creditos": r2(cr_cfg)},
            "operacion_git": {"n": len(por_sub["operacion_git"]), "creditos": r2(cr_git)},
            "sin_partida_error_o_cancelacion": {"n": len(por_sub["sin_partida_error_o_cancelacion"]), "creditos": 0.0},
        },
        "sensibilidad_42_auxiliares_pp": {
            "global_pp": sens_global_pp,
            "u1_u2_cierres_normales_pp": sens_u12_norm_pp,
            "cambio_otlp_pp": sens_otlp_pp,
            "cambio_otlp_exacta_pp": sens_otlp_exacta_pp,
        },
        "densidad_creditos_por_hora": {
            "gestion_proceso_cr_h": dens_proc,
            "construccion_pruebas_cr_h": dens_prod,
            "razon_gestion_sobre_construccion": ratio_dens_proc_prod,
            "construccion_otlp_12_turnos_cr_h": dens_otlp_prod,
            "auxiliar_facturado_31_turnos_cr_h": dens_aux,
        },
        "conductor_fuera_ventanas_delegadas": {
            "turnos_delegados": len(turnos_del),
            "horas_turnos_delegados": r2(el_del_s / Decimal("3600")),
            "horas_fuera_ventanas": fuera_vent_h,
            "pct_fuera_ventanas": fuera_vent_pct,
            "mediana_pct_por_turno": fuera_vent_med_pct,
        },
        "gestion_proceso_pct": {
            "u1_u2_bruto": r1(u12_proc_cr / suma_cr(u12) * 100),
            "u1_u2_cierres_normales": r1(u12_norm_proc_cr / suma_cr(u12_norm) * 100),
            "u1_u2_cierres_normales_creditos": r2(u12_norm_proc_cr),
            "cambio_otlp": r1(otlp_proc_cr / suma_cr(otlp) * 100),
            "resto": r1(resto_proc_cr / suma_cr(resto) * 100),
        },
        "delegacion_focal": {
            "ejecuciones_focales": len(focal),
            "ejecuciones_focales_con_credito": len(focal_con_cr),
            "con_subagentes": len(focal_del),
            "sin_subagentes_con_credito": len(focal_nodel_cr),
            "pct_ejecuciones": r1(Decimal(len(focal_del)) / Decimal(len(focal)) * 100),
            "creditos_focales": r2(suma_cr(focal)),
            "creditos_con_subagentes": r2(suma_cr(focal_del)),
            "pct_creditos": r1(suma_cr(focal_del) / suma_cr(focal) * 100),
            "mediana_creditos_con_subagentes": med_del,
            "media_creditos_con_subagentes": mean_del,
            "mediana_creditos_sin_subagentes": med_nodel,
            "media_creditos_sin_subagentes": mean_nodel,
            "cociente_medianas": ratio_med_del,
        },
        "solo_revisores": {
            "ejecuciones": len(solo_rev),
            "creditos": r2(suma_cr(solo_rev)),
            "pct_total": r1(suma_cr(solo_rev) / tot_cr * 100),
        },
        "herramientas_conductor": herramientas_padre,
        "peticiones_modelo_conductor_focal": {"U1_U2": api_conductor_u12, "cambio_OTLP": api_conductor_otlp},
    }


def verificar_subagentes(
    subagentes: list[dict[str, str]],
    denegaciones: list[dict[str, str]],
    ejecuciones: list[dict[str, str]],
) -> dict:
    assert len(subagentes) == 117, f"Se esperaban 117 subagentes, hay {len(subagentes)}"
    assert sum(int(r["n_subagentes"]) for r in ejecuciones) == 117

    modelos_total = Counter(r["modelo_real"] for r in subagentes)
    assert modelos_total == Counter({"claude-opus-5.5": 65, "claude-haiku-5.5": 29, "claude-sonnet-5.5": 23})

    modelos_por_cohorte = defaultdict(Counter)
    for r in subagentes:
        modelos_por_cohorte[r["cohorte"]][r["modelo_real"]] += 1

    assert sum(modelos_por_cohorte["U1_U2"].values()) == 44
    assert modelos_por_cohorte["U1_U2"] == Counter({"claude-opus-5.5": 33, "claude-sonnet-5.5": 8, "claude-haiku-5.5": 3})
    assert sum(modelos_por_cohorte["cambio_OTLP"].values()) == 48
    assert modelos_por_cohorte["cambio_OTLP"] == Counter({"claude-haiku-5.5": 22, "claude-sonnet-5.5": 14, "claude-opus-5.5": 12})
    assert sum(modelos_por_cohorte["resto"].values()) == 25
    assert modelos_por_cohorte["resto"] == Counter({"claude-opus-5.5": 20, "claude-haiku-5.5": 4, "claude-sonnet-5.5": 1})

    estados = Counter(r["estado"] for r in subagentes)
    assert estados == Counter({"success": 111, "error": 6})

    h_tot = sum(int(r["herramientas_total"]) for r in subagentes)
    h_apr = sum(int(r["herramientas_aprobadas"]) for r in subagentes)
    h_com = sum(int(r["herramientas_completadas"]) for r in subagentes)
    h_fal = sum(int(r["herramientas_fallidas"]) for r in subagentes)
    h_den = sum(int(r["herramientas_denegadas"]) for r in subagentes)
    h_aidlc_den = sum(int(r["denegadas_aidlc_engine"]) for r in subagentes)
    assert h_tot == 7341 and h_apr == 5059 and h_com == 2140 and h_fal == 128 and h_den == 14
    assert h_apr + h_com + h_fal + h_den == h_tot
    assert h_aidlc_den == 9
    assert len(denegaciones) == 14

    cats_den = Counter(r["categoria_denegacion"] for r in denegaciones)
    assert cats_den == Counter({
        "regla_perfil_subagente_aidlc_engine": 9,
        "advertencia_proceso_segundo_plano": 3,
        "error_parseo_shell": 2,
    })
    den_engine_por_rol = Counter(
        r["rol"] for r in denegaciones if r["categoria_denegacion"] == "regla_perfil_subagente_aidlc_engine"
    )
    assert den_engine_por_rol == Counter({"reviewer": 7, "composer": 1, "dev": 1})
    sub_unicos_denegados_total = {r["sub_idx"] for r in denegaciones}
    sub_unicos_denegados_engine = {
        r["sub_idx"] for r in denegaciones if r["categoria_denegacion"] == "regla_perfil_subagente_aidlc_engine"
    }
    rev_unicos_denegados_engine = {
        r["sub_idx"]
        for r in denegaciones
        if r["categoria_denegacion"] == "regla_perfil_subagente_aidlc_engine" and r["rol"] == "reviewer"
    }
    assert len(sub_unicos_denegados_total) == 12
    assert len(sub_unicos_denegados_engine) == 9
    assert len(rev_unicos_denegados_engine) == 7
    assert r1(Decimal(len(sub_unicos_denegados_total)) / Decimal(len(subagentes)) * 100) == 10.3
    assert r1(Decimal(len(sub_unicos_denegados_engine)) / Decimal(len(subagentes)) * 100) == 7.7
    assert r1(Decimal(len(rev_unicos_denegados_engine)) / Decimal(44) * 100) == 15.9

    h_por_coh = Counter()
    for r in subagentes:
        h_por_coh[r["cohorte"]] += int(r["herramientas_total"])
    assert h_por_coh == Counter({"U1_U2": 3857, "cambio_OTLP": 2685, "resto": 799})

    con_log = [r for r in subagentes if r["peticiones_modelo_kiro_log"] != "na"]
    assert len(con_log) == 103
    api_tot = sum(int(r["peticiones_modelo_kiro_log"]) for r in con_log)
    assert api_tot == 4057
    api_por_coh = Counter()
    for r in con_log:
        api_por_coh[r["cohorte"]] += int(r["peticiones_modelo_kiro_log"])
    assert api_por_coh == Counter({"U1_U2": 2011, "cambio_OTLP": 1815, "resto": 231})

    api_u12_cond = sum(int(r["peticiones_modelo_conductor"]) for r in ejecuciones if r["cohorte"] == "U1_U2")
    api_otlp_cond = sum(int(r["peticiones_modelo_conductor"]) for r in ejecuciones if r["cohorte"] == "cambio_OTLP")
    pct_api_sub_u12 = r1(Decimal(api_por_coh["U1_U2"]) / Decimal(api_por_coh["U1_U2"] + api_u12_cond) * 100)
    pct_api_sub_otlp = r1(Decimal(api_por_coh["cambio_OTLP"]) / Decimal(api_por_coh["cambio_OTLP"] + api_otlp_cond) * 100)
    assert pct_api_sub_u12 == 72.1
    assert pct_api_sub_otlp == 71.7

    payloads = [int(r["payload_pico_chars"]) for r in con_log]
    assert int(median(payloads)) == 532603
    assert max(payloads) == 2244959

    api_por_sub = [int(r["peticiones_modelo_kiro_log"]) for r in con_log]
    assert int(median(api_por_sub)) == 26
    assert min(api_por_sub) == 1 and max(api_por_sub) == 292

    # Esfuerzo en episodios focales (nota de Tabla A.5)
    esfuerzo_por_coh = defaultdict(Counter)
    for r in subagentes:
        esfuerzo_por_coh[r["cohorte"]][r["effort_level"]] += 1
    assert esfuerzo_por_coh["U1_U2"] == Counter({"high": 36, "medium": 5, "low": 3})
    assert esfuerzo_por_coh["cambio_OTLP"] == Counter({"medium": 27, "high": 20, "low": 1})

    # Ventanas de delegación globales y por episodio (Tabla A.5 Parte A)
    ventanas_todas = [Decimal(r["ventana_s"]) for r in subagentes]
    vent_tot_h = r2(sum(ventanas_todas) / Decimal("3600"))
    vent_med_min = r2(Decimal(str(median([float(x) for x in ventanas_todas]))) / Decimal("60"))
    assert vent_tot_h == 32.45 and vent_med_min == 5.62

    vent_coh_esperadas = {"U1_U2": (12.15, 6.46), "cambio_OTLP": (18.67, 11.22), "resto": (1.63, 3.70)}
    ventanas_por_cohorte = {}
    for coh, (h_esp, m_esp) in vent_coh_esperadas.items():
        vs = [Decimal(r["ventana_s"]) for r in subagentes if r["cohorte"] == coh]
        vh = r2(sum(vs) / Decimal("3600"))
        vm = r2(Decimal(str(median([float(x) for x in vs]))) / Decimal("60"))
        assert (vh, vm) == (h_esp, m_esp), f"Ventana {coh}: esperado {(h_esp, m_esp)}, obtenido {(vh, vm)}"
        ventanas_por_cohorte[coh] = {"horas": vh, "mediana_min": vm}

    # Desglose por rol (Tabla A.5 Parte B)
    roles_esperados = {
        "dev": (63, {"claude-opus-5.5": 21, "claude-sonnet-5.5": 15, "claude-haiku-5.5": 27}, 5810, 3327, 29.19, 15.90),
        "reviewer": (44, {"claude-opus-5.5": 35, "claude-sonnet-5.5": 8, "claude-haiku-5.5": 1}, 1310, 691, 2.82, 3.68),
        "product": (6, {"claude-opus-5.5": 6}, 126, 16, 0.19, 1.67),
        "composer": (3, {"claude-opus-5.5": 3}, 71, 7, 0.14, 1.93),
        "architect": (1, {"claude-haiku-5.5": 1}, 24, 16, 0.11, 6.58),
    }
    por_rol = {}
    for rol, (n_esp, mod_esp, herr_esp, api_esp, vh_esp, vm_esp) in roles_esperados.items():
        filas_rol = [r for r in subagentes if r["rol"] == rol]
        assert len(filas_rol) == n_esp
        assert Counter(r["modelo_real"] for r in filas_rol) == Counter(mod_esp)
        assert sum(int(r["herramientas_total"]) for r in filas_rol) == herr_esp
        assert sum(int(r["peticiones_modelo_kiro_log"]) for r in filas_rol if r["peticiones_modelo_kiro_log"] != "na") == api_esp
        vs = [Decimal(r["ventana_s"]) for r in filas_rol]
        vh = r2(sum(vs) / Decimal("3600"))
        vm = r2(Decimal(str(median([float(x) for x in vs]))) / Decimal("60"))
        assert (vh, vm) == (vh_esp, vm_esp), f"Rol {rol}: esperado {(vh_esp, vm_esp)}, obtenido {(vh, vm)}"
        por_rol[rol] = {
            "subagentes": n_esp,
            "modelos": dict(mod_esp),
            "herramientas": herr_esp,
            "peticiones_modelo": api_esp,
            "ventana_h": vh,
            "mediana_min": vm,
        }

    compactaciones = [r for r in subagentes if r["autocompactacion"] == "si"]
    assert len(compactaciones) == 1
    assert int(compactaciones[0]["ordinal_padre"]) == 65
    assert float(compactaciones[0]["compactacion_pct_proyectado"]) == 80.17

    return {
        "total_subagentes": len(subagentes),
        "estados": dict(estados),
        "modelos_total": dict(modelos_total),
        "modelos_por_cohorte": {k: dict(v) for k, v in modelos_por_cohorte.items()},
        "esfuerzo_focal": {
            "U1_U2": dict(esfuerzo_por_coh["U1_U2"]),
            "cambio_OTLP": dict(esfuerzo_por_coh["cambio_OTLP"]),
        },
        "ventanas_delegacion": {
            "total_h": vent_tot_h,
            "mediana_min": vent_med_min,
            "por_cohorte": ventanas_por_cohorte,
        },
        "tabla_a5_por_rol": por_rol,
        "herramientas_total": h_tot,
        "herramientas_totales_con_conductor": h_tot + sum(int(r["n_herramientas_conductor"]) for r in ejecuciones),
        "herramientas_por_cohorte": dict(h_por_coh),
        "herramientas_estados": {
            "approved": h_apr,
            "completed": h_com,
            "failed": h_fal,
            "denied": h_den,
        },
        "denegaciones_por_categoria": dict(cats_den),
        "denegaciones_aidlc_engine_por_rol": dict(den_engine_por_rol),
        "subagentes_unicos_denegados": {
            "total": len(sub_unicos_denegados_total),
            "pct_total": r1(Decimal(len(sub_unicos_denegados_total)) / Decimal(len(subagentes)) * 100),
            "aidlc_engine": len(sub_unicos_denegados_engine),
            "pct_aidlc_engine": r1(Decimal(len(sub_unicos_denegados_engine)) / Decimal(len(subagentes)) * 100),
            "revisores_aidlc_engine": len(rev_unicos_denegados_engine),
            "pct_revisores_aidlc_engine": r1(Decimal(len(rev_unicos_denegados_engine)) / Decimal(44) * 100),
        },
        "kiro_log_cobertura": len(con_log),
        "peticiones_modelo_total": api_tot,
        "peticiones_modelo_por_subagente": {"mediana": int(median(api_por_sub)), "minimo": min(api_por_sub), "maximo": max(api_por_sub)},
        "peticiones_modelo_por_cohorte": dict(api_por_coh),
        "pct_peticiones_modelo_subagentes_focal": {"U1_U2": pct_api_sub_u12, "cambio_OTLP": pct_api_sub_otlp},
        "payload_pico_chars": {"mediana": int(median(payloads)), "maximo": max(payloads)},
        "autocompactaciones_subagentes": {
            "total": len(compactaciones),
            "ordinal_padre": int(compactaciones[0]["ordinal_padre"]),
            "pct_proyectado": float(compactaciones[0]["compactacion_pct_proyectado"]),
        },
    }


def verificar_auditoria_y_revisiones(
    controles: list[dict[str, str]],
    revisiones: list[dict[str, str]],
    guardas: list[dict[str, str]],
    compuertas: list[dict[str, str]],
    checkpoints: list[dict[str, str]],
) -> dict:
    por_grupo = Counter()
    por_sub = {}
    for r in controles:
        n = int(r["registros"])
        por_grupo[r["grupo_tabla_a2"]] += n
        por_sub[r["subcategoria"]] = n

    assert por_grupo["bloqueos_plan_aprobado"] == 9
    assert por_sub["escrituras_bloqueadas"] == 3 and por_sub["delegaciones_bloqueadas"] == 6
    assert por_grupo["bloqueos_review_freeze"] == 29
    assert por_grupo["aprobaciones_compuertas"] == 18
    assert por_grupo["devoluciones_compuertas"] == 11
    assert (por_sub["request_changes_humanos"], por_sub["redo_u1"], por_sub["salto_u3"]) == (8, 2, 1)
    assert por_grupo["guardas_cedidas"] == 118
    assert (
        por_sub["strict_post_guard_disabled_review_freeze"],
        por_sub["politica_relaxed_review_freeze"],
        por_sub["politica_relaxed_plan_approval"],
    ) == (7, 65, 46)
    assert por_grupo["cambios_aceptados_relaxed"] == 4
    assert por_grupo["sensores_advisory"] == 269
    assert (por_sub["sensores_aprobados"], por_sub["alertas_trazabilidad"], por_sub["alertas_fuentes"]) == (260, 8, 1)
    assert por_grupo["informes_revisores"] == 44
    assert (por_sub["veredicto_ready"], por_sub["veredicto_not_ready"]) == (38, 6)
    assert por_grupo["invalidaciones_otlp"] == 23
    assert por_grupo["reactivaciones_flujo"] == 13

    # Guardas por régimen cronológico (guardas-regimen.tsv, 6 filas)
    assert len(guardas) == 6
    bloq_tot = sum(int(r["bloqueados"]) for r in guardas)
    ced_tot = sum(int(r["cedidos"]) for r in guardas)
    disp_tot = sum(int(r["disparos_total"]) for r in guardas)
    assert (bloq_tot, ced_tot, disp_tot) == (38, 118, 156)
    assert bloq_tot == por_grupo["bloqueos_plan_aprobado"] + por_grupo["bloqueos_review_freeze"]
    assert ced_tot == por_grupo["guardas_cedidas"]
    for r in guardas:
        b, c, d = int(r["bloqueados"]), int(r["cedidos"]), int(r["disparos_total"])
        assert b + c == d
        assert r2(Decimal(c) / Decimal(d) * 100) == float(r["tasa_cesion_pct"])
    g_map = {(r["regimen_cronologico"], r["guarda"]): (int(r["bloqueados"]), int(r["cedidos"])) for r in guardas}
    assert g_map[("strict_integro", "plan-approval")] == (1, 0)
    assert g_map[("strict_integro", "review-freeze")] == (29, 0)
    assert g_map[("strict_post_guard_disabled", "plan-approval")] == (6, 0)
    assert g_map[("strict_post_guard_disabled", "review-freeze")] == (0, 7)
    assert g_map[("relaxed", "plan-approval")] == (2, 46)
    assert g_map[("relaxed", "review-freeze")] == (0, 65)
    activas_strict_bloq = 1 + 29 + 6
    activas_strict_ced = 0
    interm_ced, interm_tot = 7, 13
    rel_ced, rel_tot = 111, 113
    assert activas_strict_bloq == 36 and activas_strict_ced == 0
    assert r1(Decimal(interm_ced) / Decimal(interm_tot) * 100) == 53.8
    assert r1(Decimal(rel_ced) / Decimal(rel_tot) * 100) == 98.2
    assert r1(Decimal(ced_tot) / Decimal(disp_tot) * 100) == 75.6

    # Compuertas M1 (compuertas.tsv, 29 filas)
    assert len(compuertas) == 29
    td_cnt = Counter(r["tipo_decision"] for r in compuertas)
    assert td_cnt == Counter({
        "aprobada_humana": 14,
        "aprobada_autonoma": 4,
        "request_changes": 8,
        "reopen_redo": 2,
        "reopen_jump": 1,
    })
    assert td_cnt["aprobada_humana"] + td_cnt["aprobada_autonoma"] == por_grupo["aprobaciones_compuertas"]
    assert td_cnt["request_changes"] + td_cnt["reopen_redo"] + td_cnt["reopen_jump"] == por_grupo["devoluciones_compuertas"]
    inc_central = [r for r in compuertas if r["fase_grupo"] == "inception_central"]
    inc_rc = [r for r in inc_central if r["tipo_decision"] == "request_changes"]
    assert len(inc_central) == 16 and len(inc_rc) == 8
    assert r1(Decimal(len(inc_rc)) / Decimal(len(inc_central)) * 100) == 50.0
    codegen_humanas = [
        r for r in compuertas
        if r["etapa"] == "code-generation" and r["tipo_decision"] in {"aprobada_humana", "request_changes"}
    ]
    codegen_rc = [r for r in codegen_humanas if r["tipo_decision"] == "request_changes"]
    assert len(codegen_humanas) == 4 and len(codegen_rc) == 0

    # Comprobaciones de checkpoints (checkpoints-verificacion.tsv, 23 filas)
    assert len(checkpoints) == 23
    cp_unidades = Counter(r["unidad"] for r in checkpoints)
    cp_exits = Counter(int(r["exit_code"]) for r in checkpoints)
    cp_ev = Counter(r["evidence_unchanged"] for r in checkpoints)
    cp_ver = Counter(r["verified"] for r in checkpoints)
    cp_causa = Counter(r["causa_invalidez"] for r in checkpoints)
    assert cp_unidades == Counter({"u1-s0-esqueleto": 16, "u2-s0-fundacion": 3, "u13-s0-otlp": 4})
    assert cp_exits == Counter({0: 9, 1: 2, 2: 12})
    assert cp_ev == Counter({"si": 18, "no": 1, "no_capturado_json": 4})
    assert cp_ver == Counter({"si": 8, "no": 15})
    assert cp_causa == Counter({"verificado": 8, "fallo_comando": 14, "mutacion_concurrente": 1})
    cp_mut = [r["checkpoint_idx"] for r in checkpoints if r["causa_invalidez"] == "mutacion_concurrente"]
    assert cp_mut == ["CP22"]
    tasa_invalidez_cp = r1(Decimal(cp_ver["no"]) / Decimal(len(checkpoints)) * 100)
    assert tasa_invalidez_cp == 65.2

    assert len(revisiones) == 44
    hallazgos_tot = sum(int(r["hallazgos_total"]) for r in revisiones)
    hallazgos_act = sum(int(r["activos"]) for r in revisiones)
    major_tot = sum(int(r["major"]) for r in revisiones)
    major_act_tot = sum(int(r["major_activos"]) for r in revisiones)
    assert hallazgos_tot == 582 and hallazgos_act == 454
    assert major_tot == 125 and major_act_tot == 82
    assert r1(Decimal(hallazgos_act) / Decimal(hallazgos_tot) * 100) == 78.0
    assert r1(Decimal(major_act_tot) / Decimal(major_tot) * 100) == 65.6
    ready = [r for r in revisiones if r["veredicto"] == "READY"]
    not_ready = [r for r in revisiones if r["veredicto"] == "NOT-READY"]
    assert len(ready) == 38 and len(not_ready) == 6
    ready_con_major = sum(1 for r in ready if int(r["major"]) > 0)
    ready_con_major_act = sum(1 for r in ready if int(r["major_activos"]) > 0)
    ready_major_act_sum = sum(int(r["major_activos"]) for r in ready)
    ready_con_3_major_act = [r["revision_idx"] for r in ready if int(r["major_activos"]) == 3]
    not_ready_major_act = Counter(int(r["major_activos"]) for r in not_ready)
    assert ready_con_major == 34
    assert ready_con_major_act == 30
    assert ready_major_act_sum == 60
    assert ready_con_3_major_act == ["REV22", "REV38", "REV40", "REV42"]
    assert not_ready_major_act == Counter({4: 4, 3: 2})
    assert r1(Decimal(ready_con_major_act) / Decimal(len(ready)) * 100) == 78.9
    assert r1(Decimal(len(ready_con_3_major_act)) / Decimal(len(ready)) * 100) == 10.5

    return {
        "tabla_a4": dict(por_grupo),
        "guardas_regimen": {
            "bloqueados_total": bloq_tot,
            "cedidos_total": ced_tot,
            "disparos_total": disp_tot,
            "tasa_cesion_global_pct": r1(Decimal(ced_tot) / Decimal(disp_tot) * 100),
            "activas_strict_bloqueadas": activas_strict_bloq,
            "tramo_intermedio_cesion_pct": r1(Decimal(interm_ced) / Decimal(interm_tot) * 100),
            "relaxed_cesion_pct": r1(Decimal(rel_ced) / Decimal(rel_tot) * 100),
        },
        "compuertas_m1": {
            "total": len(compuertas),
            "por_tipo_decision": dict(td_cnt),
            "inception_central_humanas": len(inc_central),
            "inception_central_request_changes": len(inc_rc),
            "inception_central_devolucion_pct": r1(Decimal(len(inc_rc)) / Decimal(len(inc_central)) * 100),
            "code_generation_humanas": len(codegen_humanas),
            "code_generation_request_changes": len(codegen_rc),
        },
        "checkpoints_m2": {
            "total": len(checkpoints),
            "por_unidad": dict(cp_unidades),
            "por_exit_code": {str(k): v for k, v in sorted(cp_exits.items())},
            "evidence_unchanged": dict(cp_ev),
            "verified": dict(cp_ver),
            "causa_invalidez": dict(cp_causa),
            "tasa_invalidez_pct": tasa_invalidez_cp,
            "mutacion_concurrente_ids": cp_mut,
        },
        "revisiones_m3": {
            "total": len(revisiones),
            "hallazgos_total": hallazgos_tot,
            "hallazgos_activos": hallazgos_act,
            "hallazgos_activos_pct": r1(Decimal(hallazgos_act) / Decimal(hallazgos_tot) * 100),
            "major_total": major_tot,
            "major_activos_total": major_act_tot,
            "major_activos_pct": r1(Decimal(major_act_tot) / Decimal(major_tot) * 100),
            "READY": len(ready),
            "NOT_READY": len(not_ready),
            "ready_con_major": ready_con_major,
            "ready_con_major_activos": ready_con_major_act,
            "ready_con_major_activos_pct": r1(Decimal(ready_con_major_act) / Decimal(len(ready)) * 100),
            "ready_major_activos_total": ready_major_act_sum,
            "ready_con_3_major_activos": len(ready_con_3_major_act),
            "ready_con_3_major_activos_pct": r1(Decimal(len(ready_con_3_major_act)) / Decimal(len(ready)) * 100),
            "ready_con_3_major_activos_ids": ready_con_3_major_act,
            "not_ready_con_3_major_activos": not_ready_major_act[3],
            "not_ready_con_4_major_activos": not_ready_major_act[4],
        },
    }


def verificar_continuidad_m5(
    reanudaciones: list[dict[str, str]],
    cierres: list[dict[str, str]],
) -> dict:
    # M5 reanudaciones
    assert len(reanudaciones) == 13
    r_u12 = [r for r in reanudaciones if r["episodio"] == "U1_U2"]
    r_otlp = [r for r in reanudaciones if r["episodio"] == "cambio_OTLP"]
    assert len(r_u12) == 7 and len(r_otlp) == 6
    assert Counter(r["categoria_reanudacion"] for r in r_u12) == Counter({
        "etapa_y_unidad_esperadas": 4,
        "sin_respuesta": 1,
        "desvio_u2_a_u3_tras_park": 1,
        "inicio_de_otra_unidad": 1,
    })
    assert Counter(r["categoria_reanudacion"] for r in r_otlp) == Counter({
        "etapa_diseno_esperada": 3,
        "paso_exacto_codigo": 2,
        "desvio_u13_a_u9_redirigido_u3": 1,
    })
    assert sum(1 for r in reanudaciones if r["situacion_esperada"] == "si") == 9

    # M5 cierres
    c_u12 = [r for r in cierres if r["episodio"] == "U1_U2"]
    c_otlp = [r for r in cierres if r["episodio"] == "cambio_OTLP"]
    assert len(c_u12) == 47 and len(c_otlp) == 64
    cnt_u12 = Counter(r["categoria_continuacion"] for r in c_u12)
    cnt_otlp = Counter(r["categoria_continuacion"] for r in c_otlp)
    assert cnt_u12 == Counter({"avance_directo": 39, "consulta": 5, "pausa": 2, "cancelacion_error": 1})
    assert cnt_otlp == Counter({
        "avance_directo": 39, "redireccion_unidad": 2, "consulta": 16,
        "ajuste": 3, "pausa": 2, "cancelacion_error": 2,
    })
    assert r1(Decimal(39) / Decimal(47) * 100) == 83.0
    assert r1(Decimal(39) / Decimal(64) * 100) == 60.9
    assert r1(Decimal(16) / Decimal(64) * 100) == 25.0

    return {
        "continuidad_m5_reanudaciones": {
            "total": len(reanudaciones),
            "situados_correctamente": 9,
            "U1_U2": dict(Counter(r["categoria_reanudacion"] for r in r_u12)),
            "cambio_OTLP": dict(Counter(r["categoria_reanudacion"] for r in r_otlp)),
        },
        "continuidad_m5_cierres": {
            "U1_U2": dict(cnt_u12, total=47, pct_avance_directo=83.0),
            "cambio_OTLP": dict(cnt_otlp, total=64, pct_avance_directo=60.9),
        },
    }


def verificar_contexto_m8(
    sesiones: list[dict[str, str]],
    lecturas_cat: list[dict[str, str]],
) -> dict:
    assert len(sesiones) == 29
    assert sum(int(r["n_turnos"]) for r in sesiones) == 203

    comp = [r for r in sesiones if r["primera_lectura_pct"] != "na"]
    assert len(comp) == 27
    assert sum(1 for r in comp if r["primera_antes_herramientas"] == "si") == 26

    p1 = [float(r["primera_lectura_pct"]) for r in comp]
    p5 = [float(r["lectura_5min_pct"]) for r in comp]
    pc = [float(r["cierre_pct"]) for r in comp]
    assert (r1(mean(p1)), r1(min(p1)), r1(max(p1))) == (7.3, 6.8, 7.6)
    assert (r1(mean(p5)), r1(min(p5)), r1(max(p5))) == (16.0, 7.3, 36.9)
    assert (r1(mean(pc)), r1(min(pc)), r1(max(pc))) == (40.7, 7.5, 79.6)

    ge20 = [x for x in p5 if x >= 20.0]
    assert len(ge20) == 8
    assert (r2(min(ge20)), r2(max(ge20))) == (21.15, 36.94)

    act5 = [float(r["lectura_5min_pct"]) for r in comp if r["activa_al_min5"] == "si"]
    assert len(act5) == 10
    assert (r2(median(act5)), r2(mean(act5))) == (21.39, 23.41)

    # Parte B: llamadas de lectura en los primeros 5 min (236 pares archivo-sesión + 190 segmentos paginados)
    ses_con_lect = [r for r in sesiones if int(r["lecturas_5min"]) > 0]
    assert len(ses_con_lect) == 18
    assert sum(int(r["lecturas_5min"]) for r in sesiones) == 426
    assert sum(int(r["archivos_distintos_5min"]) for r in sesiones) == 236
    assert sum(int(r["relecturas_5min"]) for r in sesiones) == 190
    assert 236 + 190 == 426
    assert sum(int(r["lecturas"]) for r in lecturas_cat) == 426
    tot_bytes = sum(int(r["bytes_total"]) for r in lecturas_cat)
    assert r2(Decimal(tot_bytes) / Decimal("1000000")) == 4.40

    by_cat = {r["categoria"]: r for r in lecturas_cat}
    assert int(by_cat["protocolos_y_etapas_aidlc"]["lecturas"]) == 193 and r2(Decimal(by_cat["protocolos_y_etapas_aidlc"]["mb_decimal"])) == 2.44
    assert int(by_cat["artefactos_inception"]["lecturas"]) == 99 and r2(Decimal(by_cat["artefactos_inception"]["mb_decimal"])) == 1.00
    assert int(by_cat["artefactos_construction"]["lecturas"]) == 36 and r2(Decimal(by_cat["artefactos_construction"]["mb_decimal"])) == 0.30
    assert int(by_cat["otros_archivos_y_salidas"]["lecturas"]) == 98 and r2(Decimal(by_cat["otros_archivos_y_salidas"]["mb_decimal"])) == 0.66

    # Parte C: crecimiento del Intent en disco frente al contexto inicial
    tramos = {}
    esperados = {"1_9": (136, 8, 7.25), "10_19": (294, 9, 7.33), "20_29": (360, 10, 7.41)}
    for tr, (arch_esp, n_esp, p1_esp) in esperados.items():
        sub = [r for r in sesiones if r["tramo_cronologico"] == tr]
        arch_m = round(mean(int(r["n_archivos_intent"]) for r in sub))
        p1_vals = [float(r["primera_lectura_pct"]) for r in sub if r["primera_lectura_pct"] != "na"]
        assert arch_m == arch_esp and len(p1_vals) == n_esp and r2(mean(p1_vals)) == p1_esp
        tramos[tr] = {"archivos_media": arch_m, "n_inicial": len(p1_vals), "inicio_pct_media": r2(mean(p1_vals))}

    return {
        "sesiones_activas": len(sesiones),
        "sesiones_comparables": len(comp),
        "parte_a_pct": {
            "primera_lectura": {"media": r1(mean(p1)), "min": r1(min(p1)), "max": r1(max(p1))},
            "primeros_5min": {"media": r1(mean(p5)), "min": r1(min(p5)), "max": r1(max(p5))},
            "cierre": {"media": r1(mean(pc)), "min": r1(min(pc)), "max": r1(max(pc))},
            "sesiones_ge_20pct_5min": len(ge20),
            "activas_min5_mediana": r2(median(act5)),
            "activas_min5_media": r2(mean(act5)),
        },
        "parte_b_lecturas_5min": {
            "sesiones_con_lecturas": len(ses_con_lect),
            "lecturas_total": 426,
            "archivos_distintos_pares": 236,
            "segmentos_paginados": 190,
            "mb_total": r2(Decimal(tot_bytes) / Decimal("1000000")),
            "categorias": {
                r["categoria"]: {
                    "lecturas": int(r["lecturas"]),
                    "mb": r2(Decimal(r["mb_decimal"])),
                    "pct_bytes": r1(Decimal(r["bytes_total"]) / Decimal(tot_bytes) * 100),
                }
                for r in lecturas_cat
            },
        },
        "parte_c_tramos": tramos,
    }


def verificar_revisiones_motivos(
    rev_motivos: list[dict[str, str]],
    subagentes: list[dict[str, str]],
    revisiones: list[dict[str, str]],
    ejecuciones: list[dict[str, str]],
) -> dict:
    assert len(rev_motivos) == 50
    sub_rev_ids = {s["sub_idx"] for s in subagentes if s["rol"] in ("reviewer", "product")}
    assert {r["sub_idx"] for r in rev_motivos} == sub_rev_ids
    rev_ids = [r["revision_idx"] for r in rev_motivos if r["revision_idx"] != "na"]
    assert len(rev_ids) == 44 and set(rev_ids) == {r["revision_idx"] for r in revisiones}

    por_motivo = Counter(r["motivo_invocacion"] for r in rev_motivos)
    assert por_motivo == {
        "primera_pasada_normal": 19,
        "re_revision_hallazgos_o_cambios": 11,
        "revalidacion_global_otlp": 4,
        "burocratica_ripple_o_reactivacion": 11,
        "reintento_error_tecnico": 5,
    }
    por_nivel = Counter(r["nivel_alcance"] for r in rev_motivos)
    assert por_nivel == {"intent": 19, "unidad": 31}

    ejec_por_ord = {int(e["ordinal"]): e for e in ejecuciones}
    # Créditos en turnos sin dev, asignando cada turno único sin doble conteo
    turnos_sin_dev: dict[str, set[int]] = defaultdict(set)
    for r in rev_motivos:
        if r["turno_con_dev"] == "no":
            # En los 4 pares donde hubo 1 reintento técnico + 1 invocación sustantiva en el mismo turno,
            # atribuimos el turno a la categoría sustantiva (sin doble conteo)
            if r["motivo_invocacion"] != "reintento_error_tecnico":
                turnos_sin_dev[r["motivo_invocacion"]].add(int(r["ordinal_padre"]))
    # ord 115 es el único turno sin dev que solo tuvo error técnico
    turnos_sin_dev["reintento_error_tecnico"].add(115)

    cr_sin_dev = {
        m: r2(sum((Decimal(ejec_por_ord[o]["creditos"]) for o in ords if ejec_por_ord[o]["estado_creditos"] == "registrado"), Decimal("0")))
        for m, ords in turnos_sin_dev.items()
    }
    assert cr_sin_dev == {
        "primera_pasada_normal": 949.17,
        "re_revision_hallazgos_o_cambios": 378.81,
        "revalidacion_global_otlp": 162.72,
        "burocratica_ripple_o_reactivacion": 317.78,
        "reintento_error_tecnico": 8.63,
    }
    assert r2(
        sum(
            Decimal(ejec_por_ord[o]["creditos"])
            for ords in turnos_sin_dev.values()
            for o in ords
            if ejec_por_ord[o]["estado_creditos"] == "registrado"
        )
    ) == 1817.12

    return {
        "total_invocaciones": len(rev_motivos),
        "informes_completados": len(rev_ids),
        "por_motivo": dict(por_motivo),
        "por_nivel": dict(por_nivel),
        "creditos_turnos_sin_dev_por_motivo": cr_sin_dev,
        "creditos_turnos_sin_dev_total": 1817.12,
    }


def main() -> int:
    resumen = {}
    resumen["manifiesto"] = verificar_manifiesto()

    ejecuciones = leer_tsv("ejecuciones.tsv")
    subagentes = leer_tsv("subagentes.tsv")
    denegaciones = leer_tsv("subagentes-denegaciones.tsv")
    controles = leer_tsv("controles-auditoria.tsv")
    guardas = leer_tsv("guardas-regimen.tsv")
    compuertas = leer_tsv("compuertas.tsv")
    checkpoints = leer_tsv("checkpoints-verificacion.tsv")
    revisiones = leer_tsv("revisiones.tsv")
    rev_motivos = leer_tsv("revisiones-motivos.tsv")
    reanudaciones = leer_tsv("continuidad-reanudaciones.tsv")
    cierres = leer_tsv("continuidad-cierres.tsv")
    ctx_ses = leer_tsv("contexto-sesiones.tsv")
    ctx_lect = leer_tsv("contexto-lecturas-5min.tsv")
    sin_credito = leer_tsv("ejecuciones-sin-credito.tsv")

    resumen["recursos_m6_m7"] = verificar_ejecuciones_y_recursos(ejecuciones, subagentes, sin_credito)
    resumen["subagentes"] = verificar_subagentes(subagentes, denegaciones, ejecuciones)
    resumen["auditoria_m1_m2_m3"] = verificar_auditoria_y_revisiones(controles, revisiones, guardas, compuertas, checkpoints)
    resumen["revisiones_motivos"] = verificar_revisiones_motivos(rev_motivos, subagentes, revisiones, ejecuciones)
    resumen["continuidad_m5"] = verificar_continuidad_m5(reanudaciones, cierres)
    resumen["contexto_m8"] = verificar_contexto_m8(ctx_ses, ctx_lect)

    RESULTADOS.mkdir(parents=True, exist_ok=True)
    salida = RESULTADOS / "resumen_verificado.json"
    salida.write_text(json.dumps(resumen, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("VERIFICACIÓN COMPLETA: OK")
    print(f"  Manifiesto SHA-256: {resumen['manifiesto']['archivos_verificados']} tablas íntegras (130 campos)")
    print(f"  Ejecuciones: {resumen['recursos_m6_m7']['total_ejecuciones']} ({resumen['recursos_m6_m7']['creditos_totales']:.2f} cr, {resumen['recursos_m6_m7']['horas_totales']:.2f} h)")
    print(f"  Guardas M1: 36/36 bloqueos en guardas activas strict (0,0 % cesión), 7/13 (53,8 %) intermedio, 111/113 (98,2 %) relaxed")
    print(f"  Compuertas M1 y checkpoints M2: 8/16 (50,0 %) devoluciones Inception central vs. 0/4 code-generation; 15/23 (65,2 %) checkpoints no verificados")
    print(f"  Subagentes: {resumen['subagentes']['total_subagentes']} (7.341 herramientas, 14 denegadas en 12 únicos, 4.057 peticiones al modelo en 103 kiro.log, 1 auto-compactación al 80,17 %)")
    print("  Continuidad M5: 9/13 reanudaciones esperadas; 39/47 (83,0 %) y 39/64 (60,9 %) con avance directo")
    print(f"  Sensibilidad 42 auxiliares: +{resumen['recursos_m6_m7']['sensibilidad_42_auxiliares_pp']['global_pp']} pp global, +{resumen['recursos_m6_m7']['sensibilidad_42_auxiliares_pp']['u1_u2_cierres_normales_pp']} pp U1/U2 normales, +{resumen['recursos_m6_m7']['sensibilidad_42_auxiliares_pp']['cambio_otlp_exacta_pp']} pp OTLP")
    print(f"  Resumen escrito en: {salida.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
