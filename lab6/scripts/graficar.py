"""Script de análisis estadístico y generación de gráficos desde CSV."""

import argparse
import sys
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from libs.conversion import resolucion_adc_voltios
from libs.graficos import graficar_potenciometro


def leer_argumentos() -> argparse.Namespace:
    """Parsea las rutas del CSV de entrada y la figura PNG de salida."""
    parser = argparse.ArgumentParser(description="Analiza y grafica datos del Laboratorio 6.")
    parser.add_argument(
        "--entrada",
        type=Path,
        default=RAIZ / "datos" / "medicion_potenciometro.csv",
        help="Ruta del archivo CSV adquirido",
    )
    parser.add_argument(
        "--figura",
        type=Path,
        default=RAIZ / "figuras" / "grafico_potenciometro.png",
        help="Ruta de salida para la figura PNG",
    )
    return parser.parse_args()


def main() -> None:
    """Calcula métricas cuantitativas y exporta el gráfico."""
    args = leer_argumentos()
    df = pd.read_csv(args.entrada)

    t_ms = df["t_ms"].to_numpy()
    t_s = df["t_s"].to_numpy()
    volt = df["voltaje_V"].to_numpy()
    pct = df["posicion_pct"].to_numpy()

    # Frecuencia de muestreo efectiva usando reloj del microcontrolador
    dt_ms = np.diff(t_ms)
    fs_real = 1000.0 / np.median(dt_ms)
    res_v = resolucion_adc_voltios()

    print("=== RESULTADOS CUANTITATIVOS ===")
    print(f"Total de muestras válidas : {len(df)}")
    print(f"Frecuencia muestreo real  : {fs_real:.2f} Hz (mediana dt = {np.median(dt_ms):.1f} ms)")
    print(f"Resolución ADC (10 bits)  : {res_v * 1000:.2f} mV ({100.0/1023:.3f} %)")
    print(f"Voltaje [V]  -> Mín: {volt.min():.3f} | Máx: {volt.max():.3f} | Media: {volt.mean():.3f} | DE: {volt.std(ddof=1):.3f}")
    print(f"Posición [%] -> Mín: {pct.min():.2f} | Máx: {pct.max():.2f} | Media: {pct.mean():.2f} | DE: {pct.std(ddof=1):.2f}")

    graficar_potenciometro(t_s, volt, pct, args.figura)
    print(f"Figura exportada exitosamente en: {args.figura}")


if __name__ == "__main__":
    main()