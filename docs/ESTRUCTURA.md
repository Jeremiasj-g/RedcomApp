# Arquitectura del proyecto

## Separación de responsabilidades

### `app/ui`
Contiene únicamente la interfaz gráfica, los cuadros de diálogo y la interacción con el usuario.

### `app/services`
Contiene la lógica de procesamiento:

- `pivot_grid.py`: lectura y transformación del PivotGrid.
- `facturacion.py`: lectura robusta del reporte de facturación.
- `reporte_unificado.py`: normalización de nombres y combinación de reportes.
- `excel_exporter.py`: generación del reporte Excel final.
- `horarios.py`: análisis y exportación de horarios de vendedores.

### `app/utils`
Contiene utilidades compartidas. `assets.py` resuelve correctamente las rutas tanto en desarrollo como en el ejecutable de PyInstaller.

## Archivos eliminados

Se retiraron versiones duplicadas, copias de respaldo, carpetas de compilación, `__pycache__`, assets no utilizados y la carpeta `versiones que funcionan`. El historial de versiones debe mantenerse con Git, no mediante copias dentro del código fuente.
