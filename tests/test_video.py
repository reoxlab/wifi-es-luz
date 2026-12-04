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
