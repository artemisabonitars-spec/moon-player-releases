import json
import unittest

from generar import convertir


def linea(tipo, id_, **data):
    return json.dumps({"type": tipo, "id": id_, "data": data})


def eq(producto, autor, detalle, ganancia=1.0, tipo="peak_dip"):
    banda = {"type": tipo, "frequency": 100, "gain_db": ganancia, "q": 1}
    return linea("eq", f"{producto}:{detalle}", product_id=producto, author=autor, details=detalle,
                 type="parametric_eq", parameters={"gain_db": 0, "bands": [banda]})


class Generar(unittest.TestCase):
    def test_junta_repetidos_ordena_y_descarta_otros_objetivos(self):
        modelos = convertir([
            linea("vendor", "sony", name="Sony"),
            linea("product", "sony::a", name="WH-1000XM6", subtype="over_the_ear", vendor_id="sony"),
            linea("product", "sony::b", name="Sony WH-1000 XM6", subtype="over_the_ear", vendor_id="sony"),
            linea("product", "sony::c", name="Otro", subtype="in_ear", vendor_id="sony"),
            eq("sony::a", "AutoEQ", "Measured by Super Review"),
            eq("sony::a", "AutoEQ", "Measured by oratory1990", 2.0),
            eq("sony::b", "oratory1990", "Harman Target", 3.0),
            eq("sony::b", "Rtings/AutoEQ", "Target_Harman_IEM"),
            eq("sony::c", "oratory1990", "USound Target"),
            eq("sony::c", "AutoEQ", "Measured by Kazi", tipo="low_pass"),
        ])
        self.assertEqual([m["name"] for m in modelos], ["Sony WH-1000XM6"])
        self.assertEqual([e["by"] for e in modelos[0]["eqs"]], ["oratory1990", "Super Review"])
        self.assertEqual(modelos[0]["eqs"][0]["bands"], [[0, 100, 3.0, 1]])


if __name__ == "__main__":
    unittest.main()
