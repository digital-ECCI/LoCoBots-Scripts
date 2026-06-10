#!/usr/bin/env python3
"""
move_locobot.py — Movimientos discretos para LoCoBot (Create 3, ROS1)
Uso:
    python3 move_locobot.py <eje> <velocidad> <duracion>

Ejes:
    x      Movimiento lineal (adelante +, atrás -)
    z      Rotación angular  (izquierda +, derecha -)

Ejemplos:
    python3 move_locobot.py x  0.2  3      # avanza 3 segundos
    python3 move_locobot.py x -0.2  2      # retrocede 2 segundos
    python3 move_locobot.py z  0.5  2      # gira izquierda 2 segundos
    python3 move_locobot.py z -0.5  2      # gira derecha 2 segundos
"""

import sys
import subprocess
import time

TOPIC = "/mobile_base/cmd_vel"
RATE_HZ = 10


def build_twist(eje: str, velocidad: float) -> str:
    linear_x = velocidad if eje == "x" else 0.0
    angular_z = velocidad if eje == "z" else 0.0
    return (
        f"{{linear: {{x: {linear_x}, y: 0.0, z: 0.0}}, "
        f"angular: {{x: 0.0, y: 0.0, z: {angular_z}}}}}"
    )


def mover(eje: str, velocidad: float, duracion: float):
    twist = build_twist(eje, velocidad)
    cmd_move = [
        "rostopic", "pub", f"-r{RATE_HZ}",
        TOPIC, "geometry_msgs/Twist", twist
    ]
    cmd_stop = [
        "rostopic", "pub", "-1",
        TOPIC, "geometry_msgs/Twist",
        "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
    ]

    direccion = (
        ("adelante" if velocidad > 0 else "atrás") if eje == "x"
        else ("izquierda" if velocidad > 0 else "derecha")
    )
    print(f"[LoCoBot] Moviendo {direccion} | vel={velocidad} | {duracion}s ...")

    proc = subprocess.Popen(cmd_move)
    try:
        time.sleep(duracion)
    finally:
        proc.terminate()
        proc.wait()

    print("[LoCoBot] Deteniendo...")
    subprocess.run(cmd_stop, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("[LoCoBot] Listo.")


def uso():
    print(__doc__)
    sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        uso()

    eje = sys.argv[1].lower()
    if eje not in ("x", "z"):
        print(f"Error: eje debe ser 'x' o 'z', recibido '{eje}'")
        uso()

    try:
        velocidad = float(sys.argv[2])
        duracion = float(sys.argv[3])
    except ValueError:
        print("Error: velocidad y duración deben ser números.")
        uso()

    if duracion <= 0:
        print("Error: la duración debe ser mayor a 0.")
        sys.exit(1)

    mover(eje, velocidad, duracion)