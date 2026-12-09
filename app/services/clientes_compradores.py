"""Importación inicial del reporte de clientes compradores."""
import unicodedata
import pandas as pd

def normalizar(valor):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD", str(valor)) if not unicodedata.combining(c)).casefold().split())

def importar_reporte(ruta):
    bruto = pd.read_excel(ruta, header=None, dtype=object)
    for i, fila in bruto.iterrows():
        nombres = [normalizar(v) for v in fila]
        suc = [j for j, v in enumerate(nombres) if v == "sucursal"]
        marcas = [j+1 for j, v in enumerate(nombres[:-1]) if v == "marca" and nombres[j+1] == "descripcion"]
        if len(suc) == 1 and len(marcas) == 1:
            datos = bruto.iloc[i+1:].copy()
            datos.columns = range(len(nombres))
            datos = datos.rename(columns={suc[0]: "Sucursal", marcas[0]: "Marca detectada"})
            for col in ("Sucursal", "Marca detectada"):
                datos[col] = datos[col].fillna("").astype(str).str.strip()
            datos = datos[(datos["Sucursal"] != "") & (datos["Marca detectada"] != "")].copy()
            if datos.empty:
                raise ValueError("No hay filas con sucursal y marca.")
            return datos
    raise ValueError("No se encontraron Sucursal y Marca seguida de Descripcion.")

def marcas_detectadas(datos):
    return sorted(datos["Marca detectada"].unique(), key=normalizar)

def marca_predeterminada(marca):
    return normalizar(marca) in {"quento snack", "heroes", "heroe"}

def resumen_sucursales(datos, marcas):
    return datos[datos["Marca detectada"].isin(marcas)].groupby(["Sucursal", "Marca detectada"]).size()
