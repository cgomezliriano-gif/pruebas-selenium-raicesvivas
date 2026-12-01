"""HU-01: Iniciar sesion"""
import pytest
from selenium.webdriver.common.by import By
from app import USUARIO, CLAVE
from tests.conftest import BASE_URL
from tests.paginas import login, mensaje


@pytest.mark.feliz
def test_hu01_login_exitoso(driver):
    login(driver, USUARIO, CLAVE)
    assert driver.current_url == f"{BASE_URL}/"
    assert "Inventario de plantas" in driver.find_element(By.TAG_NAME, "h1").text


@pytest.mark.negativa
def test_hu01_login_clave_incorrecta(driver):
    login(driver, USUARIO, "clave-mala")
    assert "Credenciales invalidas" in mensaje(driver)
    assert driver.current_url.endswith("/login")
    driver.get(f"{BASE_URL}/")                       # ruta protegida sin sesion
    assert driver.current_url.endswith("/login")


@pytest.mark.limites
def test_hu01_login_campos_vacios_y_texto_enorme(driver):
    login(driver, "", "")
    assert "Credenciales invalidas" in mensaje(driver)
    login(driver, "a" * 1000, "b" * 1000)            # limite superior de entrada
    assert "Credenciales invalidas" in mensaje(driver)
