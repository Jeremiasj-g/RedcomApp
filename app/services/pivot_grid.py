"""Lectura de PivotGrid con detección automática de encabezados."""
import os
import re
import unicodedata
import math
import pandas as pd

def normalizar(valor):
    texto = unicodedata.normalize("NFKD", str(valor))
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).casefold().split())

def formatear_valor(valor):
    try:
        num = float(valor)
        return f"{num:,.2f}" if math.isfinite(num) else "0.00"
    except (ValueError, TypeError):
        return "0.00"

def procesar_archivo(file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError("El archivo no existe.")
    df = pd.read_excel(file_path, sheet_name=0, header=None)
    mapeo = {"sector de ventas": "nombre", "visitados": "visitados",
             "venta a distancia": "ventaDistancia", "venta en el pdv": "ventaEnPDV",
             "visitas planeadas": "visitasPlaneadas"}
    for indice, fila in df.iterrows():
        valores = [normalizar(v) for v in fila]
        if all(k in valores for k in mapeo):
            if any(valores.count(k) != 1 for k in mapeo):
                raise ValueError("PivotGrid contiene encabezados requeridos duplicados.")
            datos = df.iloc[indice + 1:, [valores.index(k) for k in mapeo]].copy()
            datos.columns = list(mapeo.values())
            break
    else:
        raise ValueError("No se encontraron los encabezados requeridos: " + ", ".join(mapeo))
    vendedores = []
    for _, row in datos.iterrows():
        match = re.match(r'(\d{3}-\d+)\s*-\s*(.+)', str(row["nombre"]).strip())
        if not match:
            continue
        codigo, nombre = match.groups()
        vendedores.append({"id": int(codigo[-3:]), "nombre": nombre.strip(),
            "kpis": {k: formatear_valor(row[k]) for k in list(mapeo.values())[1:]}})
    if not vendedores:
        raise ValueError("No se encontraron vendedores válidos en PivotGrid.")
    return vendedores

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
