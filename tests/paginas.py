"""Funciones auxiliares (Page Object ligero) para no repetir pasos."""
from selenium.webdriver.common.by import By
from tests.conftest import BASE_URL


def escribir(d, campo, valor):
    el = d.find_element(By.ID, campo)
    el.clear()
    el.send_keys(valor)


def login(d, usuario, clave):
    d.get(f"{BASE_URL}/login")
    escribir(d, "usuario", usuario)
    escribir(d, "clave", clave)
    d.find_element(By.ID, "btn-login").click()


def llenar_planta(d, nombre, especie, altura, cantidad):
    for campo, valor in (("nombre", nombre), ("especie", especie),
                         ("altura_cm", altura), ("cantidad", cantidad)):
        escribir(d, campo, str(valor))
    d.find_element(By.ID, "btn-guardar").click()


def mensaje(d):
    return d.find_element(By.CSS_SELECTOR, ".mensaje").text


def nombres_en_tabla(d):
    return [e.text for e in d.find_elements(By.CSS_SELECTOR, ".c-nombre")]
