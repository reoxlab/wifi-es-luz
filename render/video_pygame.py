"""Anima «Tu Wi-Fi es luz» v0.2.0 (esqueleto maestro 45 s) y mezcla audio CC0.

Render 2D headless con pygame + Pillow (Montserrat variable en pesos
Medium/SemiBold/Bold/ExtraBold) + ffmpeg a 1080×1920, 30 fps y 45,0 s exactos:
  0–3 s   Gancho en movimiento desde el fotograma 0.
  3–10 s  Referencia: 500 nm frente a 2,4 GHz (12,49 cm) y cociente ≈ 250 000.
 10–20 s  Cambio: escalera de energía (~2 eV); 2,48 eV vs 0,00001 eV.
 20–24 s  Núcleo técnico: E = h · c / λ y fragmento fijo de fisica.py.
 24–36 s  Contraste con la misma escala: vidrio (~9 eV) y metal (electrones libres).
 36–42 s  Veredicto sobre el resultado visible: 2,48 eV frente a 0,00001 eV.
 42–45 s  Tarjeta final única (fondo vino, ¡Suscríbete!, lema, @reoxlab).
"""

import argparse
from functools import lru_cache
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

RAIZ_REPO = Path(__file__).resolve().parent.parent
# Añade src/ al path para importar la física sin instalar el paquete.
sys.path.insert(0, str(RAIZ_REPO / "src"))

from wifi_es_luz.fisica import resumen_casos  # noqa: E402

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
SALIDA_DEFECTO = "wifi-es-luz-9x16-v020.mp4"

# Paleta institucional Reox Lab + colores físicos de las ondas.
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
FUENTES_MONO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
RUTA_FISICA = RAIZ_REPO / "src" / "wifi_es_luz" / "fisica.py"
RUTAS_LOGO = [
    RAIZ_REPO / "assets" / "logotipo-horizontal-v2-blanco.png",
    Path("/home/rixuko/logotipo-horizontal-v2-blanco.png"),
]
RUTAS_MUSICA = [
    RAIZ_REPO / "assets" / "heroic-age.mp3",
    Path("/home/rixuko/gravedad-planetas/assets/heroic-age.mp3"),
]

# Zonas seguras (9:16): cabecera + pastilla en y < 205; libres los 320 px
# inferiores (y >= 1600) y ~130 px del borde derecho inferior (x >= 950).
Y_CONTENIDO_MIN = 212
Y_CONTENIDO_MAX = 1580
X_DERECHA_SEGURA = 935

R = resumen_casos()

# Ecuación de la energía del fotón con el símbolo griego λ (U+03BB).
ECUACION_ENERGIA = "E = h · c / λ"

# Desfase inicial para que al tiempo t=0 la onda y los fotones ya estén en vuelo.
DESFASE_INICIO_S = 1.4


def _color(hexadecimal):
    """Convierte un color #RRGGBB en tupla RGB para pygame.

    Parámetros:
        hexadecimal: cadena de color en formato '#RRGGBB'.
    Devuelve:
        Tupla (R, G, B) de enteros entre 0 y 255.
    """
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _fmt_entero(valor):
    """Formatea un entero con espacio como separador de miles (estilo SI).

    Parámetros:
        valor: número entero o convertible a entero.
    Devuelve:
        Cadena formateada, por ejemplo '250 000'.
    """
    return f"{int(round(valor)):,}".replace(",", " ")


def _fmt_decimal(valor, decimales=2):
    """Formatea un número flotante usando coma decimal española.

    Parámetros:
        valor: número real a formatear.
        decimales: cantidad de cifras decimales fijas.
    Devuelve:
        Cadena con coma decimal, por ejemplo '2,48'.
    """
    return f"{valor:.{decimales}f}".replace(".", ",")


@lru_cache(maxsize=64)
def cargar_fuente_pil(tam, peso="Bold"):
    """Carga Montserrat-Variable.ttf con un peso tipográfico concreto vía Pillow.

    SDL2_ttf en pygame carga la instancia más fina de la fuente variable;
    Pillow permite seleccionar exactamente Medium, SemiBold, Bold o ExtraBold.

    Parámetros:
        tam: tamaño de fuente en píxeles.
        peso: nombre de la instancia ('Medium', 'SemiBold', 'Bold', 'ExtraBold').
    Devuelve:
        Objeto PIL.ImageFont.FreeTypeFont.
    """
    if Path(FUENTE).exists():
        fuente = ImageFont.truetype(FUENTE, tam)
        try:
            fuente.set_variation_by_name(peso.encode("ascii"))
        except Exception:
            pass
        return fuente
    return ImageFont.load_default()


@lru_cache(maxsize=None)
def cargar_fuente_mono(tam):
    """Devuelve una fuente monoespaciada legible para el bloque de código.

    Parámetros:
        tam: tamaño de fuente en puntos.
    Devuelve:
        Instancia pygame.font.Font monoespaciada.
    """
    for ruta in FUENTES_MONO:
        if Path(ruta).exists():
            return pygame.font.Font(ruta, tam)
    return pygame.font.SysFont("monospace", tam, bold=True)


@lru_cache(maxsize=512)
def _render_linea_surf(texto, tam, color, peso="Bold"):
    """Renderiza una línea de texto RGBA con Montserrat y la convierte a Surface.

    Parámetros:
        texto: cadena de una sola línea.
        tam: tamaño en píxeles.
        color: color '#RRGGBB'.
        peso: instancia tipográfica ('Medium', 'SemiBold', 'Bold', 'ExtraBold').
    Devuelve:
        Superficie pygame RGBA ajustada al texto.
    """
    fuente = cargar_fuente_pil(tam, peso=peso)
    # Medición precisa sin recortar descendentes ni acentos.
    izq, arr, der, abj = fuente.getbbox(texto or " ")
    w = max(1, der - izq + 6)
    h = max(1, abj - arr + 8)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dib = ImageDraw.Draw(img)
    dib.text((3 - izq, 4 - arr), texto, font=fuente, fill=(*_color(color), 255))
    return pygame.image.frombuffer(img.tobytes(), img.size, "RGBA").copy()


def _medir_texto_ancho(texto, tam, peso="Bold"):
    """Devuelve el ancho en píxeles de una cadena usando Montserrat en Pillow.

    Parámetros:
        texto: cadena de una línea.
        tam: tamaño de fuente en píxeles.
        peso: nombre de la instancia de peso.
    Devuelve:
        Ancho en píxeles (entero).
    """
    fuente = cargar_fuente_pil(tam, peso=peso)
    izq, _, der, _ = fuente.getbbox(texto or " ")
    return max(0, der - izq)


