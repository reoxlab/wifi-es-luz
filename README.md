# Tu Wi-Fi es luz — versión Reox Lab

Animación 2D (pygame, sin OpenFOAM: aquí no hay flujo que simular) del
reel de @physicsgene «Your Wi-Fi is made of light»
(Instagram Df2VPN9RbqS, 17 nov 2026).

## El vídeo

- `wifi-es-luz-9x16.mp4` — 1080×1920, 55 s, 30 fps, sin audio.
- Misma estructura narrativa del original, con diseño Reox Lab y con
  los números y ecuaciones que el original no tiene: `E = h·c/λ`,
  luz de 500 nm → 2,48 eV, Wi-Fi de 2,4 GHz → 0,00001 eV, brecha del
  vidrio ~9 eV.
- Texto completo en español en pantalla (sin narración: no había
  grabación de voz disponible para este proyecto).

## Escenas

| Tiempo | Escena |
|---|---|
| 0–4 s | Portada: «Tu Wi-Fi es luz» |
| 4–11 s | El muro para la luz; el Wi-Fi pasa hasta el teléfono |
| 11–18 s | Longitudes de onda: ~0,5 µm frente a ~12 cm |
| 18–26 s | Ecuación E = h·c/λ y energías por paquete |
| 26–34 s | Escalera de energía: el electrón solo toma el paquete que sube |
| 34–41 s | Vidrio: brecha ~9 eV, ni la luz llega; el muro es una ventana |
| 41–49 s | Metal: electrones libres, refleja las dos; señal muerta en el ascensor |
| 49–55 s | Cierre: «Tu Wi-Fi es luz. Y el muro, una ventana.» |

## Física

Ver `docs/modelo.md`. Resumen: el fotón visible lleva ~2,48 eV y sí
puede excitar los electrones del muro (~2 eV); el fotón de Wi-Fi lleva
~0,00001 eV y no puede. El vidrio tiene una brecha de ~9 eV que ni la
luz visible supera. El metal refleja por sus electrones libres.

## Uso

```bash
# Entorno (Magi): venv ~/venvs/wifi-es-luz (Python 3.11 + pygame)
~/venvs/wifi-es-luz/bin/python -m pytest tests/ -q
PYTHONPATH=src:render ~/venvs/wifi-es-luz/bin/python render/video_pygame.py
# Fotogramas de verificación (sin renderizar el vídeo):
PYTHONPATH=src:render ~/venvs/wifi-es-luz/bin/python render/video_pygame.py \
    --fotogramas "2,7,14,22,30,37,45,52"
```

## Estructura

```
src/wifi_es_luz/fisica.py   números (E = h·c/λ) y casos del vídeo
render/video_pygame.py      animación 2D headless + ffmpeg
tests/                      11 tests de física + 7 tests del render
docs/modelo.md              física, números verificados, supuestos
```

## Licencia y crédito

Inspirado en el reel de @physicsgene. Marca Reox Lab: vino #80001E,
dorado #CCA757, carbón #131315, Montserrat, «Ciencia y tecnología sin
humo».
