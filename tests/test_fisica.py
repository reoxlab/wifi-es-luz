"""Tests de los números de física (E = h·c / lambda).

Los valores de referencia se calcularon a mano con las constantes exactas
del SI; la tolerancia del 1 % cubre el redondeo de los valores de referencia.
"""

import math

import pytest

from wifi_es_luz.fisica import (
    cociente_longitudes_onda,
    energia_foton_ev,
    longitud_onda_m,
    resumen_casos,
)


def test_luz_verde_500nm_casi_2_48_ev():
    """Un fotón verde de 500 nm lleva unos 2,48 eV."""
    assert energia_foton_ev(longitud_onda_m=500e-9) == pytest.approx(2.48, rel=0.01)


def test_rango_visible_entre_1_77_y_3_10_ev():
    """La luz visible (400-700 nm) cae entre 1,77 y 3,10 eV."""
    assert energia_foton_ev(longitud_onda_m=400e-9) == pytest.approx(3.10, rel=0.01)
    assert energia_foton_ev(longitud_onda_m=700e-9) == pytest.approx(1.77, rel=0.01)


def test_wifi_24_ghz_casi_10_microev():
    """Un fotón de Wi-Fi a 2,4 GHz lleva unos 9,9 micro-eV."""
    assert energia_foton_ev(frecuencia_hz=2.4e9) == pytest.approx(9.93e-6, rel=0.01)


def test_wifi_5_ghz_casi_21_microev():
    """Un fotón de Wi-Fi a 5 GHz lleva unos 20,7 micro-eV."""
    assert energia_foton_ev(frecuencia_hz=5.0e9) == pytest.approx(20.68e-6, rel=0.01)


def test_longitud_onda_wifi_24_ghz_casi_12_5_cm():
    """A 2,4 GHz la longitud de onda es de unos 12,5 cm."""
    assert longitud_onda_m(2.4e9) == pytest.approx(0.1249, rel=0.01)


def test_longitud_onda_wifi_5_ghz_casi_6_cm():
    """A 5 GHz la longitud de onda es de unos 6,0 cm."""
    assert longitud_onda_m(5.0e9) == pytest.approx(0.0600, rel=0.01)


def test_cociente_lam_12cm_entre_500nm_casi_250000():
    """La onda Wi-Fi es unas 250 000 veces más larga que la luz verde."""
    assert cociente_longitudes_onda(0.125, 500e-9) == pytest.approx(250000, rel=0.01)


def test_cociente_energia_luz_entre_wifi_casi_250000():
    """La energía del fotón visible es unas 250 000 veces la del Wi-Fi."""
    e_luz = energia_foton_ev(longitud_onda_m=500e-9)
    e_wifi = energia_foton_ev(frecuencia_hz=2.4e9)
    assert e_luz / e_wifi == pytest.approx(250000, rel=0.01)


def test_energia_por_longitud_y_por_frecuencia_coinciden():
    """E = h·c/lambda y E = h·f dan lo mismo para la misma onda."""
    lam = 500e-9
    f = 299792458.0 / lam
    assert energia_foton_ev(longitud_onda_m=lam) == pytest.approx(
        energia_foton_ev(frecuencia_hz=f), rel=1e-9
    )


def test_parametros_invalidos_lanzan_valueerror():
    """Sin parámetro, con los dos, o con valores no positivos: ValueError."""
    with pytest.raises(ValueError):
        energia_foton_ev()
    with pytest.raises(ValueError):
        energia_foton_ev(longitud_onda_m=500e-9, frecuencia_hz=1e9)
    with pytest.raises(ValueError):
        energia_foton_ev(longitud_onda_m=-1e-9)
    with pytest.raises(ValueError):
        longitud_onda_m(0)


def test_resumen_casos_tiene_los_numeros_del_video():
    """El resumen trae los números que se muestran en pantalla."""
    r = resumen_casos()
    assert r["luz_ev"] == pytest.approx(2.48, rel=0.01)
    assert r["wifi_24_cm"] == pytest.approx(12.49, rel=0.01)
    assert r["wifi_24_uev"] == pytest.approx(9.93, rel=0.01)
    assert r["wifi_5_cm"] == pytest.approx(6.00, rel=0.01)
    assert r["wifi_5_uev"] == pytest.approx(20.68, rel=0.01)
    assert r["cociente_lambda_24"] == pytest.approx(250000, rel=0.01)
    assert r["brecha_vidrio_ev"] == 9.0
    # Jerarquía que sostiene la explicación: el fotón visible supera el
    # peldaño del muro y no llega a la brecha del vidrio; el Wi-Fi no
    # llega a ninguno de los dos.
    assert r["peldano_muro_ev"] < r["luz_ev"] < r["brecha_vidrio_ev"]
    assert r["wifi_24_uev"] * 1e-6 < r["peldano_muro_ev"]
