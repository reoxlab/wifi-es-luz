"""Anima «Tu Wi-Fi es luz» y envía RGB a ffmpeg en modo headless.

Animación 2D con pygame (sin narración: texto completo en español en
pantalla). Estructura narrativa del reel original de @physicsgene, con
diseño Reox Lab y con los números y ecuaciones que el original no tiene.
"""

import argparse
from functools import lru_cache
import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

# Añade src/ al path para importar la física sin instalar el paquete.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from wifi_es_luz.fisica import resumen_casos  # noqa: E402

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 55
FONDO = "#131315"
VINO = "#80001E"
DORADO = "#CCA757"
BLANCO = "#F8F3EA"
SUAVE = "#BFBBC4"
AMARILLO = "#FFD23F"   # luz visible
LILA = "#B388FF"       # Wi-Fi
AZUL = "#6EC6FF"       # electrones / vidrio
VERDE = "#7FE3B0"
GRIS_METAL = "#C0C5CE"
ROJO = "#FF6B6B"
LADRILLO = "#8A4436"
LADRILLO_OSCURO = "#6E3428"
FUENTE = "/home/rixuko/.fonts/Montserrat-Variable.ttf"

R = resumen_casos()

# Ecuación de la energía del fotón, tal como se muestra en pantalla.
# Usa el símbolo griego λ (U+03BB); la fuente Montserrat lo trae.
# No escribir la palabra "lambda": en pantalla se vería el nombre
# en letras en vez del símbolo.
ECUACION_ENERGIA = "E = h · c / λ"


def _color(hexadecimal):
    """Convierte un color #RRGGBB en tupla RGB para pygame."""
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=None)
def cargar_fuente(tam):
    """Devuelve una fuente Montserrat del tamaño pedido.

    Parámetros:
        tam: tamaño en puntos.
    Devuelve:
        pygame.font.Font con Montserrat, o la fuente por defecto si el
        archivo no existe en esta máquina.
    """
    if Path(FUENTE).exists():
        return pygame.font.Font(FUENTE, tam)
    return pygame.font.Font(None, tam)


def dividir_texto(texto, fuente, ancho_max):
    """Divide un texto en líneas que quepan en ancho_max píxeles.

    Parámetros:
        texto: cadena a dividir (sin saltos de línea).
        fuente: fuente pygame con la que se mide.
        ancho_max: ancho máximo en píxeles por línea.
    Devuelve:
        Lista de líneas (cadenas).
    """
    palabras = texto.split()
    lineas, actual = [], ""
    for palabra in palabras:
        prueba = f"{actual} {palabra}".strip()
        if fuente.size(prueba)[0] <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def dibujar_texto(surf, texto, tam, color, x_centro, y, ancho_max=960,
                  interlineado=1.25):
    """Dibuja un texto centrado en x_centro, con salto de línea automático.

    Parámetros:
        surf: superficie pygame donde dibujar.
        texto: texto (puede llevar saltos de línea con \n).
        tam: tamaño de fuente en puntos.
        color: color en formato #RRGGBB.
        x_centro: coordenada x del centro del bloque.
        y: coordenada y superior del bloque.
        ancho_max: ancho máximo del bloque en píxeles.
        interlineado: factor de interlineado.
    Devuelve:
        Coordenada y justo debajo del bloque dibujado.
    """
    fuente = cargar_fuente(tam)
    negrita = tam >= 48
    yy = y
    for parrafo in texto.split("\n"):
        for linea in dividir_texto(parrafo, fuente, ancho_max):
            img = fuente.render(linea, True, _color(color))
            xx = x_centro - img.get_width() // 2
            if negrita:
                # La fuente variable carga su instancia fina: engrosar
                # dibujando la misma linea con un pixel de desplazamiento.
                surf.blit(img, (xx - 1, yy))
                surf.blit(img, (xx + 1, yy))
            surf.blit(img, (xx, yy))
            yy += int(tam * interlineado)
    return yy


def cabecera(surf):
    """Dibuja la banda superior vino con la marca Reox Lab."""
    pygame.draw.rect(surf, _color(VINO), (0, 0, ANCHO, 104))
    fuente = cargar_fuente(64)
    img = fuente.render("REOX LAB", True, _color(BLANCO))
    surf.blit(img, (48, 18))
    fuente2 = cargar_fuente(30)
    img2 = fuente2.render("Ciencia y tecnología sin humo", True, _color(DORADO))
    surf.blit(img2, (ANCHO - 48 - img2.get_width(), 34))


