#!/usr/bin/env python3
"""Pasa el catálogo de OPRA (database_v1.jsonl) al formato compacto que lee Moon Player.

Uso: python3 audifonos/generar.py database_v1.jsonl audifonos/v1.json

Solo entran las ecualizaciones hacia el objetivo de Harman (in-ear 2019 u over-ear 2018): así la
app puede dibujar la firma como el inverso del ecualizador y comparar dos modelos entre sí.
"""

import json
import re
import sys

# Bandas: [tipo, Hz, dB, Q].
TIPOS = {"peak_dip": 0, "low_shelf": 1, "high_shelf": 2}
FORMAS = {"in_ear": "in", "earbuds": "earbud", "over_the_ear": "over", "on_ear": "over"}
# Quién va primero cuando varios midieron el mismo modelo.
ORDEN = ["oratory1990", "crinacle", "Super Review", "Rtings", "Kuulokenurkka"]
# Si el catálogo encoge por debajo de esto, algo cambió en OPRA: mejor conservar el anterior.
MINIMO_MODELOS = 5000


def medidor(eq, forma):
    """Quién midió, o None si la ecualización no va hacia el objetivo de Harman."""
    autor, detalle = eq["author"], eq.get("details") or ""
    if autor == "AutoEQ" and detalle.startswith("Measured by "):
        return detalle.removeprefix("Measured by ")
    if autor == "oratory1990" and detalle.startswith("Harman Target"):
        extra = detalle.removeprefix("Harman Target").strip(" •")
        return f"oratory1990 ({extra})" if extra else "oratory1990"
    if autor == "Rtings/AutoEQ" and forma == "in" and detalle.startswith("Target_Harman_IEM"):
        extra = detalle.removeprefix("Target_Harman_IEM").strip(" •")
        return f"Rtings ({extra})" if extra else "Rtings"
    return None


def nombre(marca, modelo):
    return modelo if modelo.lower().startswith(marca.lower()) else f"{marca} {modelo}"


def clave(texto):
    return re.sub(r"[^\w+]|_", "", texto.lower())


def puesto(medicion):
    por = medicion["by"]
    fuente = next((i for i, o in enumerate(ORDEN) if por.startswith(o)), len(ORDEN))
    return ("(" in por, fuente, por.lower())


def convertir(lineas):
    marcas, productos, modelos = {}, {}, {}
    ecualizaciones = []
    for linea in lineas:
        if not linea.strip():
            continue
        r = json.loads(linea)
        if r["type"] == "vendor":
            marcas[r["id"]] = r["data"]["name"]
        elif r["type"] == "product":
            productos[r["id"]] = r["data"]
        elif r["type"] == "eq":
            ecualizaciones.append(r["data"])
    for eq in ecualizaciones:
        p = productos.get(eq["product_id"])
        forma = p and FORMAS.get(p.get("subtype"))
        por = forma and medidor(eq, forma)
        bandas = eq["parameters"].get("bands", [])
        if not por or not bandas or any(b["type"] not in TIPOS for b in bandas):
            continue
        titulo = nombre(marcas[p["vendor_id"]], p["name"])
        # OPRA repite algunos modelos con otra grafía («WH-1000XM6» y «WH-1000 XM6»).
        m = modelos.setdefault(
            (clave(titulo), forma), {"id": eq["product_id"], "name": titulo, "form": forma, "eqs": {}}
        )
        medicion = {
            "by": por,
            "author": eq["author"],
            "bands": [[TIPOS[b["type"]], b["frequency"], b["gain_db"], b["q"]] for b in bandas],
        }
        if eq.get("link"):
            medicion["link"] = eq["link"]
        # El ajuste propio de oratory1990 gana al de AutoEQ sobre su misma medición.
        if por not in m["eqs"] or eq["author"] != "AutoEQ":
            m["eqs"][por] = medicion
    salida = sorted(modelos.values(), key=lambda m: (m["name"].lower(), m["id"]))
    for m in salida:
        m["eqs"] = sorted(m["eqs"].values(), key=puesto)
    return salida


def main(entrada, destino):
    with open(entrada, encoding="utf-8") as f:
        modelos = convertir(f)
    if len(modelos) < MINIMO_MODELOS:
        sys.exit(f"solo {len(modelos)} modelos: no se toca {destino}")
    catalogo = {
        "version": 1,
        "source": "https://github.com/opra-project/OPRA",
        "license": "CC BY-SA 4.0",
        "models": modelos,
    }
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        json.dump(catalogo, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(modelos)} modelos, {sum(len(m['eqs']) for m in modelos)} mediciones")


if __name__ == "__main__":
    main(*sys.argv[1:])
