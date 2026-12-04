"""Tests del render: cada escena produce un fotograma válido y con contenido.

Se renderizan fotogramas sueltos (sin ffmpeg) y se comprueba que la
superficie tiene los colores que cada escena debe tener.
"""

import numpy as np

from video_pygame import renderizar_fotograma, escena_para, ANCHO, ALTO


def _hay_color(arr, rgb, tolerancia=40):
    """Dice si algún píxel del fotograma está cerca del color rgb dado."""
    diferencia = np.abs(arr.astype(int) - np.array(rgb, dtype=int))
    return bool((diferencia.max(axis=2) <= tolerancia).any())


def test_fotograma_tiene_tamano_1080x1920():
    """El fotograma renderizado mide 1080x1920 en RGB."""
    arr = renderizar_fotograma(2.0)
    assert arr.shape == (ALTO, ANCHO, 3)
    assert arr.dtype == np.uint8


def test_titulo_tiene_vino_y_lila():
    """La portada (t=2 s) tiene la banda vino y el título lila."""
    arr = renderizar_fotograma(2.0)
    assert _hay_color(arr, (0x80, 0x00, 0x1E))  # vino #80001E
    assert _hay_color(arr, (0xB3, 0x88, 0xFF))  # lila


def test_muro_tiene_onda_amarilla_bloqueada_y_lila_pasando():
    """A t=7 s hay amarillo a la izquierda del muro y lila a la derecha."""
    arr = renderizar_fotograma(7.0)
    izquierda = arr[:, :400]
    derecha = arr[:, 650:]
    assert _hay_color(izquierda, (0xFF, 0xD2, 0x3F))
    assert _hay_color(derecha, (0xB3, 0x88, 0xFF))
    # El amarillo no debe cruzar el muro (x > 650).
    assert not _hay_color(derecha, (0xFF, 0xD2, 0x3F))


def test_ecuacion_tiene_tarjetas_dorada_y_lila():
    """A t=22 s la escena de la ecuación tiene las dos tarjetas."""
    arr = renderizar_fotograma(22.0)
    assert _hay_color(arr, (0xFF, 0xD2, 0x3F))
    assert _hay_color(arr, (0xB3, 0x88, 0xFF))
    assert _hay_color(arr, (0xCC, 0xA7, 0x57))  # dorado


def test_electrones_tiene_esferas_azules():
    """A t=30 s la escalera de energía tiene electrones azules."""
    arr = renderizar_fotograma(30.0)
    assert _hay_color(arr, (0x6E, 0xC6, 0xFF))


def test_metal_tiene_barra_gris_y_telefono_sin_senal():
    """A t=45 s hay barra metálica gris y una X roja (sin señal)."""
    arr = renderizar_fotograma(45.0)
    assert _hay_color(arr, (0xC0, 0xC5, 0xCE))
    assert _hay_color(arr, (0xFF, 0x6B, 0x6B))


def test_escena_para_cubre_los_55_segundos():
    """Cada segundo del vídeo pertenece a una escena."""
    for t in [0, 3.9, 4, 10.9, 11, 17.9, 18, 25.9, 26, 33.9, 34, 40.9,
              41, 48.9, 49, 54.9]:
        funcion, _ = escena_para(t)
        assert callable(funcion)


def test_ecuacion_usa_simbolo_lambda():
    """La ecuación en pantalla usa el símbolo λ, no la palabra 'lambda'.

    La v0.1.0 mostraba «E = h · c / lambda» con la palabra escrita en
    letras; debe verse el símbolo griego λ (U+03BB).
    """
    from video_pygame import ECUACION_ENERGIA

    assert "λ" in ECUACION_ENERGIA
    assert "lambda" not in ECUACION_ENERGIA
    assert ECUACION_ENERGIA == "E = h · c / λ"


def _hay_color_en_banda(arr, rgb, y0, y1, tolerancia=40):
    """Dice si hay píxeles cerca de rgb en la banda vertical y0-y1."""
    banda = arr[y0:y1]
    diferencia = np.abs(banda.astype(int) - np.array(rgb, dtype=int))
    return bool((diferencia.max(axis=2) <= tolerancia).any())


def test_cierre_tiene_tarjeta_suscripcion_al_final():
    """A t=53 s se ve la tarjeta de suscripción; a t=50 s, el veredicto.

    Regla permanente 2026-12-03: tarjeta corta al final, con el lema
    y @reoxlab. La tarjeta lleva «@reoxlab» en dorado a media altura;
    el veredicto no tiene dorado en esa banda.
    """
    dorado = (0xCC, 0xA7, 0x57)
    assert _hay_color_en_banda(renderizar_fotograma(53.0), dorado, 800, 1150)
    assert not _hay_color_en_banda(renderizar_fotograma(50.0), dorado, 800, 1150)
