"""Números de la física del reel «Tu Wi-Fi es luz».

Todas las energías se calculan a partir de E = h·c / lambda (o E = h·f),
con las constantes exactas del SI. Unidades: longitudes de onda en metros,
frecuencias en hercios, energías en electronvoltios (eV) salvo que se diga
lo contrario.
"""

import math

# Constante de Planck exacta (SI) en julios por segundo.
H_J_S = 6.62607015e-34
# Velocidad de la luz en el vacío exacta (SI) en metros por segundo.
C_M_S = 299792458.0
# Un electronvoltio en julios (valor CODATA 2018).
EV_J = 1.602176634e-19


def energia_foton_ev(longitud_onda_m=None, frecuencia_hz=None):
    """Devuelve la energía de un fotón en eV.

    Parámetros:
        longitud_onda_m: longitud de onda en metros (o None).
        frecuencia_hz: frecuencia en hercios (o None).
    Devuelve:
        Energía del fotón en electronvoltios.
    Supuestos:
        Hay que dar exactamente uno de los dos parámetros; si se dan los
        dos o ninguno, se lanza ValueError. Medio: vacío (en aire la
        corrección es < 0,1 % y se desprecia).
    """
    if (longitud_onda_m is None) == (frecuencia_hz is None):
        raise ValueError("hay que dar la longitud de onda O la frecuencia, no ambas ni ninguna")
    if longitud_onda_m is not None:
        if longitud_onda_m <= 0:
            raise ValueError("la longitud de onda debe ser positiva")
        return H_J_S * C_M_S / longitud_onda_m / EV_J
    if frecuencia_hz <= 0:
        raise ValueError("la frecuencia debe ser positiva")
    return H_J_S * frecuencia_hz / EV_J


def longitud_onda_m(frecuencia_hz):
    """Devuelve la longitud de onda en metros para una frecuencia en Hz.

    Parámetros:
        frecuencia_hz: frecuencia en hercios (debe ser positiva).
    Devuelve:
        Longitud de onda en metros (c / f, en el vacío).
    """
    if frecuencia_hz <= 0:
        raise ValueError("la frecuencia debe ser positiva")
    return C_M_S / frecuencia_hz


def cociente_longitudes_onda(lam_larga_m, lam_corta_m):
    """Devuelve cuántas veces es más larga una onda que otra (adimensional).

    Parámetros:
        lam_larga_m: longitud de onda mayor, en metros.
        lam_corta_m: longitud de onda menor, en metros.
    Devuelve:
        Cociente lam_larga / lam_corta (> 1 si el orden es el supuesto).
    """
    if lam_corta_m <= 0 or lam_larga_m <= 0:
        raise ValueError("las longitudes de onda deben ser positivas")
    return lam_larga_m / lam_corta_m


# --- Casos del vídeo (valores verificados 2026-12-03, ver docs/modelo.md) ---
LUZ_VERDE_NM = 500.0        # longitud de onda representativa de la luz visible (nm)
WIFI_2G4_GHZ = 2.4          # banda Wi-Fi de 2,4 GHz
WIFI_5G_GHZ = 5.0           # banda Wi-Fi de 5 GHz
BRECHA_VIDRIO_EV = 9.0      # banda prohibida del SiO2 (vidrio), ~9 eV
PELDANO_MURO_EV = 2.0       # orden de magnitud de la excitación electrónica
                            # en los minerales del ladrillo (~1-3 eV)


def resumen_casos():
    """Devuelve un dict con los números que se muestran en el vídeo.

    Devuelve:
        Dict con energía (eV) y longitud de onda de la luz visible y de
        las dos bandas Wi-Fi, más los cocientes entre ellas y las energías
        de referencia del muro y del vidrio.
    """
    e_luz = energia_foton_ev(longitud_onda_m=LUZ_VERDE_NM * 1e-9)
    lam_wifi_24 = longitud_onda_m(WIFI_2G4_GHZ * 1e9)
    e_wifi_24 = energia_foton_ev(frecuencia_hz=WIFI_2G4_GHZ * 1e9)
    lam_wifi_5 = longitud_onda_m(WIFI_5G_GHZ * 1e9)
    e_wifi_5 = energia_foton_ev(frecuencia_hz=WIFI_5G_GHZ * 1e9)
    return {
        "luz_nm": LUZ_VERDE_NM,
        "luz_ev": e_luz,
        "wifi_24_ghz": WIFI_2G4_GHZ,
        "wifi_24_cm": lam_wifi_24 * 100.0,
        "wifi_24_uev": e_wifi_24 * 1e6,
        "wifi_5_ghz": WIFI_5G_GHZ,
        "wifi_5_cm": lam_wifi_5 * 100.0,
        "wifi_5_uev": e_wifi_5 * 1e6,
        "cociente_lambda_24": cociente_longitudes_onda(lam_wifi_24, LUZ_VERDE_NM * 1e-9),
        "cociente_energia_24": e_luz / e_wifi_24,
        "brecha_vidrio_ev": BRECHA_VIDRIO_EV,
        "peldano_muro_ev": PELDANO_MURO_EV,
    }