@lru_cache(maxsize=4)
def cargar_logo_v2(alto_objetivo=70):
    """Carga el logotipo horizontal v2 blanco, recorta sus márgenes y lo escala.

    Refuerza ligeramente la opacidad del símbolo R de circuito izquierdo para
    que sus trazos finos sigan viéndose nítidos tras reducirlo a la cabecera.

    Parámetros:
        alto_objetivo: altura deseada en píxeles tras el escalado proporcional.
    Devuelve:
        Superficie pygame RGBA escalada proporcionalmente.
    """
    ruta_logo = next((r for r in RUTAS_LOGO if r.exists()), None)
    if ruta_logo is None:
        raise FileNotFoundError("No se encontró logotipo-horizontal-v2-blanco.png")
    img = Image.open(ruta_logo).convert("RGBA")
    bbox = img.getbbox()
    if bbox is not None:
        pad = 4
        img = img.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(img.width, bbox[2] + pad),
            min(img.height, bbox[3] + pad),
        ))
    ancho_obj = max(1, int(round(img.width * alto_objetivo / img.height)))
    img = img.resize((ancho_obj, alto_objetivo), Image.Resampling.LANCZOS)
    arr = np.array(img, dtype=np.uint8)
    # Realza el canal alfa en la zona izquierda del icono R (trazo fino).
    limite_r = int(ancho_obj * 0.24)
    alpha_r = arr[:, :limite_r, 3].astype(np.float32)
    arr[:, :limite_r, 3] = np.clip(alpha_r * 2.1, 0, 255).astype(np.uint8)
    img_final = Image.fromarray(arr, mode="RGBA")
    return pygame.image.frombuffer(img_final.tobytes(), img_final.size, "RGBA").copy()


@lru_cache(maxsize=1)
def extraer_fragmento_fisica():
    """Lee src/wifi_es_luz/fisica.py y devuelve las líneas clave del núcleo técnico.

    Devuelve:
        Lista de 4 cadenas exactas de fisica.py (sin reescribir ni inventar):
        H_J_S, C_M_S, EV_J y la línea return de energia_foton_ev.
    """
    lineas = RUTA_FISICA.read_text(encoding="utf-8").splitlines()
    objetivos = (
        "H_J_S =",
        "C_M_S =",
        "EV_J =",
        "return H_J_S * C_M_S / longitud_onda_m / EV_J",
    )
    seleccion = []
    for prefijo in objetivos:
        for linea in lineas:
            limpia = linea.strip()
            if limpia.startswith(prefijo):
                seleccion.append(limpia)
                break
    return seleccion


def dividir_texto(texto, tam, ancho_max, peso="Bold"):
    """Divide un texto en líneas que quepan dentro de ancho_max píxeles.

    Parámetros:
        texto: cadena sin saltos de línea.
        tam: tamaño de fuente en píxeles.
        ancho_max: ancho máximo en píxeles por línea.
        peso: peso tipográfico para medir exactamente el ancho.
    Devuelve:
        Lista de líneas (cadenas).
    """
    palabras = texto.split()
    lineas, actual = [], ""
    for palabra in palabras:
        prueba = f"{actual} {palabra}".strip()
        if _medir_texto_ancho(prueba, tam, peso=peso) <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def dibujar_texto(surf, texto, tam, color, x_centro, y, ancho_max=960,
                  interlineado=1.22, negrita=None, peso=None):
    """Dibuja texto centrado en x_centro con ajuste automático de línea.

    Parámetros:
        surf: superficie pygame destino.
        texto: cadena a dibujar (admite saltos '\\n').
        tam: tamaño de fuente en píxeles.
        color: color en formato '#RRGGBB'.
        x_centro: coordenada x del centro horizontal.
        y: coordenada y superior del bloque.
        ancho_max: ancho máximo permitido en píxeles.
        interlineado: factor multiplicador entre líneas.
        negrita: booleano opcional heredado (elige Bold si True, SemiBold si False).
        peso: nombre explícito de instancia Montserrat ('Medium', 'SemiBold',
            'Bold', 'ExtraBold'). Si es None, se deduce de negrita/tam.
    Devuelve:
        Coordenada y justo debajo del bloque dibujado.
    """
    if peso is None:
        if negrita is True:
            peso = "Bold"
        elif negrita is False:
            peso = "SemiBold"
        else:
            peso = "Bold" if tam >= 36 else "Medium"

    yy = y
    for parrafo in texto.split("\n"):
        for linea in dividir_texto(parrafo, tam, ancho_max, peso=peso):
            img = _render_linea_surf(linea, tam, color, peso=peso)
            xx = x_centro - img.get_width() // 2
            surf.blit(img, (xx, yy))
            yy += int(tam * interlineado)
    return yy


def dibujar_texto_izquierda(surf, texto, tam, color, x, y, negrita=False, peso=None):
    """Dibuja una línea de texto alineada a la izquierda en (x, y).

    Parámetros:
        surf: superficie pygame destino.
        texto: cadena de una sola línea.
        tam: tamaño de fuente en píxeles.
        color: color en formato '#RRGGBB'.
        x, y: esquina superior izquierda.
        negrita: si es True, usa peso Bold (si peso es None).
        peso: peso explícito de Montserrat.
    Devuelve:
        Ancho en píxeles del texto dibujado.
    """
    if peso is None:
        peso = "Bold" if negrita else "SemiBold"
    img = _render_linea_surf(texto, tam, color, peso=peso)
    surf.blit(img, (x, y))
    return img.get_width()


def dibujar_panel(surf, rect, relleno="#1D1D23", borde=None, grosor_borde=3,
                  radio=22, alpha=238):
    """Dibuja un panel redondeado semitransparente para tarjetas de datos.

    Parámetros:
        surf: superficie pygame destino.
        rect: tupla (x, y, ancho, alto).
        relleno: color de fondo '#RRGGBB'.
        borde: color opcional del borde '#RRGGBB'.
        grosor_borde: grosor del contorno en píxeles.
        radio: radio de esquina en píxeles.
        alpha: opacidad del relleno (0–255).
    Devuelve:
        None.
    """
    x, y, w, h = rect
    capa = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(capa, (*_color(relleno), alpha), (0, 0, w, h), border_radius=radio)
    surf.blit(capa, (x, y))
    if borde is not None:
        pygame.draw.rect(surf, _color(borde), (x, y, w, h), grosor_borde, border_radius=radio)


@lru_cache(maxsize=1)
def fondo_laboratorio():
    """Genera el fondo fijo 1080×1920 con retícula sutil de laboratorio.

    Devuelve:
        Superficie pygame de 1080×1920 con fondo carbón #131315 y líneas tenues.
    """
    surf = pygame.Surface((ANCHO, ALTO))
    surf.fill(_color(FONDO))
    for x in range(0, ANCHO, 60):
        pygame.draw.line(surf, (25, 25, 31), (x, 0), (x, ALTO), 1)
    for y in range(0, ALTO, 60):
        pygame.draw.line(surf, (25, 25, 31), (0, y), (ANCHO, y), 1)
    return surf


