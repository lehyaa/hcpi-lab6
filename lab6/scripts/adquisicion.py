"""Script principal de adquisición continua por UART, despliegue en terminal y registro CSV."""

import argparse
import csv
import sys
import time
from pathlib import Path
import serial

# Permitir importar el paquete local libs/
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from libs.conversion import cuentas_a_porcentaje, cuentas_a_voltaje
from libs.protocolo import TramaInvalida, parsear_linea


def leer_argumentos() -> argparse.Namespace:
    """Configura y parsea los parámetros de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Adquisición continua de potenciómetro por UART (Arduino/Proteus)."
    )
    parser.add_argument(
        "--puerto", required=True, help="Puerto serial de entrada (ej. COM6 en Proteus)"
    )
    parser.add_argument(
        "--baudios",
        type=int,
        default=9600,
        choices=[9600, 19200, 57600, 115200],
        help="Velocidad de transmisión UART en baudios (por defecto: 9600)",
    )
    parser.add_argument(
        "--duracion",
        type=float,
        default=30.0,
        help="Duración de la captura en segundos (0 para indefinida, por defecto: 30)",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=RAIZ / "datos" / "medicion_potenciometro.csv",
        help="Ruta del archivo CSV de salida",
    )
    args = parser.parse_args()
    if args.duracion < 0:
        parser.error("--duracion no puede ser negativa")
    return args


def main() -> None:
    """Ejecuta el bucle de adquisición, validación y almacenamiento."""
    args = leer_argumentos()
    args.salida.parent.mkdir(parents=True, exist_ok=True)

    validas = 0
    invalidas = 0

    print(f"Conectando a {args.puerto} a {args.baudios} baudios (8N1)...")
    try:
        ser = serial.serial_for_url(args.puerto, baudrate=args.baudios, timeout=1.0)
    except serial.SerialException as err:
        print(f"[ERROR] No se pudo abrir el puerto {args.puerto}: {err}")
        sys.exit(1)

    with ser, open(args.salida, mode="w", newline="", encoding="utf-8") as archivo_csv:
        time.sleep(2.0)  # Espera de estabilización/reinicio DTR
        ser.reset_input_buffer()

        escritor = csv.writer(archivo_csv)
        escritor.writerow(["t_ms", "t_s", "adc_A0", "voltaje_V", "posicion_pct"])

        print("-" * 52)
        print(f"{'t [s]':>8} | {'ADC [0-1023]':>12} | {'Voltaje [V]':>11} | {'Pos [%]':>8}")
        print("-" * 52)

        inicio_pc = time.perf_counter()
        try:
            while True:
                if args.duracion > 0 and (time.perf_counter() - inicio_pc) >= args.duracion:
                    print("\nDuración programada completada.")
                    break

                crudo = ser.readline()
                if not crudo:
                    continue

                linea = crudo.decode("ascii", errors="replace").strip()
                if not linea or linea.startswith("#"):
                    continue

                try:
                    muestra = parsear_linea(linea, n_canales=1)
                except TramaInvalida as err:
                    invalidas += 1
                    print(f"[ADVERTENCIA] Trama descartada: {err}")
                    continue

                validas += 1
                cuenta = muestra.canales[0]
                t_s = muestra.t_ms / 1000.0
                volt = cuentas_a_voltaje(cuenta)
                pct = cuentas_a_porcentaje(cuenta)

                print(f"{t_s:8.2f} | {cuenta:12d} | {volt:11.3f} | {pct:8.1f}")
                escritor.writerow([muestra.t_ms, f"{t_s:.3f}", cuenta, f"{volt:.4f}", f"{pct:.2f}"])

                if validas % 10 == 0:
                    archivo_csv.flush()

        except KeyboardInterrupt:
            print("\nAdquisición detenida ordenadamente por el usuario (Ctrl+C).")
        finally:
            archivo_csv.flush()
            print("-" * 52)
            print(f"Resumen -> Tramas válidas: {validas} | Inválidas: {invalidas}")
            print(f"Archivo guardado en: {args.salida}")


if __name__ == "__main__":
    main()