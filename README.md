# Tu Wi-Fi es luz — versión Reox Lab (v0.2.0)

Animación 2D (pygame + ffmpeg) que explica por qué el Wi-Fi atraviesa
una pared de ladrillo mientras la luz visible se absorbe. El modelo
físico, los supuestos y las referencias están documentados en
`docs/modelo.md`.

## El vídeo

- `wifi-es-luz-9x16-v020.mp4` — 1080×1920, 45,0 s exactos, 30 fps, H.264
  + pista de audio AAC (`assets/heroic-age.mp3`, CC0).
- Esqueleto maestro de 45 s con capas fijas en todo el vídeo: logotipo
  horizontal v2 (`REOX LAB`) en cabecera y pastilla «Simulado con Python».
- Texto completo en español en pantalla, unidades SI, una cifra por plano.

## Escenas

| Tiempo | Escena |
|---|---|
| 0–3 s | Gancho en movimiento desde t=0: muro, luz absorbida y Wi-Fi al teléfono |
| 3–10 s | Referencia: 500 nm frente a 2,4 GHz (12,49 cm) y cociente ≈ 250 000 |
| 10–20 s | Cambio: escalera de energía (~2 eV); 2,48 eV vs 0,00001 eV |
| 20–24 s | Núcleo técnico: `E = h · c / λ` y fragmento real de `fisica.py` |
| 24–36 s | Contraste con la misma escala: vidrio (~9 eV) y metal (electrones libres) |
| 36–42 s | Veredicto sobre el resultado visible: «Tu Wi-Fi es luz. Y el muro, una ventana.» |
| 42–45 s | Tarjeta final única: fondo vino `#80001E`, ¡Suscríbete!, lema y `@reoxlab` |

## Física

Ver `docs/modelo.md`. Resumen: el fotón visible lleva ~2,48 eV y sí
puede excitar los electrones del muro (~2 eV); el fotón de Wi-Fi lleva
~0,00001 eV y no puede. El vidrio tiene una brecha de ~9 eV que ni la
luz visible supera. El metal refleja por sus electrones libres.

## Uso

```bash
# Entorno (Magi): venv ~/venvs/wifi-es-luz (Python 3.11 + pygame)
~/venvs/wifi-es-luz/bin/python -m pytest tests/ -q
~/venvs/wifi-es-luz/bin/python render/video_pygame.py
# Fotogramas de verificación (sin renderizar el vídeo):
~/venvs/wifi-es-luz/bin/python render/video_pygame.py \
    --fotogramas "0,5,15,22,27,33,39,43.5"
```

## Estructura

```
src/wifi_es_luz/fisica.py   números (E = h·c/λ) y casos del vídeo
render/video_pygame.py      animación 2D headless + ffmpeg + audio CC0
assets/                     logotipo v2 y pista CC0 heroic-age.mp3
tests/                      tests de física + tests del render y vídeo
docs/modelo.md              física, números verificados, supuestos y referencia
```

## Marca

Marca Reox Lab: vino `#80001E`, dorado `#CCA757`, carbón `#131315`,
Montserrat, «Ciencia y tecnología sin humo».