def dibujar_capas_fijas(surf, es_tarjeta_final=False):
    """Dibuja las capas fijas Reox Lab presentes en todo el vídeo (0–45 s).

    Incluye:
      - Cabecera superior (y = 0..112) con el logotipo v2 gráfico (R de
        circuito + REOX LAB) desde el fotograma 0.
      - Pastilla «Simulado con Python» debajo de la cabecera (y = 132..182).

    Parámetros:
        surf: superficie pygame donde superponer las capas fijas.
        es_tarjeta_final: True en la tarjeta vino de 42–45 s para integrar
            la pastilla sobre el fondo vino #80001E.
    Devuelve:
        None.
    """
    if not es_tarjeta_final:
        pygame.draw.rect(surf, _color(VINO), (0, 0, ANCHO, 112))
        pygame.draw.line(surf, _color(DORADO), (0, 112), (ANCHO, 112), 2)

    logo = cargar_logo_v2(70)
    surf.blit(logo, ((ANCHO - logo.get_width()) // 2, 21))

    # Pastilla «Simulado con Python» en y = 132..182 (dentro de y ≈ 130–200).
    img_txt = _render_linea_surf("Simulado con Python", 25, BLANCO, peso="SemiBold")
    pw = img_txt.get_width() + 54
    ph = 50
    px = (ANCHO - pw) // 2
    py = 132
    pill = pygame.Surface((pw, ph), pygame.SRCALPHA)
    fondo_pill = (54, 0, 14, 228) if es_tarjeta_final else (24, 24, 30, 238)
    borde_pill = (*_color(DORADO), 215)
    pygame.draw.rect(pill, fondo_pill, (0, 0, pw, ph), border_radius=ph // 2)
    pygame.draw.rect(pill, borde_pill, (0, 0, pw, ph), 2, border_radius=ph // 2)
    surf.blit(pill, (px, py))
    surf.blit(img_txt, (px + (pw - img_txt.get_width()) // 2, py + (ph - img_txt.get_height()) // 2))


def dibujar_onda(surf, x0, x1, y_centro, amplitud, lambda_px, fase,
                 color, grosor=7, atenuar_hasta=None):
    """Dibuja una onda sinusoidal horizontal entre x0 y x1.

    Parámetros:
        surf: superficie pygame destino.
        x0, x1: límites horizontales en píxeles.
        y_centro: ordenada central de la onda.
        amplitud: amplitud pico en píxeles.
        lambda_px: longitud de onda en píxeles.
        fase: fase en radianes (avanza con el tiempo).
        color: color '#RRGGBB'.
        grosor: grosor del trazo en píxeles.
        atenuar_hasta: coordenada x donde la amplitud decae a 0 (absorción).
    Devuelve:
        None.
    """
    puntos = []
    for x in range(int(x0), int(x1) + 1, 4):
        amp = amplitud
        if atenuar_hasta is not None and x > atenuar_hasta - 130:
            frac = max(0.0, (atenuar_hasta - x) / 130.0)
            amp = amplitud * frac
        y = y_centro + amp * math.sin(2 * math.pi * (x - x0) / lambda_px + fase)
        puntos.append((x, y))
    if len(puntos) > 1:
        pygame.draw.lines(surf, _color(color), False, puntos, grosor)


def dibujar_paquetes(surf, x0, x1, y_centro, amplitud, lambda_px, fase,
                     color, t, n=4, radio=14, atenuar_hasta=None):
    """Dibuja paquetes luminosos (fotones) desplazándose a lo largo de la onda.

    Parámetros:
        surf: superficie pygame destino.
        x0, x1: extremos horizontales de la trayectoria.
        y_centro, amplitud, lambda_px, fase: parámetros de la onda base.
        color: color '#RRGGBB' del paquete.
        t: tiempo animado en segundos.
        n: número de paquetes simultáneos.
        radio: radio exterior del paquete en píxeles.
        atenuar_hasta: si se indica, reduce la amplitud cerca del muro.
    Devuelve:
        None.
    """
    for i in range(n):
        frac = (t * 0.24 + i / n) % 1.0
        x = x0 + frac * (x1 - x0)
        amp = amplitud
        r_act = radio
        if atenuar_hasta is not None and x > atenuar_hasta - 130:
            f_amp = max(0.0, (atenuar_hasta - x) / 130.0)
            amp = amplitud * f_amp
            r_act = max(4, int(radio * (0.4 + 0.6 * f_amp)))
        y = y_centro + amp * math.sin(2 * math.pi * (x - x0) / lambda_px + fase)
        pygame.draw.circle(surf, _color(color), (int(x), int(y)), r_act)
        pygame.draw.circle(surf, _color(BLANCO), (int(x), int(y)), max(2, r_act // 3))


def dibujar_muro(surf, x, y, ancho, alto, con_electrones=True,
                 y_absorcion=None, t_anim=0.0):
    """Dibuja un muro de ladrillo con electrones ligados y destello de absorción.

    Parámetros:
        surf: superficie pygame destino.
        x, y: esquina superior izquierda del muro.
        ancho, alto: dimensiones en píxeles.
        con_electrones: si es True, dibuja esferas azules de electrones.
        y_absorcion: ordenada opcional donde impacta la luz visible para
            mostrar ondas de absorción animadas en el borde izquierdo.
        t_anim: tiempo animado en segundos para el pulso de absorción.
    Devuelve:
        None.
    """
    pygame.draw.rect(surf, _color(LADRILLO_OSCURO), (x, y, ancho, alto), border_radius=8)
    alto_ladrillo = 48
    ancho_ladrillo = 88
    recorte_previo = surf.get_clip()
    surf.set_clip(pygame.Rect(x, y, ancho, alto))
    for fila, yy in enumerate(range(y, y + alto, alto_ladrillo)):
        desplazamiento = (ancho_ladrillo // 2) if fila % 2 else 0
        for xx in range(x - ancho_ladrillo + desplazamiento, x + ancho, ancho_ladrillo):
            pygame.draw.rect(
                surf,
                _color(LADRILLO),
                (xx + 3, yy + 3, ancho_ladrillo - 6, alto_ladrillo - 6),
                border_radius=4,
            )
    surf.set_clip(recorte_previo)

    if con_electrones:
        posiciones = [
            (0.24, 0.14), (0.74, 0.25), (0.42, 0.39),
            (0.22, 0.56), (0.72, 0.68), (0.48, 0.84),
        ]
        for fx, fy in posiciones:
            cx = int(x + fx * ancho)
            cy = int(y + fy * alto)
            pygame.draw.circle(surf, _color(AZUL), (cx, cy), 17)
            pygame.draw.circle(surf, _color(BLANCO), (cx, cy), 5)

    if y_absorcion is not None:
        pulso = (t_anim * 1.4) % 1.0
        r_halo = int(18 + 42 * pulso)
        alpha = int(205 * (1.0 - pulso))
        halo = pygame.Surface((r_halo * 2 + 4, r_halo * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*_color(AMARILLO), alpha), (r_halo + 2, r_halo + 2), r_halo, 4)
        surf.blit(halo, (x + 10 - r_halo - 2, int(y_absorcion) - r_halo - 2))
        pygame.draw.circle(surf, _color(AMARILLO), (x + 12, int(y_absorcion)), 14)
        pygame.draw.circle(surf, _color(BLANCO), (x + 12, int(y_absorcion)), 5)


def dibujar_telefono(surf, x, y, escala=1.0, con_senal=True, t_anim=0.0):
    """Dibuja un teléfono móvil con indicador de señal Wi-Fi o X roja sin señal.

    Parámetros:
        surf: superficie pygame destino.
        x, y: esquina superior izquierda del teléfono.
        escala: factor de escala del dibujo.
        con_senal: True muestra arcos lila pulsantes; False dibuja X roja.
        t_anim: tiempo animado en segundos para animar los arcos de señal.
    Devuelve:
        None.
    """
    ancho, alto = int(152 * escala), int(276 * escala)
    pygame.draw.rect(surf, _color("#24242B"), (x, y, ancho, alto), border_radius=20)
    pygame.draw.rect(surf, _color("#303039"), (x + 8, y + 8, ancho - 16, alto - 16), border_radius=14)
    pygame.draw.rect(surf, _color(DORADO if con_senal else ROJO), (x, y, ancho, alto), 3, border_radius=20)
    cx, cy = x + ancho // 2, y + int(alto * 0.44)
    color = _color(LILA) if con_senal else _color(ROJO)
    for i, radio in enumerate([24, 46, 68]):
        r_esc = int(radio * escala)
        activo = not con_senal or ((int(t_anim * 3.0) % 4) >= i)
        if activo:
            pygame.draw.arc(
                surf,
                color,
                (cx - r_esc, cy - r_esc, r_esc * 2, r_esc * 2),
                math.radians(225),
                math.radians(315),
                max(4, int(7 * escala)),
            )
    pygame.draw.circle(surf, color, (cx, cy), max(5, int(9 * escala)))
    if not con_senal:
        d = int(50 * escala)
        pygame.draw.line(surf, _color(ROJO), (cx - d, cy - d), (cx + d, cy + d), 10)
        pygame.draw.line(surf, _color(ROJO), (cx + d, cy - d), (cx - d, cy + d), 10)


def dibujar_simulacion_muro(surf, t_anim, oscurecer=0.0, compacto=False):
    """Dibuja la simulación principal del muro de ladrillo con luz y Wi-Fi.

    Se reutiliza en el gancho (0–3 s), como fondo vivo en el núcleo técnico
    (20–24 s) y como resultado visible en el veredicto (36–42 s). Respeta
    las zonas seguras: todo elemento clave queda dentro de x <= 930 y y < 1560.

    Parámetros:
        surf: superficie pygame destino.
        t_anim: tiempo continuo para animar ondas y fotones desde t=0.
        oscurecer: factor en [0, 1] para atenuar la simulación cuando va
            detrás de tarjetas de texto o código.
        compacto: si es True, centra el muro y las ondas en y = 550..1160
            para quedar despejado entre las tarjetas del veredicto.
    Devuelve:
        None.
    """
    if compacto:
        muro_x, muro_y, muro_w, muro_h = 435, 550, 145, 610
        y_luz, y_wifi, y_tel = 700, 1005, 865
    else:
        muro_x, muro_y, muro_w, muro_h = 435, 340, 145, 1140
        y_luz, y_wifi, y_tel = 640, 1130, 985

    dibujar_muro(surf, muro_x, muro_y, muro_w, muro_h, con_electrones=True,
                 y_absorcion=y_luz, t_anim=t_anim)

    fase = t_anim * 2.8
    # Luz visible (amarilla) choca y se absorbe en el muro.
    dibujar_onda(surf, 48, muro_x, y_luz, 44, 74, fase, AMARILLO, 7, atenuar_hasta=muro_x)
    dibujar_paquetes(surf, 48, muro_x, y_luz, 44, 74, fase, AMARILLO, t_anim, n=3,
                     atenuar_hasta=muro_x)
    # Wi-Fi (lila) atraviesa el muro hasta el teléfono.
    dibujar_onda(surf, 48, 760, y_wifi, 52, 290, fase * 0.55, LILA, 8)
    dibujar_paquetes(surf, 48, 760, y_wifi, 52, 290, fase * 0.55, LILA, t_anim, n=3)

    # Teléfono dentro de x <= 930 y y <= 1460 (fuera de zona segura derecha/inferior).
    dibujar_telefono(surf, 760, y_tel, escala=1.08, con_senal=True, t_anim=t_anim)

    if oscurecer > 0.0:
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((*_color(FONDO), int(255 * min(1.0, oscurecer))))
        surf.blit(velo, (0, 0))


# --- Escenas del esqueleto maestro (45,0 s exactos) ---

def escena_gancho(surf, t, tg):
    """0–3 s — Gancho: fenómeno en movimiento desde t=0 con pregunta en 1 línea.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 3) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    t_anim = tg + DESFASE_INICIO_S
    dibujar_simulacion_muro(surf, t_anim, oscurecer=0.0, compacto=False)

    # Pregunta grande en 1 sola línea encima de la simulación (sin código).
    dibujar_texto(
        surf,
        "¿Cómo atraviesa el Wi-Fi una pared si la luz no puede?",
        34,
        DORADO,
        ANCHO // 2,
        232,
        ancho_max=1020,
        interlineado=1.15,
        peso="Bold",
    )

    # Etiquetas simples y claras sobre las ondas (cero cifras en el gancho).
    dibujar_panel(surf, (66, 480, 290, 64), relleno="#1C1C22", borde=AMARILLO, grosor_borde=2, radio=16)
    dibujar_texto(surf, "LUZ VISIBLE", 28, AMARILLO, 211, 494, 270, 1.1, peso="Bold")

    dibujar_panel(surf, (66, 965, 220, 64), relleno="#1C1C22", borde=LILA, grosor_borde=2, radio=16)
    dibujar_texto(surf, "WI-FI", 28, LILA, 176, 979, 200, 1.1, peso="Bold")

    dibujar_panel(surf, (612, 480, 295, 64), relleno="#281619", borde=ROJO, grosor_borde=2, radio=16)
    dibujar_texto(surf, "ABSORBIDA", 28, ROJO, 760, 494, 275, 1.1, peso="Bold")

    dibujar_panel(surf, (612, 1320, 295, 64), relleno="#1F192B", borde=LILA, grosor_borde=2, radio=16)
    dibujar_texto(surf, "ATRAVIESA", 28, LILA, 760, 1334, 275, 1.1, peso="Bold")


def escena_referencia(surf, t, tg):
    """3–10 s — Referencia: 500 nm vs 2,4 GHz (12,49 cm) y cociente ≈ 250 000.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 7) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    dibujar_texto(surf, "MISMA RADIACIÓN, DISTINTA ESCALA", 44, BLANCO,
                  ANCHO // 2, 226, 980, 1.15, peso="ExtraBold")

    fase = (tg + DESFASE_INICIO_S) * 2.4

    # Panel 1: Luz visible 500 nm.
    dibujar_panel(surf, (56, 320, 968, 360), relleno="#1A1A21", borde=AMARILLO, grosor_borde=3, radio=24)
    dibujar_texto_izquierda(surf, "LUZ VISIBLE", 32, AMARILLO, 94, 350, peso="Bold")
    dibujar_texto_izquierda(surf, f"λ = {int(R['luz_nm'])} nm", 36, BLANCO, 725, 346, peso="ExtraBold")
    dibujar_onda(surf, 100, 980, 535, 52, 46, fase, AMARILLO, 6)
    dibujar_texto(surf, "Onda diminuta: medio micrómetro", 30, SUAVE,
                  ANCHO // 2, 616, 880, 1.15, peso="SemiBold")

    # Panel 2: Wi-Fi 2,4 GHz -> 12,49 cm.
    dibujar_panel(surf, (56, 720, 968, 370), relleno="#1A1A21", borde=LILA, grosor_borde=3, radio=24)
    dibujar_texto_izquierda(surf, "WI-FI · 2,4 GHz", 32, LILA, 94, 750, peso="Bold")
    dibujar_texto_izquierda(surf, f"λ = {_fmt_decimal(R['wifi_24_cm'])} cm", 36, BLANCO,
                            690, 746, peso="ExtraBold")
    dibujar_onda(surf, 100, 980, 935, 56, 420, fase * 0.45, LILA, 7)
    # Cota visual de una longitud de onda completa (100 a 520 px = 420 px).
    pygame.draw.line(surf, _color(DORADO), (100, 1022), (520, 1022), 4)
    pygame.draw.line(surf, _color(DORADO), (100, 1008), (100, 1036), 4)
    pygame.draw.line(surf, _color(DORADO), (520, 1008), (520, 1036), 4)
    dibujar_texto(surf, "una onda completa", 26, DORADO, 310, 1038, 360, 1.1, peso="SemiBold")

    # Cifra protagonista única del plano: el cociente calculado por fisica.py.
    cociente_redondeado = round(R["cociente_lambda_24"], -3)
    aparece = min(1.0, max(0.35, (t - 0.3) / 0.8))
    dibujar_panel(surf, (56, 1135, 968, 375), relleno="#211A1E", borde=DORADO,
                  grosor_borde=4, radio=26, alpha=int(242 * aparece))
    dibujar_texto(surf, "COCIENTE DE LONGITUDES DE ONDA", 28, SUAVE,
                  ANCHO // 2, 1175, 880, 1.15, peso="Bold")
    dibujar_texto(surf, f"≈ {_fmt_entero(cociente_redondeado)} veces", 80, DORADO,
                  ANCHO // 2, 1255, 920, 1.1, peso="ExtraBold")
    dibujar_texto(surf, "más larga la onda del Wi-Fi que la luz visible", 32, BLANCO,
                  ANCHO // 2, 1405, 880, 1.2, peso="SemiBold")


def escena_cambio(surf, t, tg):
    """10–20 s — Cambio: escalera de energía del muro (~2 eV); luz vs Wi-Fi.

    En la primera mitad (t < 4,8 s) el foco está en el fotón visible de
    2,48 eV que sube el peldaño (~2 eV) y se absorbe; en la segunda mitad
    (t >= 4,8 s) entra en primer plano el fotón de Wi-Fi (0,00001 eV) que no
    puede subir nada y atraviesa el muro.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 10) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    dibujar_texto(surf, "LA ESCALERA DE ENERGÍA DEL MURO", 43, BLANCO,
                  ANCHO // 2, 226, 980, 1.15, peso="ExtraBold")

    dibujar_panel(surf, (56, 320, 968, 865), relleno="#18181F", borde="#383846", grosor_borde=2, radio=26)

    y_base = 1005
    y_alto = 615
    pygame.draw.line(surf, _color(SUAVE), (120, y_base), (960, y_base), 8)
    pygame.draw.line(surf, _color(BLANCO), (120, y_alto), (960, y_alto), 8)
    pygame.draw.line(surf, _color(DORADO), (540, y_base), (540, y_alto), 5)
    dibujar_panel(surf, (395, 775, 290, 64), relleno="#24201A", borde=DORADO, grosor_borde=2, radio=16)
    dibujar_texto(surf, f"peldaño ~ {int(R['peldano_muro_ev'])} eV", 30, DORADO,
                  540, 790, 270, 1.1, peso="Bold")

    # Columna izquierda: fotón visible (2,48 eV) sube el peldaño y se absorbe.
    fase_luz = min(1.0, t / 2.2)
    y_elec_izq = int(y_base - 36 - fase_luz * (y_base - y_alto))
    pygame.draw.circle(surf, _color(AZUL), (265, y_elec_izq), 34)
    pygame.draw.circle(surf, _color(BLANCO), (265, y_elec_izq), 11)
    pygame.draw.line(surf, _color(AMARILLO), (265, y_base - 75), (265, y_alto + 55), 10)
    pygame.draw.polygon(
        surf,
        _color(AMARILLO),
        [(265, y_alto + 10), (238, y_alto + 62), (292, y_alto + 62)],
    )
    dibujar_texto(surf, "LUZ VISIBLE", 30, AMARILLO, 265, 370, 320, 1.1, peso="Bold")
    dibujar_texto(surf, f"{_fmt_decimal(R['luz_ev'])} eV", 52, BLANCO, 265, 425, 320, 1.1, peso="ExtraBold")
    dibujar_texto(surf, "Sube y se absorbe", 28, ROJO, 265, 1055, 320, 1.15, peso="Bold")

    # Columna derecha: el Wi-Fi aparece en el segundo sub-plano (t >= 4,2 s).
    if t >= 4.2:
        pulso_wifi = abs(math.sin(tg * 3.0)) * 18.0
        y_elec_der = y_base - 36 - int(pulso_wifi)
        pygame.draw.circle(surf, _color(AZUL), (805, y_elec_der), 34)
        pygame.draw.circle(surf, _color(BLANCO), (805, y_elec_der), 11)
        pygame.draw.line(surf, _color(LILA), (805, y_base - 75), (805, y_base - 130), 8)
        pygame.draw.polygon(
            surf,
            _color(LILA),
            [(805, y_base - 145), (784, y_base - 108), (826, y_base - 108)],
        )
        dibujar_texto(surf, "WI-FI · 2,4 GHz", 30, LILA, 805, 370, 340, 1.1, peso="Bold")
        dibujar_texto(surf, "0,00001 eV", 48, BLANCO, 805, 425, 340, 1.1, peso="ExtraBold")
        dibujar_texto(surf, "No sube · atraviesa", 28, LILA, 805, 1055, 340, 1.15, peso="Bold")
    else:
        pygame.draw.circle(surf, _color(AZUL), (805, y_base - 36), 34)
        pygame.draw.circle(surf, _color(BLANCO), (805, y_base - 36), 11)
        dibujar_texto(surf, "WI-FI · 2,4 GHz", 30, SUAVE, 805, 370, 340, 1.1, peso="Bold")

    if t < 4.8:
        dibujar_panel(surf, (56, 1225, 968, 255), relleno="#241E18", borde=AMARILLO, grosor_borde=3, radio=24)
        dibujar_texto(surf, f"Fotón visible: {_fmt_decimal(R['luz_ev'])} eV", 50, AMARILLO,
                      ANCHO // 2, 1270, 900, 1.15, peso="ExtraBold")
        dibujar_texto(surf, "Supera el peldaño (~2 eV) y queda absorbido en el muro.",
                      32, BLANCO, ANCHO // 2, 1365, 880, 1.2, peso="SemiBold")
    else:
        dibujar_panel(surf, (56, 1225, 968, 255), relleno="#1E1928", borde=LILA, grosor_borde=3, radio=24)
        dibujar_texto(surf, "Fotón de Wi-Fi: 0,00001 eV", 50, LILA,
                      ANCHO // 2, 1270, 900, 1.15, peso="ExtraBold")
        dibujar_texto(surf, "No puede excitar al electrón: atraviesa el muro sin freno.",
                      32, BLANCO, ANCHO // 2, 1365, 880, 1.2, peso="SemiBold")


def _dibujar_linea_codigo(surf, linea, fuente_mono, x, y):
    """Dibuja una línea de Python con resaltado sintáctico de alto contraste.

    Parámetros:
        surf: superficie pygame destino.
        linea: cadena de código Python sin recortar.
        fuente_mono: fuente monoespaciada cargada.
        x, y: coordenadas de inicio.
    Devuelve:
        Ancho total renderizado en píxeles.
    """
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?|\S|\s+", linea)
    xx = x
    palabras_clave = {"return", "def", "if", "is", "not", "None", "raise"}
    constantes = {"H_J_S", "C_M_S", "EV_J"}
    for tok in tokens:
        if tok in palabras_clave:
            col = "#F472B6"
        elif tok in constantes:
            col = DORADO
        elif re.match(r"^[0-9]", tok):
            col = VERDE
        elif tok in {"=", "*", "/"}:
            col = AZUL
        else:
            col = BLANCO
        img = fuente_mono.render(tok, True, _color(col))
        surf.blit(img, (xx, y))
        xx += img.get_width()
    return xx - x


def escena_nucleo_tecnico(surf, t, tg):
    """20–24 s — Núcleo técnico: E = h · c / λ y líneas reales de fisica.py.

    Sobre la simulación en movimiento oscurecida, muestra la ecuación como
    título y un fragmento FIJO de 4 líneas reales de src/wifi_es_luz/fisica.py,
    con letra grande y margen derecho amplio sin recortar nada.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 4) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    dibujar_simulacion_muro(surf, tg + DESFASE_INICIO_S, oscurecer=0.66, compacto=False)

    dibujar_texto(surf, "NÚCLEO TÉCNICO · ENERGÍA DEL FOTÓN", 32, SUAVE,
                  ANCHO // 2, 226, 960, 1.15, peso="Bold")
    dibujar_texto(surf, ECUACION_ENERGIA, 92, DORADO, ANCHO // 2, 298, 960, 1.1, peso="ExtraBold")

    panel_rect = (44, 470, 992, 650)
    dibujar_panel(surf, panel_rect, relleno="#17171D", borde=DORADO, grosor_borde=3, radio=24, alpha=244)
    pygame.draw.rect(surf, _color("#24242D"), (44, 470, 992, 68),
                     border_top_left_radius=24, border_top_right_radius=24)
    for idx, col in enumerate((VINO, DORADO, SUAVE)):
        pygame.draw.circle(surf, _color(col), (84 + idx * 32, 504), 10)
    dibujar_texto_izquierda(surf, "src/wifi_es_luz/fisica.py · energia_foton_ev",
                            24, SUAVE, 200, 490, peso="SemiBold")

    lineas_codigo = extraer_fragmento_fisica()
    fuente_mono = cargar_fuente_mono(31)
    y_cod = 600
    for idx, linea in enumerate(lineas_codigo):
        if idx == len(lineas_codigo) - 1:
            pygame.draw.rect(surf, _color("#26221B"), (62, y_cod - 12, 956, 68), border_radius=12)
            pygame.draw.rect(surf, _color(DORADO), (62, y_cod - 12, 6, 68), border_radius=3)
        _dibujar_linea_codigo(surf, linea, fuente_mono, 84, y_cod)
        y_cod += 110

    dibujar_panel(surf, (56, 1180, 968, 225), relleno="#191920", borde="#3A3A48", grosor_borde=2, radio=22)
    dibujar_texto(surf, "A mayor longitud de onda λ, menor energía E por fotón.",
                  36, BLANCO, ANCHO // 2, 1225, 880, 1.25, peso="Bold")
    dibujar_texto(surf, "Constantes exactas del SI en el repositorio.",
                  28, SUAVE, ANCHO // 2, 1340, 880, 1.2, peso="SemiBold")


def _dibujar_barra_escala(surf, x, y_base, alto_escala, max_ev, brecha_ev,
                          energia_luz_ev, color_brecha, etiqueta_brecha):
    """Dibuja una columna de energía con escala común 0–10 eV para el contraste.

    Parámetros:
        surf: superficie pygame destino.
        x: coordenada x izquierda de la columna de energía.
        y_base: coordenada y del nivel 0 eV.
        alto_escala: altura total en píxeles equivalente a max_ev.
        max_ev: tope superior de la escala en eV (10 eV).
        brecha_ev: brecha o umbral del material en eV (0 en metal).
        energia_luz_ev: energía del fotón visible (2,48 eV).
        color_brecha: color '#RRGGBB' para el umbral del material.
        etiqueta_brecha: texto corto sobre el nivel de brecha.
    Devuelve:
        None.
    """
    ancho_col = 236
    pygame.draw.rect(surf, _color("#1B1B24"), (x, y_base - alto_escala, ancho_col, alto_escala), border_radius=14)
    for ev in (0, 2, 4, 6, 8, 10):
        yy = int(y_base - (ev / max_ev) * alto_escala)
        pygame.draw.line(surf, _color("#3A3A4A"), (x - 10, yy), (x + ancho_col, yy), 2)
        dibujar_texto_izquierda(surf, f"{ev} eV", 21, SUAVE, x - 88, yy - 13, peso="SemiBold")

    if brecha_ev > 0:
        y_brecha = int(y_base - (brecha_ev / max_ev) * alto_escala)
        pygame.draw.rect(surf, _color("#1F2A36"), (x, y_brecha, ancho_col, y_base - y_brecha), border_radius=10)
        pygame.draw.line(surf, _color(color_brecha), (x - 8, y_brecha), (x + ancho_col + 8, y_brecha), 7)
        dibujar_texto(surf, etiqueta_brecha, 26, color_brecha, x + ancho_col // 2, y_brecha - 42,
                      260, 1.1, peso="Bold")
    else:
        # Electrones libres en la banda inferior (0 eV), etiqueta despejada arriba.
        pygame.draw.rect(surf, _color("#2C3038"), (x, y_base - 80, ancho_col, 80), border_radius=10)
        dibujar_texto(surf, etiqueta_brecha, 24, GRIS_METAL, x + ancho_col // 2, y_base - 220,
                      250, 1.1, peso="Bold")

    h_luz = int((energia_luz_ev / max_ev) * alto_escala)
    pygame.draw.rect(surf, _color(AMARILLO), (x + 26, y_base - h_luz, 62, h_luz), border_radius=8)
    dibujar_texto(surf, f"{_fmt_decimal(energia_luz_ev)} eV", 22, AMARILLO,
                  x + 158, y_base - h_luz + 24, 140, 1.1, peso="Bold")


def escena_vidrio(surf, t, tg):
    """24–30 s — Contraste (parte 1): Vidrio (brecha ~9 eV, misma escala).

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 6) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    dibujar_texto(surf, "CONTRASTE · VIDRIO", 46, AZUL,
                  ANCHO // 2, 226, 960, 1.15, peso="ExtraBold")

    dibujar_panel(surf, (46, 320, 446, 770), relleno="#181820", borde=AZUL, grosor_borde=3, radio=24)
    dibujar_texto(surf, "MISMA ESCALA (0–10 eV)", 27, SUAVE, 269, 354, 410, 1.1, peso="Bold")
    _dibujar_barra_escala(
        surf,
        x=168,
        y_base=1025,
        alto_escala=560,
        max_ev=10.0,
        brecha_ev=R["brecha_vidrio_ev"],
        energia_luz_ev=R["luz_ev"],
        color_brecha=AZUL,
        etiqueta_brecha=f"brecha ~ {int(R['brecha_vidrio_ev'])} eV",
    )

    dibujar_panel(surf, (514, 320, 520, 770), relleno="#181820", borde="#383846", grosor_borde=2, radio=24)
    dibujar_texto(surf, "VIDRIO", 36, BLANCO, 774, 354, 460, 1.1, peso="ExtraBold")
    vidrio_surf = pygame.Surface((96, 560), pygame.SRCALPHA)
    pygame.draw.rect(vidrio_surf, (*_color(AZUL), 75), (0, 0, 96, 560), border_radius=12)
    pygame.draw.rect(vidrio_surf, (*_color(AZUL), 220), (0, 0, 96, 560), 4, border_radius=12)
    surf.blit(vidrio_surf, (726, 445))

    fase = (tg + DESFASE_INICIO_S) * 2.8
    dibujar_onda(surf, 538, 1008, 600, 36, 68, fase, AMARILLO, 6)
    dibujar_paquetes(surf, 538, 1008, 600, 36, 68, fase, AMARILLO, tg + DESFASE_INICIO_S, n=3, radio=11)
    dibujar_onda(surf, 538, 1008, 865, 42, 230, fase * 0.55, LILA, 7)
    dibujar_paquetes(surf, 538, 1008, 865, 42, 230, fase * 0.55, LILA, tg + DESFASE_INICIO_S, n=3, radio=11)

    dibujar_panel(surf, (634, 672, 280, 50), relleno="#15151C", borde=AMARILLO, grosor_borde=2, radio=14, alpha=230)
    dibujar_texto(surf, "Transparente", 26, AMARILLO, 774, 683, 260, 1.1, peso="Bold")

    dibujar_panel(surf, (584, 938, 380, 50), relleno="#15151C", borde=LILA, grosor_borde=2, radio=14, alpha=230)
    dibujar_texto(surf, "El Wi-Fi también pasa", 26, LILA, 774, 949, 360, 1.1, peso="Bold")

    dibujar_panel(surf, (46, 1135, 988, 355), relleno="#19212A", borde=AZUL, grosor_borde=3, radio=26)
    dibujar_texto(surf, f"Brecha del vidrio: ~ {int(R['brecha_vidrio_ev'])} eV", 52, AZUL,
                  ANCHO // 2, 1180, 920, 1.1, peso="ExtraBold")
    dibujar_texto(surf, "Ni la luz visible llega: para tu Wi-Fi, el muro es una ventana.",
                  36, BLANCO, ANCHO // 2, 1285, 900, 1.25, peso="Bold")


def escena_metal(surf, t, tg):
    """30–36 s — Contraste (parte 2): Metal (electrones libres, refleja ambas).

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 6) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    dibujar_texto(surf, "CONTRASTE · METAL", 46, GRIS_METAL,
                  ANCHO // 2, 226, 960, 1.15, peso="ExtraBold")

    dibujar_panel(surf, (46, 320, 446, 770), relleno="#181820", borde=GRIS_METAL, grosor_borde=3, radio=24)
    dibujar_texto(surf, "MISMA ESCALA (0–10 eV)", 27, SUAVE, 269, 354, 410, 1.1, peso="Bold")
    _dibujar_barra_escala(
        surf,
        x=168,
        y_base=1025,
        alto_escala=560,
        max_ev=10.0,
        brecha_ev=0.0,
        energia_luz_ev=R["luz_ev"],
        color_brecha=GRIS_METAL,
        etiqueta_brecha="electrones libres",
    )

    dibujar_panel(surf, (514, 320, 520, 770), relleno="#181820", borde="#383846", grosor_borde=2, radio=24)
    dibujar_texto(surf, "METAL (ASCENSOR)", 34, GRIS_METAL, 774, 354, 480, 1.1, peso="ExtraBold")

    barra_x = 730
    pygame.draw.rect(surf, _color(GRIS_METAL), (barra_x, 445, 56, 560), border_radius=10)
    pygame.draw.rect(surf, _color(BLANCO), (barra_x + 10, 445, 12, 560), border_radius=6)

    fase = (tg + DESFASE_INICIO_S) * 2.8
    dibujar_onda(surf, 536, barra_x, 630, 30, 64, fase, AMARILLO, 6)
    dibujar_onda(surf, 536, barra_x, 860, 34, 185, fase * 0.55, LILA, 6)
    for y0, col in ((630, AMARILLO), (860, LILA)):
        pts = []
        for i in range(0, 194, 6):
            xx = barra_x - i
            yy = y0 - i * 0.42 + 18 * math.sin(i / 22.0 - fase)
            pts.append((xx, yy))
        pygame.draw.lines(surf, _color(col), False, pts, 5)

    # Teléfono detrás del metal sin señal (X roja), dentro de x <= 935.
    dibujar_telefono(surf, 815, 610, escala=0.75, con_senal=False, t_anim=tg)
    dibujar_texto(surf, "Refleja ambas", 24, GRIS_METAL, 622, 965, 195, 1.1, peso="Bold")

    dibujar_panel(surf, (46, 1135, 988, 355), relleno="#241B1E", borde=ROJO, grosor_borde=3, radio=26)
    dibujar_texto(surf, "Electrones libres: espejo para las dos ondas", 42, BLANCO,
                  ANCHO // 2, 1185, 900, 1.2, peso="ExtraBold")
    dibujar_texto(surf, "Por eso el metal brilla y la señal muere en el ascensor.",
                  34, ROJO, ANCHO // 2, 1320, 880, 1.2, peso="Bold")


def escena_veredicto(surf, t, tg):
    """36–42 s — Veredicto: responde la pregunta inicial sobre el resultado visible.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 6) s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.blit(fondo_laboratorio(), (0, 0))
    # Simulación centrada entre ambas tarjetas, claramente visible.
    dibujar_simulacion_muro(surf, tg + DESFASE_INICIO_S, oscurecer=0.16, compacto=True)

    dibujar_panel(surf, (56, 225, 968, 290), relleno="#181820", borde=DORADO, grosor_borde=3, radio=26, alpha=244)
    dibujar_texto(surf, "TU WI-FI ES LUZ.", 66, BLANCO, ANCHO // 2, 260, 900, 1.1, peso="ExtraBold")
    dibujar_texto(surf, "Y EL MURO, UNA VENTANA.", 54, LILA, ANCHO // 2, 375, 900, 1.12, peso="ExtraBold")

    dibujar_panel(surf, (56, 1195, 968, 335), relleno="#181820", borde=LILA, grosor_borde=3, radio=26, alpha=244)
    dibujar_texto(surf, "ENERGÍA POR FOTÓN", 28, SUAVE, ANCHO // 2, 1230, 860, 1.1, peso="Bold")
    dibujar_texto(surf, f"{_fmt_decimal(R['luz_ev'])} eV  frente a  0,00001 eV", 50, DORADO,
                  ANCHO // 2, 1295, 920, 1.15, peso="ExtraBold")
    dibujar_texto(surf, "Luz visible (absorbida)  vs  Wi-Fi 2,4 GHz (atraviesa)", 30, BLANCO,
                  ANCHO // 2, 1418, 880, 1.2, peso="SemiBold")


def tarjeta_suscripcion(surf, t, tg):
    """42–45 s — Tarjeta final única (3 s): fondo vino, ¡Suscríbete!, lema, @reoxlab.

    Solo aparece en los últimos 3 s del vídeo (42–45 s), nunca en medio.

    Parámetros:
        surf: superficie pygame destino.
        t: tiempo local en [0, 3] s.
        tg: tiempo global del vídeo en s.
    Devuelve:
        None.
    """
    surf.fill(_color(VINO))
    dibujar_onda(surf, 140, 940, 430, 34, 150, tg * 1.6, DORADO, 6)

    dibujar_texto(surf, "¡Suscríbete!", 104, DORADO, ANCHO // 2, 580, 960, 1.1, peso="ExtraBold")
    dibujar_texto(surf, "Ciencia y tecnología\nsin humo", 58, BLANCO,
                  ANCHO // 2, 815, 920, 1.25, peso="Bold")
    dibujar_texto(surf, "@reoxlab", 90, DORADO, ANCHO // 2, 1110, 960, 1.1, peso="ExtraBold")


ESCENAS = [
    (0.0, 3.0, escena_gancho),
    (3.0, 10.0, escena_referencia),
    (10.0, 20.0, escena_cambio),
    (20.0, 24.0, escena_nucleo_tecnico),
    (24.0, 30.0, escena_vidrio),
    (30.0, 36.0, escena_metal),
    (36.0, 42.0, escena_veredicto),
    (42.0, 45.0, tarjeta_suscripcion),
]


def escena_para(t):
    """Devuelve (función de escena, tiempo local) para un tiempo t en segundos.

    Parámetros:
        t: tiempo global del vídeo en segundos.
    Devuelve:
        Tupla (función, t_local) con el tiempo transcurrido en esa escena.
    """
    for inicio, fin, funcion in ESCENAS:
        if inicio <= t < fin:
            return funcion, t - inicio
    return tarjeta_suscripcion, max(0.0, t - 42.0)


def renderizar_fotograma(t):
    """Renderiza un fotograma completo (escena + capas fijas) como array RGB.

    Parámetros:
        t: tiempo global en segundos dentro de [0, 45.0].
    Devuelve:
        Array numpy uint8 de dimensiones (ALTO, ANCHO, 3) en orden RGB.
    """
    if not getattr(renderizar_fotograma, "_iniciado", False):
        pygame.init()
        renderizar_fotograma._iniciado = True
    surf = pygame.Surface((ANCHO, ALTO))
    funcion, t_local = escena_para(t)
    funcion(surf, t_local, t)
    dibujar_capas_fijas(surf, es_tarjeta_final=(funcion is tarjeta_suscripcion))
    return np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2))


def obtener_ruta_musica():
    """Devuelve la ruta al archivo de música CC0 disponible.

    Devuelve:
        Path existente de heroic-age.mp3.
    Lanza:
        FileNotFoundError si no se encuentra la pista en el repo ni en el respaldo.
    """
    ruta = next((r for r in RUTAS_MUSICA if r.exists()), None)
    if ruta is None:
        raise FileNotFoundError("No se encontró assets/heroic-age.mp3")
    return ruta


def renderizar_video(salida=SALIDA_DEFECTO, duracion=DURACION, fps=FPS):
    """Renderiza el vídeo completo y mezcla la pista de música CC0 en MP4 H.264/AAC.

    Parámetros:
        salida: ruta del archivo MP4 final.
        duracion: duración total en segundos (45,0 s por defecto).
        fps: fotogramas por segundo (30 por defecto).
    Devuelve:
        Path al archivo MP4 final generado.
    """
    pygame.init()
    ruta_salida = Path(salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    ruta_tmp = ruta_salida.with_suffix(".part.mp4")
    ruta_musica = obtener_ruta_musica()

    n_frames = int(round(duracion * fps))
    fade_out_inicio = max(0.0, duracion - 2.0)
    fade_out_dur = min(2.0, duracion)
    filtro_audio = (
        f"[1:a]atrim=0:{duracion:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d={min(1.0, duracion):.3f},"
        f"afade=t=out:st={fade_out_inicio:.3f}:d={fade_out_dur:.3f},"
        f"volume=0.45[a]"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{ANCHO}x{ALTO}", "-r", str(fps), "-i", "pipe:0",
        "-i", str(ruta_musica),
        "-filter_complex", filtro_audio,
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-t", f"{duracion:.3f}",
        str(ruta_tmp),
    ]

    proceso = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proceso.stdin is not None
    try:
        for frame in range(n_frames):
            t = frame / fps
            proceso.stdin.write(renderizar_fotograma(t).tobytes())
    finally:
        proceso.stdin.close()

    codigo = proceso.wait()
    if codigo != 0:
        raise RuntimeError(f"ffmpeg falló al renderizar el vídeo (código {codigo})")

    ruta_tmp.replace(ruta_salida)
    print(f"vídeo -> {ruta_salida} ({n_frames} fotogramas, {duracion:.1f} s)")
    return ruta_salida


def main():
    """Punto de entrada CLI: renderiza el vídeo MP4 o extrae fotogramas PNG.

    Parámetros CLI:
        --salida: ruta del MP4 de salida.
        --duracion: duración en segundos (45,0 s por defecto).
        --fps: fotogramas por segundo (30 por defecto).
        --fotogramas: tiempos en segundos separados por coma para guardar PNG.
    Devuelve:
        None.
    """
    parser = argparse.ArgumentParser(description="Render del vídeo wifi-es-luz v0.2.0.")
    parser.add_argument("--salida", default=SALIDA_DEFECTO)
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
            etiqueta = f"{t:g}".replace(".", "_")
            ruta = Path(f"fotograma-{etiqueta}s.png")
            pygame.image.save(pygame.surfarray.make_surface(
                np.transpose(arr, (1, 0, 2))), str(ruta))
            print(f"fotograma {t:g} s -> {ruta}")
        return

    renderizar_video(salida=args.salida, duracion=args.duracion, fps=args.fps)


if __name__ == "__main__":
    main()
