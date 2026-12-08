"""Módulo de validación y decodificación de tramas UART para el Laboratorio 6."""

from dataclasses import dataclass


class TramaInvalida(ValueError):
    """Excepción lanzada cuando una línea recibida por UART no cumple el protocolo."""


@dataclass(frozen=True)
class MuestraCruda:
    """Representa una muestra validada proveniente del microcontrolador."""

    t_ms: int
    canales: list[int]


def parsear_linea(linea: str, n_canales: int = 1) -> MuestraCruda:
    """Valida y convierte una línea CSV cruda del Arduino en una MuestraCruda.

    Args:
        linea: Cadena decodificada sin saltos de línea finales.
        n_canales: Cantidad esperada de canales analógicos.

    Returns:
        Instancia de MuestraCruda con el tiempo en ms y las cuentas del ADC.

    Raises:
        TramaInvalida: Si la línea está vacía, mal formateada o fuera de rango ADC.
    """
    if not linea:
        raise TramaInvalida("Línea vacía")

    partes = linea.split(",")
    if len(partes) != 1 + n_canales:
        raise TramaInvalida(
            f"Cantidad de campos incorrecta: se esperaban {1 + n_canales}, llegaron {len(partes)}"
        )

    try:
        t_ms = int(partes[0].strip())
        canales = [int(valor.strip()) for valor in partes[1:]]
    except ValueError as err:
        raise TramaInvalida(f"Campo no numérico en trama: '{linea}'") from err

    if t_ms < 0:
        raise TramaInvalida(f"Marca de tiempo negativa: {t_ms}")

    for idx, cuenta in enumerate(canales):
        if not (0 <= cuenta <= 1023):
            raise TramaInvalida(f"Canal A{idx} fuera de rango ADC (0-1023): {cuenta}")

    return MuestraCruda(t_ms=t_ms, canales=canales)