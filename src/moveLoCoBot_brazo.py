#!/usr/bin/env python3
"""
move_locobot.py — Control de base y brazo para LoCoBot px100 (Create 3, ROS1)

USO:
    python3 move_locobot.py <comando> [argumentos]

COMANDOS DE BASE:
    x  <velocidad>  <duracion>     Movimiento lineal (+ adelante, - atrás)
    z  <velocidad>  <duracion>     Rotación (+ izquierda, - derecha)

COMANDOS DE BRAZO:
    brazo  <waist> <shoulder> <elbow> <wrist>    Mover joints (en radianes)
    pinza  <abrir|cerrar>                         Controlar gripper
    home                                          Volver a posición inicial

EJEMPLOS:
    python3 move_locobot.py x  0.2  3            # avanza 3 segundos
    python3 move_locobot.py x -0.2  2            # retrocede 2 segundos
    python3 move_locobot.py z  0.5  2            # gira izquierda 2 segundos
    python3 move_locobot.py z -0.5  2            # gira derecha 2 segundos

    python3 move_locobot.py brazo 0.0 -0.5 0.5 0.3   # bajar brazo
    python3 move_locobot.py brazo 0.0  0.0 0.0 0.0   # brazo recto
    python3 move_locobot.py pinza abrir
    python3 move_locobot.py pinza cerrar
    python3 move_locobot.py home                      # todo a posición inicial

RANGOS SEGUROS DE JOINTS (radianes):
    waist    : -3.14  a  3.14   (rotación de la base del brazo)
    shoulder : -1.88  a  1.57   (hombro)
    elbow    : -1.57  a  1.57   (codo)
    wrist    : -1.57  a  1.57   (muñeca)
"""

import sys
import subprocess
import time

TOPIC_BASE   = "/mobile_base/cmd_vel"
TOPIC_BRAZO  = "/locobot/commands/joint_group"
TOPIC_SINGLE = "/locobot/commands/joint_single"
RATE_HZ      = 10

RANGOS = {
    "waist":    (-3.14, 3.14),
    "shoulder": (-1.88, 1.57),
    "elbow":    (-1.57, 1.57),
    "wrist":    (-1.57, 1.57),
}


# ─── BASE ────────────────────────────────────────────────────────────────────

def mover_base(eje: str, velocidad: float, duracion: float):
    linear_x  = velocidad if eje == "x" else 0.0
    angular_z = velocidad if eje == "z" else 0.0
    twist = (
        f"{{linear: {{x: {linear_x}, y: 0.0, z: 0.0}}, "
        f"angular: {{x: 0.0, y: 0.0, z: {angular_z}}}}}"
    )
    cmd_move = ["rostopic", "pub", f"-r{RATE_HZ}", TOPIC_BASE, "geometry_msgs/Twist", twist]
    cmd_stop = [
        "rostopic", "pub", "-1", TOPIC_BASE, "geometry_msgs/Twist",
        "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
    ]

    direccion = (
        ("adelante" if velocidad > 0 else "atrás") if eje == "x"
        else ("izquierda" if velocidad > 0 else "derecha")
    )
    print(f"[BASE] Moviendo {direccion} | vel={velocidad} | {duracion}s ...")

    proc = subprocess.Popen(cmd_move, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(duracion)
    finally:
        proc.terminate()
        proc.wait()

    subprocess.run(cmd_stop, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("[BASE] Detenido.")


# ─── BRAZO ───────────────────────────────────────────────────────────────────

def validar_joint(nombre, valor):
    min_val, max_val = RANGOS[nombre]
    if not (min_val <= valor <= max_val):
        print(f"[ADVERTENCIA] {nombre}={valor} fuera del rango [{min_val}, {max_val}]. "
              f"Se ajusta al límite.")
        return max(min_val, min(max_val, valor))
    return valor


def mover_brazo(waist: float, shoulder: float, elbow: float, wrist: float):
    waist    = validar_joint("waist",    waist)
    shoulder = validar_joint("shoulder", shoulder)
    elbow    = validar_joint("elbow",    elbow)
    wrist    = validar_joint("wrist",    wrist)

    cmd_str = f"[{waist}, {shoulder}, {elbow}, {wrist}]"
    msg = f"{{name: 'arm', cmd: {cmd_str}}}"
    cmd = ["rostopic", "pub", "-1", TOPIC_BRAZO, "interbotix_xs_msgs/JointGroupCommand", msg]

    print(f"[BRAZO] waist={waist} | shoulder={shoulder} | elbow={elbow} | wrist={wrist}")
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    print("[BRAZO] Listo.")


def mover_pinza(accion: str):
    if accion == "abrir":
        cmd_val = 200.0
        print("[PINZA] Abriendo...")
    elif accion == "cerrar":
        cmd_val = -200.0
        print("[PINZA] Cerrando...")
    else:
        print(f"Error: acción de pinza debe ser 'abrir' o 'cerrar', recibido '{accion}'")
        sys.exit(1)

    msg = f"{{name: 'gripper', cmd: {cmd_val}}}"
    cmd = ["rostopic", "pub", "-1", TOPIC_SINGLE, "interbotix_xs_msgs/JointSingleCommand", msg]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    print("[PINZA] Listo.")


def home():
    print("[HOME] Volviendo a posición inicial...")
    mover_pinza("abrir")
    mover_brazo(0.0, 0.0, 0.0, 0.0)
    print("[HOME] Listo.")


# ─── MAIN ────────────────────────────────────────────────────────────────────

def uso():
    print(__doc__)
    sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        uso()

    comando = sys.argv[1].lower()

    if comando in ("x", "z"):
        if len(sys.argv) != 4:
            uso()
        try:
            velocidad = float(sys.argv[2])
            duracion  = float(sys.argv[3])
        except ValueError:
            print("Error: velocidad y duración deben ser números.")
            uso()
        if duracion <= 0:
            print("Error: la duración debe ser mayor a 0.")
            sys.exit(1)
        mover_base(comando, velocidad, duracion)

    elif comando == "brazo":
        if len(sys.argv) != 6:
            print("Uso: python3 move_locobot.py brazo <waist> <shoulder> <elbow> <wrist>")
            sys.exit(1)
        try:
            waist    = float(sys.argv[2])
            shoulder = float(sys.argv[3])
            elbow    = float(sys.argv[4])
            wrist    = float(sys.argv[5])
        except ValueError:
            print("Error: los valores de joints deben ser números (radianes).")
            sys.exit(1)
        mover_brazo(waist, shoulder, elbow, wrist)

    elif comando == "pinza":
        if len(sys.argv) != 3:
            print("Uso: python3 move_locobot.py pinza <abrir|cerrar>")
            sys.exit(1)
        mover_pinza(sys.argv[2].lower())

    elif comando == "home":
        home()

    else:
        print(f"Error: comando desconocido '{comando}'")
        uso()