"""Importación inicial del reporte de clientes compradores."""
import unicodedata
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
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

def detalle_compras(datos, marcas):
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
    detalle = []
    nombre = cliente + 1 if cliente + 1 < len(encabezados) and encabezados[cliente + 1] == 'descripcion' else None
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
            bulto = int(match.group(1))
            etiqueta = str(codigo).strip()
            if nombre is not None and pd.notna(fila[nombre]):
                etiqueta = f'({etiqueta}) {fila[nombre]}'
            detalle.append((clave, etiqueta, str(fila[articulo]), cantidad, bulto, cantidad * bulto))
        except (ValueError, InvalidOperation) as exc:
            raise ValueError(f"Fila Excel {indice+1}: {exc}") from exc
    return detalle

def calcular_clientes(datos, marcas):
    acumulados = {}
    for clave, _, _, _, _, unidades in detalle_compras(datos, marcas):
        acumulados[clave] = acumulados.get(clave, Decimal(0)) + unidades
    return acumulados

def contar_clientes(acumulados, sucursal, marca, cuota):
    unidades = [v for (s,m,c),v in acumulados.items() if s == sucursal and m == marca]
    return sum(v > 0 for v in unidades), sum(v.quantize(Decimal('1'), rounding=ROUND_HALF_UP) >= cuota for v in unidades) if cuota > 0 else None

def exportar_analisis(origen, destino, datos, cuotas):
    from pathlib import Path
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.formatting.rule import CellIsRule
    if Path(origen).resolve() == Path(destino).resolve():
        raise ValueError("Elegí un archivo distinto del original.")
    macros = Path(origen).suffix.lower() == ".xlsm"
    if macros != (Path(destino).suffix.lower() == ".xlsm"):
        raise ValueError("Conservá la extensión del archivo original.")
    wb = load_workbook(origen, keep_vba=macros)
    detalle = detalle_compras(datos, cuotas)
    grupos = {}
    for registro in detalle:
        grupos.setdefault(registro[0][:2], []).append(registro)
    for suc in sorted(datos["Sucursal"].unique()):
        for marca, cuota in cuotas.items():
            registros = grupos.get((suc, marca), [])
            titulo = re.sub(r'[\\/*?:\[\]]', '-', f'{suc.split(" - ")[0]} - {marca}')[:31]
            ws = wb.create_sheet(titulo)
            ws.append(["Clientes", "Descripción del artículo", "Cantidades CON Cargo", "Cantidades por bulto", "Unidades compradas", None, None, "Clientes únicos", "Unidades del cliente", f"Cuota de {cuota}" if cuota else "Sin cuota", None, "Cantidad que cumplieron cuota", "Cuota", "Código cliente"])
            clientes = {}
            for i, (clave, etiqueta, articulo, cantidad, bulto, unidades) in enumerate(registros, 2):
                clientes.setdefault(clave[2], etiqueta)
                for col, valor in ((1, etiqueta), (2, articulo), (3, float(cantidad)), (4, bulto), (14, clave[2])):
                    celda = ws.cell(i, col, valor)
                    if isinstance(valor, str):
                        celda.data_type = "s"
                ws.cell(i, 5, f"=C{i}*D{i}")
                ws.cell(i, 3).number_format = "0.000000"
                ws.cell(i, 5).number_format = "0.000000"
            fin = max(2, len(registros)+1)
            ws["M2"] = cuota
            for i, (codigo, etiqueta) in enumerate(sorted(clientes.items()), 2):
                ws.cell(i, 8, etiqueta).data_type = "s"
                # Use exact client code as the criterion, escaping Excel wildcards.
                criterio = codigo.replace("~", "~~").replace("*", "~*").replace("?", "~?").replace('"', '""')
                ws.cell(i, 9, f'=SUMIF($N$2:$N${fin},"={criterio}",$E$2:$E${fin})')
                ws.cell(i, 9).number_format = "0.000000"
                ws.cell(i, 10, f'=IF($M$2>0,ROUND(I{i},0)>=$M$2,"")')
            ws["L2"] = f'=IF(M2>0,COUNTIF(J2:J{max(2,len(clientes)+1)},TRUE),"")'
            ws.column_dimensions["N"].hidden = True
            for col, ancho in enumerate([40,55,23,22,23,3,3,40,23,18,3,35,12],1):
                ws.column_dimensions[get_column_letter(col)].width = ancho
            for celda in ws[1]:
                if celda.value is not None:
                    celda.font = Font(bold=True, color="FFFFFF")
                    celda.fill = PatternFill("solid", fgColor="9F253D")
                    celda.alignment = Alignment(wrap_text=True, vertical="center")
            ws.row_dimensions[1].height = 32
            ws.freeze_panes = "C2"
            ws.auto_filter.ref = f"A1:E{fin}"
    wb.save(destino)
    wb.close()
