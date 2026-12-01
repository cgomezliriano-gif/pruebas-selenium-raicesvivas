"""HU-04: Actualizar una planta"""
import pytest
from selenium.webdriver.common.by import By
from tests.conftest import BASE_URL
from tests.paginas import llenar_planta, mensaje


def abrir_edicion(d, fila=0):
    d.find_elements(By.CSS_SELECTOR, ".btn-editar")[fila].click()


@pytest.mark.feliz
def test_hu04_editar_cantidad(sesion, sembrar):
    abrir_edicion(sesion)
    llenar_planta(sesion, "Don Espino", "Echinocactus grusonii", 36, 7)
    assert "Planta actualizada correctamente" in mensaje(sesion)
    assert sesion.find_element(By.CSS_SELECTOR, ".c-cantidad").text == "7"


@pytest.mark.negativa
def test_hu04_editar_con_especie_vacia(sesion, sembrar):
    abrir_edicion(sesion)
    llenar_planta(sesion, "Don Espino", "", 36, 7)
    assert "La especie debe tener entre 3 y 60 caracteres" in sesion.page_source
    sesion.get(BASE_URL + "/")
    assert sesion.find_element(By.CSS_SELECTOR, ".c-cantidad").text == "4"   # no cambio


@pytest.mark.limites
def test_hu04_altura_minima_valida_y_cero_invalida(sesion, sembrar):
    abrir_edicion(sesion)
    llenar_planta(sesion, "Don Espino", "Echinocactus grusonii", 0.1, 4)   # minimo valido
    assert "Planta actualizada correctamente" in mensaje(sesion)
    assert sesion.find_element(By.CSS_SELECTOR, ".c-altura").text == "0.1"
    abrir_edicion(sesion)
    llenar_planta(sesion, "Don Espino", "Echinocactus grusonii", 0, 4)     # bajo el minimo
    assert "La altura debe ser un numero entre 0.1 y 500 cm" in sesion.page_source
