# RedcomApp

Aplicación de escritorio para automatizar el procesamiento de reportes comerciales de Redcom.

## Módulos actuales

- **Procesador de Horarios:** analiza visitas por vendedor, primera y última visita, duración, detenciones y clientes no visitados.
- **Facturación y Cubo:** procesa los reportes PivotGrid y Facturación, normaliza nombres, unifica resultados y exporta un Excel final.

## Tecnologías

- Python
- PySide6 / Qt
- pandas y NumPy
- openpyxl
- PyInstaller

## Preparación del entorno

Se recomienda usar un entorno virtual:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecutar en desarrollo

```powershell
python main.py
```

La aplicación debe abrir y permitir probar los módulos antes de compilar.

## Generar el ejecutable

```powershell
Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue
python -m PyInstaller --clean RedcomApp.spec
```

El resultado estará en:

```text
dist\RedcomApp\RedcomApp.exe
```

Para mover la aplicación a otra computadora se debe copiar la carpeta completa `dist\RedcomApp`.

## Estructura

```text
RedcomApp/
├── app/
│   ├── services/       # Procesamiento de archivos y reglas de negocio
│   ├── ui/             # Componentes visuales PySide6
│   ├── utils/          # Funciones compartidas
│   └── main_window.py  # Ventana principal y navegación
├── assets/             # Recursos gráficos utilizados
├── docs/               # Documentación técnica
├── main.py             # Punto de entrada
├── RedcomApp.spec      # Configuración de PyInstaller
└── requirements.txt    # Dependencias
```

## Distribución Windows

Ver [guía de compilación, instalador y firma](docs/DISTRIBUCION.md).
