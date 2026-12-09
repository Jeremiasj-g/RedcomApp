"""Importación inicial del reporte de clientes compradores."""
import unicodedata
import re
from decimal import Decimal, InvalidOperation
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
            datos.attrs['encabezados'] = nombres
            return datos
    raise ValueError("No se encontraron Sucursal y Marca seguida de Descripcion.")

def marcas_detectadas(datos):
    return sorted(datos["Marca detectada"].unique(), key=normalizar)

def marca_predeterminada(marca):
    return normalizar(marca) in {"quento snack", "heroes", "heroe"}

def resumen_sucursales(datos, marcas):
    return datos[datos["Marca detectada"].isin(marcas)].groupby(["Sucursal", "Marca detectada"]).size()

def cuota_inicial(marca):
    return 12 if normalizar(marca) == "quento snack" else 8 if marca_predeterminada(marca) else 0

def calcular_clientes(datos, marcas):
    encabezados = datos.attrs["encabezados"]
    def columna(opciones):
        indices = [i for i, nombre in enumerate(encabezados) if nombre in opciones]
        if len(indices) != 1:
            raise ValueError("Columna faltante o ambigua: " + ", ".join(sorted(opciones)))
        return indices[0]
    cliente = columna({"cod cliente", "cod. cliente", "codigo cliente", "codigo de cliente", "id cliente"}) if any(n in {"cod cliente", "cod. cliente", "codigo cliente", "codigo de cliente", "id cliente"} for n in encabezados) else columna({"cliente"})
    cargo = columna({"con cargo", "cantidad con cargo", "cant. con cargo", "cant con cargo", "cantidades con cargo"})
    candidatos = [i+1 for i, n in enumerate(encabezados[:-1]) if n in {"articulo", "producto"} and encabezados[i+1] == "descripcion"]
    if not candidatos:
        candidatos = [i+2 for i,n in enumerate(encabezados[:-2]) if n in {"articulos", "articulo", "productos", "producto"} and encabezados[i+1] in {"codigo", "cod.", "cod"} and encabezados[i+2] == "descripcion"]
    if not candidatos:
        candidatos = [i for i,n in enumerate(encabezados) if n in {"descripcion articulo", "descripcion del articulo", "descripcion producto"}]
    if len(candidatos) != 1:
        # Chess puede repetir el encabezado Descripcion para distintas entidades.
        # Identificar la columna de artículos por el patrón de embalaje en sus valores.
        muestra = datos[datos["Marca detectada"].isin(marcas)]
        opciones = [i for i, n in enumerate(encabezados) if i in datos.columns and ("descripcion" in n or "articulo" in n or "producto" in n)]
        puntajes = [(i, int(muestra[i].astype(str).str.contains(r"(?<!\d)\d+\s*[xX×]\s*\d", regex=True).sum())) for i in opciones]
        puntajes.sort(key=lambda par: par[1], reverse=True)
        if puntajes and puntajes[0][1] > 0 and (len(puntajes) == 1 or puntajes[0][1] > puntajes[1][1]):
            candidatos = [puntajes[0][0]]
        else:
            raise ValueError("No se pudo identificar la descripción del artículo. Encabezados: " + ", ".join(f"{i+1}: {n}" for i,n in enumerate(encabezados) if n != "nan"))
    articulo = candidatos[0]
    acumulados = {}
    for indice, fila in datos[datos["Marca detectada"].isin(marcas)].iterrows():
        try:
            codigo = fila[cliente]
            if pd.isna(codigo) or not str(codigo).strip():
                raise ValueError("cliente vacío")
            match = re.search(r"(?<!\d)(\d+)\s*[xX×]\s*\d", str(fila[articulo]))
            if not match:
                raise ValueError("unidades por caja no identificadas")
            cantidad = Decimal(str(fila[cargo]).strip().replace(",", "."))
            if not cantidad.is_finite():
                raise ValueError("cantidad inválida")
            clave = (fila["Sucursal"], fila["Marca detectada"], str(codigo).strip())
            acumulados[clave] = acumulados.get(clave, Decimal(0)) + cantidad * int(match.group(1))
        except (ValueError, InvalidOperation) as exc:
            raise ValueError(f"Fila Excel {indice+1}: {exc}") from exc
    return acumulados

def contar_clientes(acumulados, sucursal, marca, cuota):
    unidades = [v for (s,m,c),v in acumulados.items() if s == sucursal and m == marca]
    return sum(v > 0 for v in unidades), sum(v >= cuota for v in unidades) if cuota > 0 else None
