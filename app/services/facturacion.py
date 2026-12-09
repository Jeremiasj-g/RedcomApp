import os
import re
from datetime import date, datetime

import pandas as pd


def limpiar_texto(valor):
    """
    Convierte un valor en texto limpio:
    - Elimina espacios al inicio y al final.
    - Elimina espacios duplicados.
    - Reemplaza espacios invisibles de Excel.
    """
    if pd.isna(valor):
        return ""

    texto = str(valor).replace("\xa0", " ")
    texto = texto.replace("\n", " ")
    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


def convertir_numero(valor, entero=False):
    """
    Convierte valores numéricos aunque Excel los entregue como texto.

    Admite, por ejemplo:
    - 1,414,174,869.85
    - 1.414.174.869,85
    - 1414174869.85
    - -3,150,426.25
    - (3,150,426.25)
    - $ 1.500,50
    """
    if valor is None or pd.isna(valor):
        return 0 if entero else 0.0

    if isinstance(valor, (int, float)):
        numero = float(valor)
        return int(round(numero)) if entero else numero

    texto = str(valor).strip()

    if texto.lower() in {"", "-", "?", "nan", "none"}:
        return 0 if entero else 0.0

    # Detectar valores negativos escritos entre paréntesis.
    negativo = texto.startswith("(") and texto.endswith(")")

    if negativo:
        texto = texto[1:-1]

    texto = (
        texto.replace("\xa0", "")
        .replace(" ", "")
        .replace("$", "")
        .replace("%", "")
    )

    # Si posee coma y punto, el último símbolo se considera decimal.
    if "," in texto and "." in texto:
        ultima_coma = texto.rfind(",")
        ultimo_punto = texto.rfind(".")

        if ultimo_punto > ultima_coma:
            # Ejemplo: 1,414,174,869.85
            texto = texto.replace(",", "")
        else:
            # Ejemplo: 1.414.174.869,85
            texto = texto.replace(".", "")
            texto = texto.replace(",", ".")

    elif "," in texto:
        partes = texto.split(",")

        if len(partes) == 2 and len(partes[-1]) <= 2:
            # Ejemplo: 1500,50
            texto = texto.replace(",", ".")
        else:
            # Ejemplo: 1,414,174
            texto = texto.replace(",", "")

    elif "." in texto:
        partes = texto.split(".")

        # Varios puntos suelen representar separadores de miles.
        if len(partes) > 2:
            if len(partes[-1]) <= 2:
                decimal = partes[-1]
                entero_texto = "".join(partes[:-1])
                texto = f"{entero_texto}.{decimal}"
            else:
                texto = "".join(partes)

    try:
        numero = float(texto)

        if negativo:
            numero = -numero

        return int(round(numero)) if entero else numero

    except (TypeError, ValueError):
        raise ValueError(
            f"No se pudo convertir el valor '{valor}' a número."
        )


def buscar_fila_encabezados(df):
    """
    Busca automáticamente la fila que contiene los encabezados reales.
    """
    for indice, fila in df.iterrows():
        valores = {
            limpiar_texto(valor).casefold()
            for valor in fila.tolist()
            if limpiar_texto(valor)
        }

        tiene_codigo = "código" in valores or "codigo" in valores
        tiene_descripcion = (
            "descripción" in valores or "descripcion" in valores
        )
        tiene_importe = "importe final facturado" in valores
        tiene_cantidad = any(
            valor in valores
            for valor in ("cnt.fac.", "cnt.fac", "cnt fac")
        )

        if (
            tiene_codigo
            and tiene_descripcion
            and tiene_importe
            and tiene_cantidad
        ):
            return indice

    raise ValueError(
        "No se encontró la fila de encabezados. "
        "Se esperaban las columnas Código, Descripción, "
        "Importe Final Facturado y Cnt.Fac."
    )


