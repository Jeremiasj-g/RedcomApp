import tempfile
import unittest
from pathlib import Path
import pandas as pd
from app.services.pivot_grid import procesar_archivo
from app.services.facturacion import convertir_numero
from app.services.reporte_unificado import generar_reporte_unificado

class ReportesTest(unittest.TestCase):
    def test_pivot_encabezados_variables(self):
        for offset in (0, 4, 8):
            with tempfile.TemporaryDirectory() as carpeta:
                ruta = Path(carpeta) / "pivot.xlsx"
                filas = [["titulo"]] * offset + [
                    [" Sector de Ventas ", "Visitados", "Venta a Distancia", "Venta en el PDV", "Visitas Planeadas"],
                    ["001-005 - Pérez", 10, None, 3, 12]]
                pd.DataFrame(filas).to_excel(ruta, index=False, header=False)
                datos = procesar_archivo(ruta)
                self.assertEqual(datos[0]["id"], 5)
                self.assertEqual(datos[0]["kpis"]["ventaDistancia"], "0.00")

    def test_formatos(self):
        for valor in ("1.500,50", "1,500.50", 1500.5):
            self.assertEqual(convertir_numero(valor), 1500.5)

    def test_unificacion(self):
        pivot = [{"id": 1, "nombre": "José  Pérez"}]
        fact = [{"nombre": "JOSE PEREZ", "facturacion": {"cntFact": 2}}]
        datos, _ = generar_reporte_unificado(pivot, fact)
        self.assertEqual(datos[0]["facturacion"]["cntFact"], 2)
        datos, mensaje = generar_reporte_unificado(pivot, fact * 2)
        self.assertIsNone(datos)
        self.assertIn("duplicado", mensaje)

    def test_sin_vendedor_repetido(self):
        pivot = [{"id": 3, "nombre": "Sin Vendedor"},
                 {"id": 4, "nombre": "José Pérez"},
                 {"id": 8, "nombre": " SIN  VENDEDOR "}]
        fact = [{"nombre": "SIN VENDEDOR", "facturacion": {"cntFact": 99}},
                {"nombre": "Jose Perez", "facturacion": {"cntFact": 2}}]
        datos, _ = generar_reporte_unificado(pivot, fact)
        self.assertEqual([v["id"] for v in datos], [3, 4, 8])
        self.assertNotIn("facturacion", datos[0])
        self.assertNotIn("facturacion", datos[2])
        self.assertEqual(datos[1]["facturacion"]["cntFact"], 2)

if __name__ == "__main__":
    unittest.main()
