import base64, os, re, sqlite3, tempfile, threading
import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, UnexpectedAlertPresentException
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from werkzeug.serving import make_server
from app import create_app, USUARIO, CLAVE

_click_original = WebElement.click


def _click_y_espera(self):
    """Hace clic y espera a que la pagina cambie (evita leer la pagina antes de que cargue)."""
    _click_original(self)
    try:
        WebDriverWait(self.parent, 3).until(EC.staleness_of(self))
    except (TimeoutException, UnexpectedAlertPresentException):
        pass


WebElement.click = _click_y_espera

PORT = 5055
BASE_URL = f"http://127.0.0.1:{PORT}"
SHOTS = os.path.join("reports", "screenshots")

PLANTAS_BASE = [
    ("Don Espino", "Echinocactus grusonii", 35.5, 4),
    ("Perlita", "Sedum morganianum", 12.0, 10),
    ("Lengua de Suegra", "Sansevieria trifasciata", 80.0, 2),
]


@pytest.fixture(scope="session")
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    os.remove(path)


@pytest.fixture(scope="session", autouse=True)
def servidor(db_path):
    srv = make_server("127.0.0.1", PORT, create_app(db_path))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield
    srv.shutdown()


@pytest.fixture
def sembrar(db_path):
    """sembrar(lista) deja la BD con exactamente esas plantas (por defecto, las 3 base)."""
    def _sembrar(plantas=PLANTAS_BASE):
        con = sqlite3.connect(db_path)
        con.execute("DELETE FROM plantas")
        con.executemany("INSERT INTO plantas(nombre,especie,altura_cm,cantidad) VALUES(?,?,?,?)", plantas)
        con.commit(); con.close()
    _sembrar()
    return _sembrar


@pytest.fixture
def driver(request):
    opts = Options()
    if os.environ.get("HEADLESS", "1") == "1":   # HEADLESS=0 para ver el navegador (video)
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1280,800")
    opts.add_argument("--no-sandbox")
    opts.set_capability("unhandledPromptBehavior", "ignore")   # no cerrar alertas automaticamente
    d = webdriver.Chrome(options=opts)            # Selenium Manager descarga el driver solo
    d.implicitly_wait(3)
    request.node.driver = d
    yield d
    d.quit()


@pytest.fixture
def sesion(driver, sembrar):
    """Driver ya autenticado (los datos se siembran ANTES de entrar a la lista)."""
    from tests.paginas import login
    login(driver, USUARIO, CLAVE)
    return driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Captura automatica al terminar cada escenario y la incrusta en el reporte HTML."""
    outcome = yield
    rep = outcome.get_result()
    d = getattr(item, "driver", None)
    if rep.when == "call" and d:
        os.makedirs(SHOTS, exist_ok=True)
        nombre = re.sub(r"[^\w\-]", "_", item.name)
        estado = "OK" if rep.passed else "FALLO"
        ruta = os.path.join(SHOTS, f"{nombre}_{estado}.png")
        d.save_screenshot(ruta)
        with open(ruta, "rb") as f:
            rep.extras = getattr(rep, "extras", []) + [extras.png(base64.b64encode(f.read()).decode())]
