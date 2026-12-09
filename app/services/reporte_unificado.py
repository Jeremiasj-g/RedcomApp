import unicodedata

def normalizar(texto):
    if not isinstance(texto, str):
        return ""
    texto = " ".join(texto.strip().split())  # elimina espacios extra internos
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")  # elimina tildes
    return texto

def generar_reporte_unificado(pivot_data, fact_data):
    try:
        # Crear diccionario normalizado para buscar más fácilmente
        fact_dict = {}
        for v in fact_data:
            clave = normalizar(v.get("nombre"))
            if not clave or clave == "sin vendedor":
                continue
            if clave in fact_dict:
                raise ValueError(f"Nombre duplicado en Facturación: {v['nombre']}")
            fact_dict[clave] = v
        vistos = set()
        for v in pivot_data:
            clave = normalizar(v.get("nombre"))
            if not clave or clave == "sin vendedor":
                continue
            if clave in vistos:
                raise ValueError(f"Nombre duplicado en PivotGrid: {v['nombre']}")
            vistos.add(clave)

        reportes_unificados = []

        for vendedor in pivot_data:
            nombre_original = vendedor.get("nombre", "")
            nombre_normalizado = normalizar(nombre_original)

            if nombre_normalizado in fact_dict:
                combinado = {
                    **vendedor,
                    "facturacion": fact_dict[nombre_normalizado]["facturacion"]
                }
            else:
                combinado = vendedor  # sin datos de facturación

            reportes_unificados.append(combinado)

        return reportes_unificados, "Unificación completada correctamente."

    except Exception as e:
        return None, f"Error al procesar los datos: {str(e)}"
