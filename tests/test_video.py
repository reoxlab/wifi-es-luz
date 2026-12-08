"""Tests del render v0.2.0: escenas, capas fijas, zonas seguras, audio y MP4."""

import json
from pathlib import Path
import subprocess
from unittest.mock import patch

import numpy as np

from video_pygame import (
    ALTO,
    ANCHO,
    DURACION,
    ECUACION_ENERGIA,
    FPS,
    RAIZ_REPO,
    SALIDA_DEFECTO,
    dibujar_texto,
    dibujar_texto_izquierda,
    escena_para,
    extraer_fragmento_fisica,
    obtener_ruta_musica,
    renderizar_fotograma,
    renderizar_video,
    tarjeta_suscripcion,
)


def _hay_color(arr, rgb, tolerancia=40):
    """Dice si algún píxel de la región está cerca del color rgb dado."""
    diferencia = np.abs(arr.astype(int) - np.array(rgb, dtype=int))
    return bool((diferencia.max(axis=2) <= tolerancia).any())


def _hay_color_en_banda(arr, rgb, y0, y1, tolerancia=40):
    """Dice si hay píxeles cerca de rgb en la banda vertical [y0, y1)."""
    return _hay_color(arr[y0:y1], rgb, tolerancia=tolerancia)


def test_parametros_video_v020():
    """El proyecto v0.2.0 especifica 45,0 s exactos, 1080×1920 y 30 fps."""
    assert ANCHO == 1080
    assert ALTO == 1920
    assert FPS == 30
    assert DURACION == 45.0
    assert SALIDA_DEFECTO == "wifi-es-luz-9x16-v020.mp4"


def test_primer_fotograma_con_simulacion_en_movimiento_no_portada():
    """En t=0 ya está la simulación del muro en movimiento (no portada estática)."""
    f0 = renderizar_fotograma(0.0)
    f05 = renderizar_fotograma(0.5)
    assert f0.shape == (ALTO, ANCHO, 3)
    assert f0.dtype == np.uint8

    # Debe haber ladrillo en el centro, luz amarilla a la izquierda y Wi-Fi a la derecha.
    assert _hay_color(f0[400:1450, 420:600], (0x8A, 0x44, 0x36))
    assert _hay_color(f0[400:1450, :420], (0xFF, 0xD2, 0x3F))
    assert _hay_color(f0[400:1450, 620:], (0xB3, 0x88, 0xFF))
    # La luz visible amarilla no cruza a la derecha del muro.
    assert not _hay_color(f0[580:920, 620:], (0xFF, 0xD2, 0x3F))

    # Entre t=0.0 s y t=0.5 s la simulación ya avanza (no es una portada congelada).
    diff = np.abs(f0[420:1400].astype(int) - f05[420:1400].astype(int))
    assert int((diff.max(axis=2) > 25).sum()) > 1500


def test_capas_fijas_desde_fotograma_cero():
    """Logo v2 en cabecera (y<112) y pastilla «Simulado con Python» (y≈130–200)."""
    dorado = (0xCC, 0xA7, 0x57)
    blanco = (0xF8, 0xF3, 0xEA)
    vino = (0x80, 0x00, 0x1E)
    for t in (0.0, 5.0, 15.0, 22.0, 27.0, 33.0, 39.0, 43.5):
        arr = renderizar_fotograma(t)
        assert _hay_color_en_banda(arr, vino, 0, 112), f"Sin cabecera vino en t={t}"
        assert _hay_color_en_banda(arr, blanco, 20, 95), f"Sin logo blanco en t={t}"
        assert _hay_color_en_banda(arr, dorado, 128, 192), f"Sin borde dorado de pastilla en t={t}"


def test_nucleo_tecnico_usa_codigo_real_de_fisica():
    """A t=22 s muestra E = h · c / λ y la línea real de fisica.py sobre la simulación."""
    assert ECUACION_ENERGIA == "E = h · c / λ"
    assert "lambda" not in ECUACION_ENERGIA
    lineas = extraer_fragmento_fisica()
    assert 1 <= len(lineas) <= 6
    assert "return H_J_S * C_M_S / longitud_onda_m / EV_J" in lineas

    arr = renderizar_fotograma(22.0)
    assert _hay_color(arr, (0xCC, 0xA7, 0x57))  # dorado ecuación/borde
    assert _hay_color(arr, (0xF4, 0x72, 0xB6))  # palabra clave return resaltada


def test_escenas_contraste_y_cambio():
    """Escalera con electrones azules (t=15 s), vidrio (t=27 s) y metal sin señal (t=33 s)."""
    arr_cambio = renderizar_fotograma(15.0)
    assert _hay_color(arr_cambio, (0x6E, 0xC6, 0xFF))  # electrones azules
    assert _hay_color(arr_cambio, (0xFF, 0xD2, 0x3F))  # luz visible 2,48 eV
    assert _hay_color(arr_cambio, (0xB3, 0x88, 0xFF))  # Wi-Fi

    arr_vidrio = renderizar_fotograma(27.0)
    assert _hay_color(arr_vidrio, (0x6E, 0xC6, 0xFF))  # azul vidrio
    assert _hay_color(arr_vidrio[330:1100, 500:], (0xFF, 0xD2, 0x3F))  # luz cruza el vidrio

    arr_metal = renderizar_fotograma(33.0)
    assert _hay_color(arr_metal, (0xC0, 0xC5, 0xCE))  # barra metálica
    assert _hay_color(arr_metal, (0xFF, 0x6B, 0x6B))  # X roja sin señal


