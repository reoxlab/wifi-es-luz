# Modelo físico — «Tu Wi-Fi es luz»

Versión Reox Lab del reel de @physicsgene (Instagram Df2VPN9RbqS,
17 nov 2026): ¿cómo atraviesa el Wi-Fi una pared de ladrillo si la luz
visible no puede?

## Idea central

El Wi-Fi **es** luz: la misma radiación electromagnética que ven los
ojos, solo que con una longitud de onda mucho mayor. Lo que decide si un
material la deja pasar o no es la **energía de cada paquete (fotón)**
frente a la energía que necesitan los electrones del material para
excitarse.

## Ecuación

```
E = h · c / λ = h · f
```

- `h = 6,62607015e-34 J·s` (constante de Planck, exacta en el SI)
- `c = 299792458 m/s` (velocidad de la luz en el vacío, exacta)
- `λ` longitud de onda, `f` frecuencia, `E` energía del fotón
- `1 eV = 1,602176634e-19 J`

A mayor longitud de onda, menor energía por paquete.

## Números verificados

| Caso | λ / f | Energía del fotón |
|---|---|---|
| Luz visible (verde, 500 nm) | 500 nm; 6,0×10¹⁴ Hz | **2,48 eV** |
| Luz visible (rango 400–700 nm) | 400–700 nm | 1,77–3,10 eV |
| Wi-Fi 2,4 GHz | 12,49 cm | **9,93 µeV** (≈ 0,00001 eV) |
| Wi-Fi 5 GHz | 6,00 cm | 20,68 µeV |
| Wi-Fi 5,8 GHz | 5,17 cm | 23,99 µeV |

Cocientes (luz de 500 nm frente a Wi-Fi de 2,4 GHz):

- Longitud de onda: 12,49 cm / 500 nm ≈ **250 000 veces** más larga.
  En el rango del reel (4–12 cm frente a ~0,5 µm) el cociente va de
  80 000 a 250 000, así que el «unas 100 000 veces» del original es
  correcto en orden de magnitud.
- Energía del fotón: 2,48 eV / 9,93 µeV ≈ **250 000 veces** mayor.

Todos los números se calculan en `src/wifi_es_luz/fisica.py` y se
comprueban en `tests/test_fisica.py` (11 tests).

## Por qué cada material se comporta así

### El muro (ladrillo)

Los electrones ligados de los minerales del ladrillo necesitan del
orden de **~1–3 eV** para subir a un nivel excitado (valor de orden de
magnitud; depende del mineral: p. ej. la hematita, Fe₂O₃, tiene una
brecha de ~2,2 eV). El fotón visible (1,77–3,10 eV) sí tiene esa
energía: el electrón lo absorbe y la luz no pasa. El fotón de Wi-Fi
(~0,00001 eV) está cinco órdenes de magnitud por debajo: no puede
excitar nada y la onda atraviesa el muro (con cierta atenuación por
reflexión y absorción dieléctrica, que el vídeo no cuantifica).

### El vidrio

El vidrio (SiO₂ amorfo) tiene una banda prohibida de **~9 eV**. Ni
siquiera el fotón visible más energético (3,10 eV) llega a ella, así
que ningún fotón visible se absorbe: el vidrio es transparente. Para
el Wi-Fi, con 0,00001 eV, el muro es — como dice el reel — una ventana.

### El metal

En un metal los electrones de conducción están **libres**: no hay
peldaño que subir. El campo eléctrico de la onda los mueve y reirradian
la onda de vuelta: el metal **refleja** tanto la luz visible como el
Wi-Fi (modelo de Drude, cualitativo; la frecuencia de plasma de los
metales típicos cae en el ultravioleta, así que reflejan todo por
debajo de ella). Por eso el metal brilla y por eso la señal muere en
un ascensor: la cabina metálica actúa como jaula de Faraday.

## Supuestos y límites

- Se usa el modelo de fotón + niveles discretos, que es una
  simplificación pedagógica: en un sólido real hay bandas de energía,
  no peldaños aislados, y la absorción depende del material concreto.
- El valor «peldaño ~2 eV» del muro es un orden de magnitud
  representativo, no una medida de un ladrillo concreto.
- La atenuación real del Wi-Fi al atravesar un muro (pérdida por
  penetración, típicamente de 3 a 12 dB según el material y la
  frecuencia) no se modela: el vídeo muestra el mecanismo, no la
  intensidad.
- No hay narración de voz: no había grabación disponible de Francisco
  para este proyecto, así que el vídeo lleva el texto completo en
  español en pantalla y es mudo.

## Referencia

- Reel original: @physicsgene, «Your Wi-Fi is made of light»,
  https://www.instagram.com/reel/Df2VPN9RbqS/ (17 nov 2026).
- Datos del reel guardados en `reel-Df2VPN9RbqS.json`.
