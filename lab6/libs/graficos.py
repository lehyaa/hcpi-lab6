"""Módulo de generación de gráficos técnicos con matplotlib."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


def graficar_potenciometro(
    tiempo_s: np.ndarray,
    voltaje_v: np.ndarray,
    porcentaje: np.ndarray,
    ruta_salida: Path,
) -> None:
    """Genera y guarda una figura PNG con dos subplots (tensión y posición angular)."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True, dpi=300)

    ax1.plot(tiempo_s, voltaje_v, color="#0056b3", linewidth=1.3, label="Tensión cursor A0")
    ax1.set_ylabel("Tensión [V]")
    ax1.set_title("Adquisición Analógica por UART — Potenciómetro (POT-HG)")
    ax1.grid(True, linestyle="--", alpha=0.6)
    ax1.legend(loc="upper right")

    ax2.plot(tiempo_s, porcentaje, color="#1e7145", linewidth=1.3, label="Posición relativa")
    ax2.set_xlabel("Tiempo del microcontrolador [s]")
    ax2.set_ylabel("Posición [%]")
    ax2.grid(True, linestyle="--", alpha=0.6)
    ax2.legend(loc="upper right")

    fig.tight_layout()
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta_salida, bbox_inches="tight")
    plt.close(fig)