def buscar_columna(columnas, nombres_posibles):
    """
    Busca una columna ignorando mayúsculas, tildes menores
    y espacios adicionales.
    """
    columnas_normalizadas = {
        limpiar_texto(columna).casefold(): columna
        for columna in columnas
    }

    for nombre in nombres_posibles:
        clave = nombre.casefold()

        if clave in columnas_normalizadas:
            return columnas_normalizadas[clave]

    raise KeyError(
        "No se encontró ninguna de estas columnas: "
        + ", ".join(nombres_posibles)
    )


def es_fila_fecha(valor_original, descripcion):
    """
    Detecta la fila de total general cuya descripción es una fecha.
    """
    if isinstance(valor_original, (datetime, date, pd.Timestamp)):
        return True

    return bool(
        re.match(
            r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}",
            descripcion
        )
    )


def procesar_archivo(file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"El archivo no existe: {file_path}"
        )

    try:
        # header=None permite analizar todas las filas sin asumir
        # dónde se encuentran los encabezados.
        df_original = pd.read_excel(
            file_path,
            sheet_name=0,
            header=None,
            dtype=object
        )

    except Exception as error:
        raise ValueError(
            f"No se pudo leer el archivo Excel: {error}"
        ) from error

    if df_original.empty:
        raise ValueError("El archivo Excel está vacío.")

    fila_encabezados = buscar_fila_encabezados(df_original)

    encabezados = []

    for indice, valor in enumerate(
        df_original.iloc[fila_encabezados].tolist()
    ):
        encabezado = limpiar_texto(valor)

        if not encabezado:
            encabezado = f"columna_{indice}"

        encabezados.append(encabezado)

    df = df_original.iloc[fila_encabezados + 1:].copy()
    df.columns = encabezados
    df = df.reset_index(drop=True)

    columna_codigo = buscar_columna(
        df.columns,
        ["Código", "Codigo"]
    )

    columna_descripcion = buscar_columna(
        df.columns,
        ["Descripción", "Descripcion"]
    )

    columna_importe = buscar_columna(
        df.columns,
        ["Importe Final Facturado"]
    )

    columna_cantidad = buscar_columna(
        df.columns,
        ["Cnt.Fac.", "Cnt.Fac", "Cnt Fac"]
    )

    vendedores = []

    for _, fila in df.iterrows():
        descripcion_original = fila.get(columna_descripcion)
        descripcion = limpiar_texto(descripcion_original)

        if not descripcion:
            continue

        # Omite la fila del total general, cuya descripción es una fecha.
        if es_fila_fecha(descripcion_original, descripcion):
            continue

        descripcion_minuscula = descripcion.casefold()

        # Omite títulos, subtítulos y vendedores no asignados.
        textos_omitidos = (
            "sin vendedor",
            "esquema",
            "sucursal",
            "casa central"
        )

        if any(
            texto in descripcion_minuscula
            for texto in textos_omitidos
        ):
            continue

        importe = convertir_numero(
            fila.get(columna_importe),
            entero=False
        )

        cantidad_facturas = convertir_numero(
            fila.get(columna_cantidad),
            entero=True
        )

        # Los títulos normalmente no tienen importe ni cantidad.
        if importe == 0 and cantidad_facturas == 0:
            continue

        try:
            id_vendedor = convertir_numero(
                fila.get(columna_codigo),
                entero=True
            )
        except ValueError:
            continue

        vendedores.append({
            "id": id_vendedor,
            "nombre": descripcion,
            "facturacion": {
                "finalFacturado": importe,
                "cntFact": cantidad_facturas
            }
        })

    if not vendedores:
        raise ValueError(
            "No se encontraron vendedores válidos en el archivo."
        )

    return vendedores


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print(
            "❌ Debes proporcionar la ruta del archivo Excel."
        )
        sys.exit(1)

    try:
        resultado = procesar_archivo(sys.argv[1])

        print(
            json.dumps(
                resultado,
                indent=4,
                ensure_ascii=False
            )
        )

        print(
            f"✅ Se procesaron {len(resultado)} vendedores."
        )

    except Exception as error:
        print(f"❌ Error: {error}")
        sys.exit(1)