from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

def exportar_a_excel(datos, ruta_destino):
    if not datos:
        return False, "No hay datos para exportar."

    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Reporte"

        # Detectar columnas
        columnas_detectadas = []
        for fila in datos:
            for clave, valor in fila.items():
                if isinstance(valor, dict):
                    for subclave in valor:
                        if subclave not in columnas_detectadas:
                            columnas_detectadas.append(subclave)
                else:
                    if clave not in columnas_detectadas:
                        columnas_detectadas.append(clave)

        # Orden personalizado
        columnas_ordenadas = []
        for clave in ["id", "nombre", "finalFacturado", "cntFact"]:
            if clave in columnas_detectadas:
                columnas_ordenadas.append(clave)
        for col in columnas_detectadas:
            if col not in columnas_ordenadas:
                columnas_ordenadas.append(col)

        # Estilos
        font_header = Font(bold=True, size=13)
        font_data = Font(size=11)
        align_center = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        fill_header = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        fill_zebra = PatternFill(start_color="F3F3F3", end_color="F3F3F3", fill_type="solid")
        fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

        # Escribir encabezados
        for col_index, encabezado in enumerate(columnas_ordenadas, start=1):
            celda = ws.cell(row=1, column=col_index, value=encabezado)
            celda.font = font_header
            celda.alignment = align_center
            celda.border = thin_border
            celda.fill = fill_header

        # Filtrar filas sin "sin vendedor"
        filas_validas = [
            fila for fila in datos
            if not (
                ("vendedor" in fila and str(fila["vendedor"]).strip().lower() == "sin vendedor")
                or any(
                    isinstance(val, dict) and "vendedor" in val and str(val["vendedor"]).strip().lower() == "sin vendedor"
                    for val in fila.values()
                )
            )
        ]

        prev_id = None
        excel_row = 2  # empezamos después del encabezado

        for fila in filas_validas:
            try:
                curr_id = int(fila.get("id", -1))
            except:
                curr_id = -1

            # Insertar fila vacía si se rompe la continuidad de ID
            if prev_id is not None and curr_id != -1 and curr_id != prev_id + 1:
                for col_index in range(1, len(columnas_ordenadas) + 1):
                    celda = ws.cell(row=excel_row, column=col_index, value=None)
                    celda.border = thin_border
                    celda.fill = fill_white
                excel_row += 1

            # Insertar la fila real
            for col_index, clave in enumerate(columnas_ordenadas, start=1):
                valor = None
                if clave in fila:
                    valor = fila[clave]
                else:
                    for v in fila.values():
                        if isinstance(v, dict) and clave in v:
                            valor = v[clave]
                            break

                celda = ws.cell(row=excel_row, column=col_index, value=valor)
                celda.font = font_data
                celda.alignment = align_center
                celda.border = thin_border
                celda.fill = fill_zebra if excel_row % 2 == 0 else fill_white

            prev_id = curr_id
            excel_row += 1

        # Ajustar ancho de columnas automáticamente
        for col_index, encabezado in enumerate(columnas_ordenadas, start=1):
            col_letter = get_column_letter(col_index)
            max_length = len(str(encabezado))
            for row in range(2, excel_row):
                val = ws.cell(row=row, column=col_index).value
                if val is not None:
                    max_length = max(max_length, len(str(val)))
            ws.column_dimensions[col_letter].width = max(max_length + 2, 15)

        # Congelar la primera fila
        ws.freeze_panes = "A2"

        wb.save(ruta_destino)
        return True, ruta_destino

    except Exception as e:
        return False, str(e)
