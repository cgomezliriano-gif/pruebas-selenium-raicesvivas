# CactusLab – Pruebas automatizadas con Selenium (Python)

App web de inventario de cactus y suculentas (Flask + SQLite) con login y CRUD, más 15 pruebas Selenium
(5 historias × camino feliz / negativa / límites). Sin Selenium IDE.

## Ejecutar
```bash
pip install -r requirements.txt     # requiere Google Chrome instalado
pytest                              # headless; genera reports/reporte.html y reports/screenshots/
HEADLESS=0 pytest                   # (Windows PowerShell: $env:HEADLESS=0; pytest) para ver el navegador
```
Credenciales de la app: `botanico` / `Cactus2026!`. La app se levanta sola durante las pruebas (puerto 5055).

## Estructura
- `app.py`, `templates/` – aplicación bajo prueba
- `tests/` – pruebas Selenium (`test_hu01…hu05`), `paginas.py` (helpers), `conftest.py` (driver, servidor, capturas)
- `reports/reporte.html` – reporte con captura automática por escenario
- `docs/historias_de_usuario.csv` – historias para importar a Jira

## Historias de usuario
Tablero Jira: <PEGAR_ENLACE_PUBLICO>
