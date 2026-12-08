# SPEC — Tu Wi-Fi es luz v0.2.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `wifi-es-luz` v0.1.1 a v0.2.0. La v0.1.1 NO cumple el
esqueleto maestro (guía de marca §2.3): dura 55 s, es muda, abre con
una portada estática de 4 s y lleva leyenda de crédito al autor
original. La física y los números medidos NO cambian: son los de
`docs/modelo.md` y `src/wifi_es_luz/fisica.py` (ya verificados).
El texto de publicación se conserva tal cual
(`~/workspace/reoxlab/wifi-es-luz-texto-publicacion.md` en la VM;
copia en `texto-publicacion.md` del repo).

Repo: `/home/rixuko/wifi-es-luz/repo` (rama `dev`, remoto
`origin` Gitea `fpena/wifi-es-luz`). Entorno Magi:
`~/venvs/wifi-es-luz/bin/python` (Python 3.11 + pygame).
Fuente: `/home/rixuko/.fonts/Montserrat-Variable.ttf`.
Logo v2: `/home/rixuko/logotipo-horizontal-v2-blanco.png`.
Música CC0: reutilizar `heroic-age.mp3` (la misma pista CC0 de los
demás vídeos Reox Lab; hay copia en
`/home/rixuko/gravedad-planetas/assets/heroic-age.mp3`): copiarla a
`assets/heroic-age.mp3` dentro del repo.

## Entrega

- Vídeo: `wifi-es-luz-9x16-v020.mp4`, **45,0 s exactos**, 1080×1920,
  30 fps, h264, **con pista de audio real** (música CC0, sin voz
  genérica, sin narración).
- Español en pantalla, unidades SI, **una cifra por plano**.
- Sin leyenda de crédito al autor original en el vídeo ni en
  ninguna pastilla (la fuente queda solo en `docs/modelo.md` y en
  el README interno).
- Toda función nueva o tocada lleva comentario/docstring en español
  (qué hace, parámetros, qué devuelve, lo no obvio). Regla vigente.
- Tests en verde (`~/venvs/wifi-es-luz/bin/python -m pytest tests/ -q`).
- Commit en `dev` + push a `origin/dev`. Al terminar, informe con
  HEAD, tests, md5 del vídeo y números medidos.

## Esqueleto maestro (45 s, guía §2.3) — fases obligatorias

Capas fijas en todo el vídeo: logo v2 (gráfico, no solo texto) en
cabecera desde el fotograma 0 junto a `REOX LAB`; pastilla
«Simulado con Python» bajo la cabecera (y ≈ 130–200); simulación a
cuadro completo 9:16, paneles grandes, sin aire vacío; música CC0;
zonas seguras: libres los ~180 px superiores, ~320 px inferiores y
~130 px del borde derecho inferior.

1. **0–3 s — Gancho:** el fenómeno YA en movimiento desde el
   fotograma 0. Un muro de ladrillo; la luz visible (amarilla) choca
   y se absorbe; la onda Wi-Fi (lila) lo atraviesa hasta el teléfono.
   Pregunta en grande encima (1 línea): «¿Cómo atraviesa el Wi-Fi
   una pared si la luz no puede?». Cero código. Nada de portada
   estática.
2. **3–10 s — Referencia:** se señalan las dos ondas con su longitud
   de onda: luz visible 500 nm frente a Wi-Fi 2,4 GHz, 12,49 cm.
   Una cifra por plano: el cociente calculado por `fisica.py`
   (≈ 250 000 veces más larga).
3. **10–20 s — Cambio:** la escalera de energía del muro. El fotón
   visible lleva 2,48 eV, sube el peldaño (~2 eV) y se queda
   absorbido; el fotón de Wi-Fi lleva 0,00001 eV y no puede subir
   nada: atraviesa el muro.
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real, letra grande, sin
   recortar a la derecha. Usar estas líneas de
   `src/wifi_es_luz/fisica.py` (tal cual, sin reescribirlas):
   `E = h · c / λ` como título y el cuerpo de `energia_foton_ev`
   (la línea `return H_J_S * C_M_S / longitud_onda_m / EV_J`).
   El archivo completo queda en el repo y enlazado en la descripción.
5. **24–36 s — Contraste:** dos casos con la misma escala. Vidrio:
   brecha ~9 eV, ni la luz visible llega, transparente; el Wi-Fi
   pasa («el muro es una ventana»). Metal: electrones libres,
   refleja las dos ondas; señal muerta en el ascensor.
6. **36–42 s — Veredicto:** se responde la pregunta inicial sobre
   el resultado visible: «Tu Wi-Fi es luz. Y el muro, una ventana.»
   Cifra principal: 2,48 eV frente a 0,00001 eV.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E`, «¡Suscríbete!» en dorado, lema «Ciencia y tecnología
   sin humo» en blanco, `@reoxlab` en dorado. Solo al final, nunca
   en medio.

## Números (NO cambian; todos salen de `src/wifi_es_luz/fisica.py`)

- Luz visible (verde, 500 nm): **2,48 eV**.
- Wi-Fi 2,4 GHz (12,49 cm): **0,00001 eV** (≈ 9,93 µeV).
- Wi-Fi 5 GHz (6,00 cm): 20,68 µeV (solo si cabe sin romper la
  regla de una cifra por plano; si no cabe, se omite).
- Brecha del vidrio: **~9 eV**. Peldaño del muro: **~2 eV**.
- Cociente de longitudes de onda (2,4 GHz frente a 500 nm):
  **≈ 250 000 veces**.

## Qué quitar respecto a v0.1.1

- La portada estática 0–4 s.
- La duración 55 s (ahora 45,0 s exactos).
- El silencio (ahora música CC0 real).
- La leyenda «Inspirado en…» / crédito al autor original en
  pantalla (README: sustituir «Inspirado en el reel de @physicsgene»
  por una nota interna en `docs/modelo.md`, que ya la tiene; el
  README no lleva leyenda de crédito visible).
- El cierre antiguo 49–55 s (lo sustituye la tarjeta única 42–45 s).

## Render

Reutilizar `render/video_pygame.py` adaptando duraciones y escenas
al esqueleto de arriba (no reescribir la física). El render sigue
siendo pygame headless + ffmpeg. Mantener el flag `--fotogramas`
para verificación. Añadir/actualizar tests en `tests/test_video.py`:
duración 45,0 s; 1080×1920; 30 fps; pista de audio presente;
primer fotograma con simulación en movimiento (no portada);
tarjeta final solo en los últimos 3 s; sin texto «Inspirado en» en
ningún fotograma.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente.
- Fotogramas leídos: t≈0 (gancho en movimiento), t≈22 (núcleo
  técnico), t≈39 (veredicto), t≈43,5 (tarjeta).
- `md5sum` del vídeo anotado en el informe.
- `git log --oneline -3` y `git status` limpio tras el push;
  HEAD = origin/dev.
