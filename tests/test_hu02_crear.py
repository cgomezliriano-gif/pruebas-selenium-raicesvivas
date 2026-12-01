"""HU-02: Registrar una planta"""
import pytest
from selenium.webdriver.common.by import By
from tests.conftest import BASE_URL
from tests.paginas import llenar_planta, mensaje, nombres_en_tabla


@pytest.mark.feliz
def test_hu02_crear_planta_valida(sesion, sembrar):
    sesion.find_element(By.ID, "btn-nueva").click()
    llenar_planta(sesion, "Spike", "Opuntia ficus-indica", 40.5, 3)
    assert "Planta creada correctamente" in mensaje(sesion)
    assert "Spike" in nombres_en_tabla(sesion)


@pytest.mark.negativa
def test_hu02_crear_planta_sin_nombre(sesion, sembrar):
    sesion.get(f"{BASE_URL}/plantas/nueva")
    llenar_planta(sesion, "", "Opuntia ficus-indica", 40, 3)
    assert "El nombre debe tener entre 3 y 50 caracteres" in sesion.page_source
    sesion.get(f"{BASE_URL}/")
    assert len(nombres_en_tabla(sesion)) == 3        # no se creo nada


@pytest.mark.limites
def test_hu02_crear_planta_valores_limite(sesion, sembrar):
    sesion.get(f"{BASE_URL}/plantas/nueva")
    llenar_planta(sesion, "N" * 50, "Esp", 500, 999)  # maximos y minimo de especie: validos
    assert "Planta creada correctamente" in mensaje(sesion)
    sesion.get(f"{BASE_URL}/plantas/nueva")
    llenar_planta(sesion, "N" * 51, "Esp", 500.1, 1000)  # un paso fuera del limite: rechazados
    page = sesion.page_source
    assert "El nombre debe tener entre 3 y 50 caracteres" in page
    assert "La altura debe ser un numero entre 0.1 y 500 cm" in page
    assert "La cantidad debe ser un entero entre 1 y 999" in page
