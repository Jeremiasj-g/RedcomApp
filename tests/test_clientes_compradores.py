import unittest
import tempfile
from pathlib import Path
import pandas as pd
from app.services.clientes_compradores import importar_reporte, marcas_detectadas, marca_predeterminada, resumen_sucursales

class ClientesTest(unittest.TestCase):
    def test_importacion(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "reporte.xlsx"
            encabezado = [""] * 21
            encabezado[6], encabezado[19], encabezado[20] = "Sucursal", "Marca", "Descripción"
            filas = [encabezado]
            for suc, marca in [("Corrientes", "QUENTO SNACK"), ("Chaco", "HÉROES"), ("Chaco", "Otra")]:
                fila = [""] * 21
                fila[6], fila[19], fila[20] = suc, 1, marca
                filas.append(fila)
            pd.DataFrame(filas).to_excel(ruta, header=False, index=False)
            datos = importar_reporte(ruta)
            marcas = [m for m in marcas_detectadas(datos) if marca_predeterminada(m)]
            self.assertEqual(len(marcas), 2)
            self.assertEqual(resumen_sucursales(datos, marcas).sum(), 2)
