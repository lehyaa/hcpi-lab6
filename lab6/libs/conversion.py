"""Módulo de conversión de cuentas ADC de 10 bits a magnitudes físicas."""

import numpy as np

V_REF = 5.0
ADC_MAX = 1023


def cuentas_a_voltaje(cuentas: int | np.ndarray, v_ref: float = V_REF) -> float | np.ndarray:
    """Convierte cuentas crudas del ADC (0-1023) a tensión eléctrica en voltios."""
    return cuentas * (v_ref / ADC_MAX)


def cuentas_a_porcentaje(cuentas: int | np.ndarray) -> float | np.ndarray:
    """Convierte cuentas del potenciómetro a posición relativa porcentual (0-100 %)."""
    return cuentas * (100.0 / ADC_MAX)


def resolucion_adc_voltios(v_ref: float = V_REF) -> float:
    """Retorna el paso mínimo de cuantización del ADC de 10 bits en voltios."""
    return v_ref / ADC_MAX