def test_escena_para_cubre_los_45_segundos():
    """Cada instante de 0 a 45 s cae en la escena correspondiente del esqueleto."""
    muestras = [0.0, 2.9, 3.0, 9.9, 10.0, 19.9, 20.0, 23.9, 24.0, 29.9,
                30.0, 35.9, 36.0, 41.9, 42.0, 44.9]
    for t in muestras:
        funcion, t_local = escena_para(t)
        assert callable(funcion)
        assert t_local >= 0.0
        if t < 42.0:
            assert funcion is not tarjeta_suscripcion
        else:
            assert funcion is tarjeta_suscripcion


def test_tarjeta_final_solo_en_ultimos_tres_segundos():
    """El fondo vino #80001E de la tarjeta final aparece únicamente en 42–45 s."""
    vino = np.array([0x80, 0x00, 0x1E])
    dorado = (0xCC, 0xA7, 0x57)

    for t in (0.5, 5.0, 15.0, 22.0, 27.0, 33.0, 39.0):
        arr = renderizar_fotograma(t)
        # En la zona central (y=350..1500) el fondo dominante no es vino.
        cuerpo = arr[350:1500]
        frac_vino = float((np.abs(cuerpo.astype(int) - vino).max(axis=2) <= 15).mean())
        assert frac_vino < 0.05, f"Tarjeta vino filtrada en t={t} s ({frac_vino:.2%})"

    for t in (42.1, 43.5, 44.9):
        arr = renderizar_fotograma(t)
        cuerpo = arr[350:1500]
        frac_vino = float((np.abs(cuerpo.astype(int) - vino).max(axis=2) <= 15).mean())
        assert frac_vino > 0.75, f"Falta fondo vino en tarjeta final t={t} s ({frac_vino:.2%})"
        assert _hay_color_en_banda(arr, dorado, 550, 1250)


def test_sin_leyenda_inspirado_en_ningun_fotograma():
    """Ningún fotograma dibuja 'Inspirado en' ni referencias al autor original."""
    capturados = []

    def _espia_texto(surf, texto, *args, **kwargs):
        capturados.append(texto)
        return _orig_dibujar_texto(surf, texto, *args, **kwargs)

    def _espia_izq(surf, texto, *args, **kwargs):
        capturados.append(texto)
        return _orig_dibujar_izq(surf, texto, *args, **kwargs)

    _orig_dibujar_texto = dibujar_texto
    _orig_dibujar_izq = dibujar_texto_izquierda

    with patch("video_pygame.dibujar_texto", side_effect=_espia_texto), \
         patch("video_pygame.dibujar_texto_izquierda", side_effect=_espia_izq):
        for t in (0.0, 1.5, 5.0, 12.0, 16.0, 22.0, 27.0, 33.0, 39.0, 43.5):
            renderizar_fotograma(t)

    todo = "\n".join(capturados).lower()
    assert "inspirado" not in todo
    assert "physicsgene" not in todo


def _inspeccionar_mp4(ruta_mp4):
    """Ejecuta ffprobe y devuelve los metadatos de streams y formato."""
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of", "json",
            str(ruta_mp4),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def test_pipeline_audio_y_video_con_ffmpeg(tmp_path):
    """La música CC0 existe y el render produce H.264 1080×1920 30 fps con pista de audio."""
    assert obtener_ruta_musica().exists()
    muestra = tmp_path / "muestra.mp4"
    renderizar_video(salida=muestra, duracion=0.3, fps=FPS)
    info = _inspeccionar_mp4(muestra)
    streams = info["streams"]
    videos = [s for s in streams if s["codec_type"] == "video"]
    audios = [s for s in streams if s["codec_type"] == "audio"]
    assert len(videos) == 1
    assert len(audios) == 1
    assert videos[0]["codec_name"] == "h264"
    assert videos[0]["width"] == ANCHO
    assert videos[0]["height"] == ALTO
    assert videos[0]["r_frame_rate"] == "30/1"


def test_video_entregado_si_existe_cumple_spec():
    """Si wifi-es-luz-9x16-v020.mp4 existe, valida 45,0 s, 1080×1920, 30 fps y audio."""
    ruta_mp4 = RAIZ_REPO / SALIDA_DEFECTO
    if not ruta_mp4.exists():
        return
    info = _inspeccionar_mp4(ruta_mp4)
    duracion = float(info["format"]["duration"])
    assert abs(duracion - 45.0) < 0.08
    videos = [s for s in info["streams"] if s["codec_type"] == "video"]
    audios = [s for s in info["streams"] if s["codec_type"] == "audio"]
    assert len(videos) == 1 and len(audios) == 1
    assert videos[0]["codec_name"] == "h264"
    assert videos[0]["width"] == 1080
    assert videos[0]["height"] == 1920
    assert videos[0]["r_frame_rate"] == "30/1"
