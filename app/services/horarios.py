"""Procesamiento y exportación de reportes de horarios de vendedores."""

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

UMBRAL_HORAS = 1


def procesar_archivo_visitas(nombre_archivo: str) -> str:
    """Procesa un reporte de visitas y genera un Excel con dos hojas.

    Retorna la ruta temporal del archivo generado. La interfaz luego lo mueve
    a la carpeta seleccionada por el usuario.
    """
    df = pd.read_excel(nombre_archivo)

    columnas_requeridas = {
        "Sector",
        "Hora visita",
        "Hora venta",
        "Visitado",
        "Descripción cliente",
    }
    faltantes = columnas_requeridas.difference(df.columns)
    if faltantes:
        raise ValueError(
            "Faltan columnas requeridas: " + ", ".join(sorted(faltantes))
        )

    df["Sector"] = df["Sector"].astype(str).str.strip().str.upper()
    df["Hora visita"] = pd.to_datetime(
        df["Hora visita"], errors="coerce"
    ).dt.time
    df["Hora venta"] = pd.to_datetime(
        df["Hora venta"], errors="coerce"
    ).dt.time

    visitado_normalizado = df["Visitado"].astype(str).str.strip().str.upper()
    df_visitados = df[visitado_normalizado == "SI"].copy()
    df_no_visitados = df[visitado_normalizado != "SI"].copy()

    filas_resultado = []

    for sector in sorted(df["Sector"].dropna().unique()):
        visitas = df_visitados[
            (df_visitados["Sector"] == sector)
            & df_visitados["Hora visita"].notnull()
        ].copy()
        visitas = visitas.sort_values(by="Hora visita")

        cantidad_no_visitados = len(
            df_no_visitados[df_no_visitados["Sector"] == sector]
        )
        detalles = []
        indices = []

        for indice in range(1, len(visitas)):
            anterior = datetime.combine(
                datetime.today(), visitas.iloc[indice - 1]["Hora visita"]
            )
            actual = datetime.combine(
                datetime.today(), visitas.iloc[indice]["Hora visita"]
            )
            pausa = actual - anterior

            if pausa > timedelta(hours=UMBRAL_HORAS):
                cliente_anterior = visitas.iloc[indice - 1]["Descripción cliente"]
                cliente_actual = visitas.iloc[indice]["Descripción cliente"]
                detalles.append(
                    f"Detención de {str(pausa)[:-3]} horas entre clientes "
                    f"{cliente_anterior} (hora: {anterior.time()}) y "
                    f"{cliente_actual} (hora: {actual.time()})"
                )
                indices.append(indice)

        if visitas.empty:
            primera, ultima, duracion = "", "", ""
        else:
            primera_hora = visitas.iloc[0]["Hora visita"]
            ultima_hora = visitas.iloc[-1]["Hora visita"]
            primera = primera_hora.strftime("%H:%M:%S")
            ultima = ultima_hora.strftime("%H:%M:%S")
            diferencia = datetime.combine(
                datetime.today(), ultima_hora
            ) - datetime.combine(datetime.today(), primera_hora)
            duracion = str(diferencia)[:-3]

        filas_resultado.append(
            {
                "Sector": sector,
                "Primera visita": primera,
                "Última visita": ultima,
                "Duración": duracion,
                "Detenciones": cantidad_no_visitados,
                "Detalle": "\n".join(detalles) if detalles else np.nan,
                "Índices detenciones": str(indices) if indices else np.nan,
            }
        )

    horarios_df = pd.DataFrame(filas_resultado)
    no_visitados_df = df_no_visitados[
        ["Descripción cliente", "Sector"]
    ].copy()
    no_visitados_df.columns = ["Cliente no visitado", "Responsable"]

    salida = Path.cwd() / f"Horarios-{Path(nombre_archivo).name}"

    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        horarios_df.to_excel(writer, index=False, sheet_name="horarios")
        no_visitados_df.to_excel(
            writer, index=False, sheet_name="no visitados"
        )

        libro = writer.book
        fuente_encabezado = Font(bold=True, size=13)
        fuente_datos = Font(size=11)
        centrado = Alignment(horizontal="center", vertical="center")
        borde = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )
        relleno_encabezado = PatternFill(
            start_color="DDDDDD", end_color="DDDDDD", fill_type="solid"
        )
        relleno_zebra = PatternFill(
            start_color="F3F3F3", end_color="F3F3F3", fill_type="solid"
        )
        relleno_blanco = PatternFill(
            start_color="FFFFFF", end_color="FFFFFF", fill_type="solid"
        )

        for nombre_hoja in ("horarios", "no visitados"):
            hoja = libro[nombre_hoja]

            for columna in range(1, hoja.max_column + 1):
                letra = get_column_letter(columna)
                largo_maximo = len(str(hoja.cell(row=1, column=columna).value))
                for fila in range(2, hoja.max_row + 1):
                    valor = hoja.cell(row=fila, column=columna).value
                    if valor is not None:
                        largo_maximo = max(largo_maximo, len(str(valor)))
                hoja.column_dimensions[letra].width = max(largo_maximo + 2, 15)

            for fila in hoja.iter_rows(
                min_row=1, max_row=hoja.max_row, max_col=hoja.max_column
            ):
                for celda in fila:
                    celda.alignment = centrado
                    celda.border = borde
                    if celda.row == 1:
                        celda.font = fuente_encabezado
                        celda.fill = relleno_encabezado
                    else:
                        celda.font = fuente_datos
                        celda.fill = (
                            relleno_zebra if celda.row % 2 == 0 else relleno_blanco
                        )

            hoja.freeze_panes = "A2"

    return str(salida)
