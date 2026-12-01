"""HU-03: Consultar y buscar plantas"""
import pytest
from selenium.webdriver.common.by import By
from tests.paginas import escribir, nombres_en_tabla


@pytest.mark.feliz
def test_hu03_listar_y_buscar_por_nombre(sesion, sembrar):
    assert len(nombres_en_tabla(sesion)) == 3
    escribir(sesion, "buscar", "perlita")
    sesion.find_element(By.ID, "btn-buscar").click()
    assert nombres_en_tabla(sesion) == ["Perlita"]


@pytest.mark.negativa
def test_hu03_buscar_texto_inexistente(sesion, sembrar):
    escribir(sesion, "buscar", "zzzz-no-existe")
    sesion.find_element(By.ID, "btn-buscar").click()
    assert "Sin resultados" in sesion.find_element(By.ID, "sin-resultados").text


@pytest.mark.limites
def test_hu03_inventario_vacio_y_busqueda_con_caracteres_especiales(sesion, sembrar):
    sembrar([])                                       # limite inferior: 0 registros
    sesion.refresh()
    assert "Sin resultados" in sesion.find_element(By.ID, "sin-resultados").text
    sembrar()
    escribir(sesion, "buscar", "%';--")                # entrada hostil no rompe la app
    sesion.find_element(By.ID, "btn-buscar").click()
    assert "Sin resultados" in sesion.find_element(By.ID, "sin-resultados").text
