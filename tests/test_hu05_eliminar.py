"""HU-05: Eliminar una planta"""
import pytest
from selenium.webdriver.common.by import By
from tests.paginas import mensaje, nombres_en_tabla


@pytest.mark.feliz
def test_hu05_eliminar_confirmando(sesion, sembrar):
    sesion.find_elements(By.CSS_SELECTOR, ".btn-eliminar")[0].click()
    sesion.switch_to.alert.accept()
    assert "Planta eliminada correctamente" in mensaje(sesion)
    assert "Don Espino" not in nombres_en_tabla(sesion)


@pytest.mark.negativa
def test_hu05_cancelar_eliminacion(sesion, sembrar):
    sesion.find_elements(By.CSS_SELECTOR, ".btn-eliminar")[0].click()
    sesion.switch_to.alert.dismiss()
    assert len(nombres_en_tabla(sesion)) == 3


@pytest.mark.limites
def test_hu05_eliminar_ultimo_registro(sesion, sembrar):
    sembrar([("Unica", "Aloe vera", 20, 1)])
    sesion.refresh()
    sesion.find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
    sesion.switch_to.alert.accept()
    assert "Sin resultados" in sesion.find_element(By.ID, "sin-resultados").text
