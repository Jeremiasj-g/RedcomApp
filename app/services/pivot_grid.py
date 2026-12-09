import pandas as pd
import re
import os

def formatear_valor(valor):
    try:
        num = float(valor)
        return "{:,.2f}".format(num)
    except:
        return "0.00"

def procesar_archivo(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError("El archivo no existe.")

    xls = pd.ExcelFile(file_path)
    df = xls.parse(xls.sheet_names[0])

    # Fila 5 contiene los encabezados reales (índice 4)
    df.columns = df.iloc[4]
    df = df[5:]

    # Renombrar columnas relevantes (según el contenido real del archivo)
    mapeo_columnas = {
        "Sector de Ventas": "nombre",
        "Visitados": "visitados",
        "Venta a Distancia": "ventaDistancia",
        "Venta en el PDV": "ventaEnPDV",
        "Visitas Planeadas": "visitasPlaneadas"
    }

    columnas_faltantes = [col for col in mapeo_columnas if col not in df.columns]
    if columnas_faltantes:
        raise ValueError(f"Faltan columnas requeridas en el archivo: {columnas_faltantes}")

    df = df.rename(columns=mapeo_columnas)
    df = df[list(mapeo_columnas.values())]
    df = df.dropna(subset=['nombre'])

    vendedores = []

    for _, row in df.iterrows():
        nombre_completo = str(row['nombre'])
        match = re.match(r'(\d{3}-\d+)\s*-\s*(.+)', nombre_completo)
        if not match:
            continue

        id_str, nombre = match.groups()
        id_vendedor = int(id_str[-3:])
        if id_vendedor in [5, 10]:
            id_vendedor = int(str(id_vendedor)[-2:])  # Remueve el cero inicial

        vendedor = {
            "id": id_vendedor,
            "nombre": nombre.strip(),
            "kpis": {
                "visitados": formatear_valor(row.get('visitados')),
                "ventaDistancia": formatear_valor(row.get('ventaDistancia')),
                "ventaEnPDV": formatear_valor(row.get('ventaEnPDV')),
                "visitasPlaneadas": formatear_valor(row.get('visitasPlaneadas')),
            }
        }

        vendedores.append(vendedor)

    return vendedores

# Solo si se ejecuta como script
if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 2:
        print("❌ Debes proporcionar la ruta del archivo Excel a procesar.")
    else:
        try:
            data = procesar_archivo(sys.argv[1])
            print(json.dumps(data, indent=4, ensure_ascii=False))
            print("✅ Datos generados en memoria.")
        except Exception as e:
            print(f"❌ Error: {e}")