def pie(surf, texto):
    """Dibuja el texto explicativo de la escena en la parte inferior."""
    dibujar_texto(surf, texto, 40, BLANCO, ANCHO // 2, ALTO - 300, 960, 1.3)


def dibujar_onda(surf, x0, x1, y_centro, amplitud, lambda_px, fase,
                 color, grosor=6, atenuar_hasta=None):
    """Dibuja una onda sinusoidal horizontal entre x0 y x1.

    Parámetros:
        surf: superficie pygame.
        x0, x1: extremos horizontales en píxeles.
        y_centro: altura central de la onda.
        amplitud: amplitud en píxeles.
        lambda_px: longitud de onda en píxeles.
        fase: fase en radianes (avanza con el tiempo para animar).
        color: color #RRGGBB.
        grosor: grosor de línea en píxeles.
        atenuar_hasta: si se da, la amplitud decae linealmente hasta 0
            al llegar a esa coordenada x (absorción en el muro).
    """
    puntos = []
    for x in range(int(x0), int(x1) + 1, 4):
        amp = amplitud
        if atenuar_hasta is not None and x > atenuar_hasta - 120:
            frac = max(0.0, (atenuar_hasta - x) / 120.0)
            amp = amplitud * frac
        y = y_centro + amp * math.sin(2 * math.pi * (x - x0) / lambda_px + fase)
        puntos.append((x, y))
    if len(puntos) > 1:
        pygame.draw.lines(surf, _color(color), False, puntos, grosor)


def dibujar_paquetes(surf, x0, x1, y_centro, amplitud, lambda_px, fase,
                     color, t, n=4, radio=13):
    """Dibuja puntos brillantes (paquetes de luz) sobre una onda.

    Parámetros:
        surf: superficie pygame.
        x0, x1: extremos horizontales de la onda.
        y_centro, amplitud, lambda_px, fase: como en dibujar_onda.
        color: color #RRGGBB de los paquetes.
        t: tiempo en segundos (los paquetes avanzan con él).
        n: número de paquetes.
        radio: radio de cada punto en píxeles.
    """
    for i in range(n):
        frac = ((t * 0.12 + i / n) % 1.0)
        x = x0 + frac * (x1 - x0)
        y = y_centro + amplitud * math.sin(2 * math.pi * (x - x0) / lambda_px + fase)
        pygame.draw.circle(surf, _color(color), (int(x), int(y)), radio)
        pygame.draw.circle(surf, _color(BLANCO), (int(x), int(y)), radio // 3)


def dibujar_muro(surf, x, y, ancho, alto, con_electrones=True):
    """Dibuja un muro de ladrillo con electrones azules dentro.

    Parámetros:
        surf: superficie pygame.
        x, y: esquina superior izquierda del muro.
        ancho, alto: tamaño en píxeles.
        con_electrones: si es True, dibuja esferas azules (electrones).
    """
    pygame.draw.rect(surf, _color(LADRILLO_OSCURO), (x, y, ancho, alto))
    alto_ladrillo = 46
    ancho_ladrillo = 86
    for fila, yy in enumerate(range(y, y + alto, alto_ladrillo)):
        desplazamiento = (ancho_ladrillo // 2) if fila % 2 else 0
        for xx in range(x - ancho_ladrillo + desplazamiento, x + ancho,
                        ancho_ladrillo):
            pygame.draw.rect(surf, _color(LADRILLO),
                             (xx + 3, yy + 3, ancho_ladrillo - 6,
                              alto_ladrillo - 6))
    if con_electrones:
        # Posiciones fijas (deterministas) para que no parpadeen.
        for i, (fx, fy) in enumerate([(0.2, 0.15), (0.7, 0.3), (0.45, 0.5),
                                      (0.15, 0.7), (0.8, 0.85), (0.5, 0.9)]):
            cx = int(x + fx * ancho)
            cy = int(y + fy * alto)
            pygame.draw.circle(surf, _color(AZUL), (cx, cy), 16)
            pygame.draw.circle(surf, _color(BLANCO), (cx, cy), 5)


def dibujar_telefono(surf, x, y, escala=1.0, con_senal=True):
    """Dibuja un teléfono con icono de Wi-Fi (o con X si no hay señal).

    Parámetros:
        surf: superficie pygame.
        x, y: esquina superior izquierda del teléfono.
        escala: factor de escala del dibujo.
        con_senal: si es False, el icono lleva una X roja (sin señal).
    """
    ancho, alto = int(150 * escala), int(280 * escala)
    pygame.draw.rect(surf, _color("#222226"),
                     (x, y, ancho, alto), border_radius=18)
    pygame.draw.rect(surf, _color("#2E2E33"),
                     (x + 8, y + 8, ancho - 16, alto - 16), border_radius=12)
    cx, cy = x + ancho // 2, y + int(alto * 0.42)
    color = _color(LILA) if con_senal else _color(ROJO)
    for i, radio in enumerate([26, 48, 70]):
        pygame.draw.arc(surf, color,
                        (cx - radio, cy - radio, radio * 2, radio * 2),
                        math.radians(225), math.radians(315), 7)
    pygame.draw.circle(surf, color, (cx, cy), 9)
    if not con_senal:
        pygame.draw.line(surf, _color(ROJO), (cx - 52, cy - 52),
                         (cx + 52, cy + 52), 10)
        pygame.draw.line(surf, _color(ROJO), (cx + 52, cy - 52),
                         (cx - 52, cy + 52), 10)


def dibujar_escalera(surf, x, y_base, ancho, peldaños, alto_peldaño,
                     color_linea=BLANCO):
    """Dibuja una escalera de niveles de energía.

    Parámetros:
        surf: superficie pygame.
        x: coordenada x izquierda de la escalera.
        y_base: coordenada y del peldaño más bajo.
        ancho: ancho total en píxeles.
        peldaños: número de peldaños.
        alto_peldaño: altura entre peldaños en píxeles.
        color_linea: color de las líneas.
    Devuelve:
        Lista con la altura y de cada peldaño (de abajo a arriba).
    """
    alturas = []
    paso = ancho // peldaños
    for i in range(peldaños):
        yy = y_base - i * alto_peldaño
        alturas.append(yy)
        pygame.draw.line(surf, _color(color_linea), (x + i * paso, yy),
                         (x + (i + 1) * paso, yy), 8)
        if i > 0:
            pygame.draw.line(surf, _color(color_linea),
                             (x + i * paso, yy + alto_peldaño),
                             (x + i * paso, yy), 6)
    return alturas


# --- Escenas: cada una recibe (surf, t_local, t_global) y dibuja un fotograma.

def escena_titulo(surf, t, tg):
    """Portada: título del vídeo."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "TU WI-FI", 150, BLANCO, ANCHO // 2, 420, 960, 1.05)
    dibujar_texto(surf, "ES LUZ", 150, LILA, ANCHO // 2, 600, 960, 1.05)
    dibujar_onda(surf, 120, 960, 900, 40, 90, tg * 2.0, AMARILLO, 6)
    dibujar_onda(surf, 120, 960, 1080, 46, 320, tg * 1.2, LILA, 6)
    dibujar_texto(surf, "¿Cómo atraviesa una pared\nsi la luz no puede?",
                  52, DORADO, ANCHO // 2, 1300, 900, 1.35)


def escena_muro(surf, t, tg):
    """La luz se queda fuera; el Wi-Fi atraviesa el muro y llega al teléfono."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EL MURO PARA LA LUZ.\nEL WI-FI PASA.",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    muro_x = 470
    dibujar_muro(surf, muro_x, 480, 140, 900)
    fase = tg * 2.2
    dibujar_onda(surf, 70, muro_x, 760, 42, 80, fase, AMARILLO, 7,
                 atenuar_hasta=muro_x)
    dibujar_paquetes(surf, 70, muro_x, 760, 42, 80, fase, AMARILLO, tg, n=3)
    dibujar_onda(surf, 70, 830, 1050, 48, 300, fase * 0.6, LILA, 7)
    dibujar_paquetes(surf, 70, 830, 1050, 48, 300, fase * 0.6, LILA, tg, n=3)
    dibujar_telefono(surf, 830, 880, escala=1.15, con_senal=True)
    dibujar_texto(surf, "LUZ VISIBLE", 36, AMARILLO, 270, 640, 400, 1.2)
    dibujar_texto(surf, "WI-FI", 36, LILA, 270, 930, 400, 1.2)
    pie(surf, "La misma radiación, dos suertes distintas:\nla luz se absorbe en el muro y el Wi-Fi lo atraviesa.")


def escena_longitudes(surf, t, tg):
    """Comparación de longitudes de onda: 0,5 micras frente a 12 cm."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "LA MISMA LUZ,\nMUCHO MÁS ESTIRADA",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    fase = tg * 2.0
    dibujar_texto(surf, "LUZ VISIBLE", 40, AMARILLO, ANCHO // 2, 470, 900, 1.2)
    dibujar_onda(surf, 90, 990, 640, 42, 46, fase, AMARILLO, 6)
    dibujar_texto(surf, "longitud de onda ~ 0,5 micras", 38, SUAVE,
                  ANCHO // 2, 740, 900, 1.2)
    dibujar_texto(surf, "WI-FI", 40, LILA, ANCHO // 2, 900, 900, 1.2)
    dibujar_onda(surf, 90, 990, 1080, 48, 430, fase * 0.5, LILA, 6)
    dibujar_texto(surf, "longitud de onda ~ 12 cm", 38, SUAVE,
                  ANCHO // 2, 1180, 900, 1.2)
    dibujar_texto(surf, "unas 100 000 veces\nmás larga", 72, DORADO,
                  ANCHO // 2, 1330, 960, 1.2)
    pie(surf, "De 4 a 12 cm frente a media milésima de milímetro:\nla onda del Wi-Fi es entre 80 000 y 250 000 veces más larga.")


def escena_ecuacion(surf, t, tg):
    """E = h·c / λ: la energía de cada paquete de luz."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "CADA PAQUETE LLEVA\nUNA ENERGÍA DISTINTA",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    dibujar_texto(surf, ECUACION_ENERGIA, 96, DORADO, ANCHO // 2, 480,
                  960, 1.2)
    dibujar_texto(surf, "a mayor longitud de onda,\nmenor energía por paquete",
                  42, SUAVE, ANCHO // 2, 660, 900, 1.3)
    # Tarjeta luz visible.
    pygame.draw.rect(surf, _color("#232328"), (90, 900, 900, 260),
                     border_radius=24)
    pygame.draw.rect(surf, _color(AMARILLO), (90, 900, 900, 260), 4,
                     border_radius=24)
    dibujar_texto(surf, "LUZ · 500 nm", 48, AMARILLO, ANCHO // 2, 940, 800, 1.2)
    dibujar_texto(surf, "E ~ 2,48 eV", 64, BLANCO, ANCHO // 2, 1020, 800, 1.2)
    # Tarjeta Wi-Fi.
    pygame.draw.rect(surf, _color("#232328"), (90, 1220, 900, 260),
                     border_radius=24)
    pygame.draw.rect(surf, _color(LILA), (90, 1220, 900, 260), 4,
                     border_radius=24)
    dibujar_texto(surf, "WI-FI · 2,4 GHz", 48, LILA, ANCHO // 2, 1260, 800, 1.2)
    dibujar_texto(surf, "E ~ 0,00001 eV", 64, BLANCO, ANCHO // 2, 1340, 800, 1.2)
    pie(surf, "El paquete de Wi-Fi lleva unas 250 000 veces\nmenos energía que el de luz visible.")


def escena_electrones(surf, t, tg):
    """El electrón solo toma el paquete que lo sube un peldaño."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EL MURO ESTÁ LLENO\nDE ELECTRONES",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    alturas = dibujar_escalera(surf, 180, 1150, 720, 3, 220)
    # Electrón en el peldaño bajo.
    pygame.draw.circle(surf, _color(AZUL), (300, alturas[0] - 30), 34)
    pygame.draw.circle(surf, _color(BLANCO), (300, alturas[0] - 30), 11)
    # La luz visible sí sube el peldaño (flecha amarilla).
    pygame.draw.line(surf, _color(AMARILLO), (300, alturas[0] - 70),
                     (300, alturas[1] + 40), 8)
    pygame.draw.polygon(surf, _color(AMARILLO),
                        [(300, alturas[1] - 10), (272, alturas[1] + 42),
                         (328, alturas[1] + 42)])
    dibujar_texto(surf, "LUZ: 2,48 eV", 40, AMARILLO, 300, 560, 400, 1.2)
    # El Wi-Fi no llega (flecha lila corta, rebotada).
    pygame.draw.line(surf, _color(LILA), (700, alturas[0] - 70),
                     (700, alturas[0] - 160), 8)
    pygame.draw.polygon(surf, _color(LILA),
                        [(700, alturas[0] - 60), (676, alturas[0] - 110),
                         (724, alturas[0] - 110)])
    dibujar_texto(surf, "WI-FI: 0,00001 eV", 40, LILA, 700, 560, 500, 1.2)
    dibujar_texto(surf, "peldaño ~ 2 eV", 36, SUAVE, ANCHO // 2, 1260, 800, 1.2)
    pie(surf, "Solo se absorbe el paquete con energía suficiente\npara subir al electrón un peldaño: la luz sí, el Wi-Fi no.")


def escena_vidrio(surf, t, tg):
    """En el vidrio los peldaños son tan altos que ni la luz sube."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EN EL VIDRIO, LOS\nPELDAÑOS SON ALTÍSIMOS",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    alturas = dibujar_escalera(surf, 180, 1080, 720, 2, 380)
    pygame.draw.circle(surf, _color(AZUL), (300, alturas[0] - 30), 34)
    pygame.draw.circle(surf, _color(BLANCO), (300, alturas[0] - 30), 11)
    pygame.draw.line(surf, _color(AMARILLO), (300, alturas[0] - 70),
                     (300, alturas[0] - 200), 8)
    pygame.draw.polygon(surf, _color(AMARILLO),
                        [(300, alturas[0] - 190), (276, alturas[0] - 140),
                         (324, alturas[0] - 140)])
    dibujar_texto(surf, "brecha del vidrio ~ 9 eV", 44, AZUL,
                  ANCHO // 2, 560, 900, 1.2)
    dibujar_texto(surf, "ni la luz visible (2,48 eV)\nllega tan alto",
                  44, SUAVE, ANCHO // 2, 1180, 900, 1.3)
    dibujar_texto(surf, "PARA TU WI-FI,\nEL MURO ES UNA VENTANA",
                  64, DORADO, ANCHO // 2, 1420, 960, 1.2)
    pie(surf, "Por eso ves a través de una ventana: ni la luz\ntiene energía para excitar sus electrones.")


def escena_metal(surf, t, tg):
    """El metal refleja las dos ondas: electrones libres (modelo de Drude)."""
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "EL METAL ES\nLO CONTRARIO",
                  64, BLANCO, ANCHO // 2, 150, 960, 1.2)
    barra_x = 560
    pygame.draw.rect(surf, _color(GRIS_METAL), (barra_x, 480, 70, 900),
                     border_radius=10)
    pygame.draw.rect(surf, _color(BLANCO), (barra_x + 12, 480, 14, 900),
                     border_radius=7)
    fase = tg * 2.2
    # Ondas incidentes (izquierda) y reflejadas en V.
    dibujar_onda(surf, 70, barra_x, 700, 36, 80, fase, AMARILLO, 6)
    dibujar_onda(surf, 70, barra_x, 1080, 40, 300, fase * 0.6, LILA, 6)
    # El reflejo sale de la barra en V poco pronunciada: sube con
    # pendiente suave para separarse de la onda incidente sin cruzarla.
    for (y0, color, lam) in [(700, AMARILLO, 80), (1080, LILA, 300)]:
        puntos = []
        for i in range(0, 430, 6):
            x = barra_x - i
            y = y0 - i * 0.25 + 24 * math.sin(i / 30.0 - fase)
            puntos.append((x, y))
        pygame.draw.lines(surf, _color(color), False, puntos, 5)
    dibujar_telefono(surf, 700, 880, escala=1.15, con_senal=False)
    dibujar_texto(surf, "electrones libres:\ndevuelven las dos ondas",
                  40, SUAVE, ANCHO // 2, 1420, 900, 1.3)
    pie(surf, "Por eso el metal brilla... y tu señal\nmuere dentro de un ascensor.")


def tarjeta_suscripcion(surf):
    """Tarjeta final de suscripción (regla permanente 2026-12-03).

    Corta, solo al final del vídeo, nunca en medio de la explicación:
    nombre del canal, cuenta y lema. Sin voz genérica: el vídeo sigue
    sin narración (texto en pantalla).

    Parámetros:
        surf: superficie pygame donde dibujar.
    """
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "REOX LAB", 150, BLANCO, ANCHO // 2, 500, 960, 1.05)
    dibujar_texto(surf, "@reoxlab", 96, DORADO, ANCHO // 2, 820, 960, 1.2)
    dibujar_texto(surf, "Ciencia y tecnología sin humo", 52, DORADO,
                  ANCHO // 2, 1080, 960, 1.2)
    dibujar_texto(surf, "Suscríbete para más ciencia", 44, SUAVE,
                  ANCHO // 2, 1250, 960, 1.2)


def escena_cierre(surf, t, tg):
    """Cierre con el veredicto y el lema; últimos 3 s, tarjeta de suscripción.

    Parámetros:
        surf, t, tg: como en las demás escenas; t es el tiempo local
        de la escena (0-6 s). A partir de t = 3 s se muestra la tarjeta
        de suscripción en vez del veredicto.
    """
    if t >= 3:
        tarjeta_suscripcion(surf)
        return
    surf.fill(_color(FONDO))
    cabecera(surf)
    dibujar_texto(surf, "TU WI-FI ES LUZ.", 88, BLANCO, ANCHO // 2, 480, 960,
                  1.15)
    dibujar_texto(surf, "Y EL MURO,\nUNA VENTANA.", 88, LILA, ANCHO // 2, 700,
                  960, 1.15)
    dibujar_onda(surf, 120, 960, 1080, 40, 300, tg * 1.2, LILA, 6)
    dibujar_telefono(surf, 465, 1180, escala=1.0, con_senal=True)
    dibujar_texto(surf, "Ciencia y tecnología sin humo", 52, DORADO,
                  ANCHO // 2, 1560, 960, 1.2)
    dibujar_texto(surf, "Inspirado en el reel de @physicsgene", 30, SUAVE,
                  ANCHO // 2, 1680, 960, 1.2)
    dibujar_texto(surf, "Animación con Python y pygame", 30, SUAVE,
                  ANCHO // 2, 1760, 960, 1.2)


ESCENAS = [
    (0, 4, escena_titulo),
    (4, 11, escena_muro),
    (11, 18, escena_longitudes),
    (18, 26, escena_ecuacion),
    (26, 34, escena_electrones),
    (34, 41, escena_vidrio),
    (41, 49, escena_metal),
    (49, 55, escena_cierre),
]


def escena_para(t):
    """Devuelve (función de escena, tiempo local) para un tiempo t en segundos.

    Parámetros:
        t: tiempo global en segundos.
    Devuelve:
        Tupla (función, t_local) con el tiempo desde el inicio de la escena.
    """
    for inicio, fin, funcion in ESCENAS:
        if inicio <= t < fin:
            return funcion, t - inicio
    return escena_cierre, t - 49


def renderizar_fotograma(t):
    """Renderiza un fotograma para el tiempo t y lo devuelve como array RGB.

    Parámetros:
        t: tiempo en segundos.
    Devuelve:
        Array numpy (ALTO, ANCHO, 3) uint8 con el fotograma.
    """
    # pygame se inicializa una sola vez: llamarlo en cada fotograma
    # hacia el render inutilmente lento.
    if not getattr(renderizar_fotograma, "_iniciado", False):
        pygame.init()
        renderizar_fotograma._iniciado = True
    surf = pygame.Surface((ANCHO, ALTO))
    funcion, t_local = escena_para(t)
    funcion(surf, t_local, t)
    return np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2))


def main():
    """Punto de entrada: renderiza el vídeo o extrae fotogramas PNG."""
    parser = argparse.ArgumentParser(description="Render del vídeo wifi-es-luz.")
    parser.add_argument("--salida", default="wifi-es-luz-9x16.mp4")
    parser.add_argument("--duracion", type=float, default=DURACION)
    parser.add_argument("--fps", type=int, default=FPS)
    parser.add_argument("--fotogramas", default="",
                        help="tiempos en segundos separados por coma; "
                             "extrae PNGs en vez de renderizar el vídeo")
    args = parser.parse_args()

    if args.fotogramas:
        pygame.init()
        for texto_t in args.fotogramas.split(","):
            t = float(texto_t)
            arr = renderizar_fotograma(t)
            ruta = Path(f"fotograma-{t:.0f}s.png")
            pygame.image.save(pygame.surfarray.make_surface(
                np.transpose(arr, (1, 0, 2))), str(ruta))
            print(f"fotograma {t:.0f} s -> {ruta}")
        return

    n_frames = int(args.duracion * args.fps)
    proceso = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{ANCHO}x{ALTO}", "-r", str(args.fps), "-i", "-",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        args.salida,
    ], stdin=subprocess.PIPE)
    for frame in range(n_frames):
        t = frame / args.fps
        proceso.stdin.write(renderizar_fotograma(t).tobytes())
    proceso.stdin.close()
    proceso.wait()
    print(f"vídeo -> {args.salida} ({n_frames} fotogramas)")


if __name__ == "__main__":
    main()
