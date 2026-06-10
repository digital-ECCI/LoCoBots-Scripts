# LoCoBot Control Scripts

Scripts desarrollados para controlar la base móvil y el brazo robótico del LoCoBot utilizando ROS1 mediante comandos ejecutados desde la terminal.

## Descripción

Este repositorio contiene dos scripts en Python para interactuar con un robot LoCoBot:

* **[moveLoCoBot.py](/src/moveLoCoBot.py)**: Control básico de la base móvil.
* **[moveLoCoBot_brazo.py](/src/moveLoCoBot_brazo.py)**: Control de la base móvil, brazo robótico y pinza.

Los scripts utilizan publicaciones ROS sobre diferentes tópicos para enviar comandos de movimiento al robot.

---

## Requisitos

* Ubuntu Linux
* ROS1 instalado y configurado
* Workspace del LoCoBot correctamente inicializado
* Acceso a los tópicos ROS del robot
* Python 3

Antes de ejecutar los scripts, verificar que ROS esté funcionando correctamente:

```bash
rostopic list
```

---

# 1. Control de la Base Móvil

Archivo:

```bash
moveLoCoBot.py
```

Permite controlar el desplazamiento lineal y la rotación de la plataforma móvil.

## Sintaxis

```bash
python3 moveLoCoBot.py <eje> <velocidad> <duracion>
```

### Parámetros

| Parámetro | Descripción              |
| --------- | ------------------------ |
| x         | Movimiento lineal        |
| z         | Rotación angular         |
| velocidad | Velocidad del movimiento |
| duracion  | Tiempo en segundos       |

## Ejemplos

Avanzar durante 3 segundos:

```bash
python3 moveLoCoBot.py x 0.2 3
```

Retroceder durante 2 segundos:

```bash
python3 moveLoCoBot.py x -0.2 2
```

Girar a la izquierda:

```bash
python3 moveLoCoBot.py z 0.5 2
```

Girar a la derecha:

```bash
python3 moveLoCoBot.py z -0.5 2
```

---

# 2. Control de Base y Brazo

Archivo:

```bash
moveLoCoBot_brazo.py
```

Permite controlar:

* Base móvil
* Brazo robótico PX100
* Pinza (gripper)
* Posición Home

---

## Movimiento de la Base

### Sintaxis

```bash
python3 moveLoCoBot_brazo.py x <velocidad> <duracion>
```

o

```bash
python3 moveLoCoBot_brazo.py z <velocidad> <duracion>
```

### Ejemplos

```bash
python3 moveLoCoBot_brazo.py x 0.2 3
```

```bash
python3 moveLoCoBot_brazo.py z 0.5 2
```

---

## Movimiento del Brazo

### Sintaxis

```bash
python3 moveLoCoBot_brazo.py brazo <waist> <shoulder> <elbow> <wrist>
```

Los valores deben suministrarse en radianes.

### Ejemplo

```bash
python3 moveLoCoBot_brazo.py brazo 0.0 -0.5 0.5 0.3
```

---

## Control de la Pinza

Abrir:

```bash
python3 moveLoCoBot_brazo.py pinza abrir
```

Cerrar:

```bash
python3 moveLoCoBot_brazo.py pinza cerrar
```

---

## Posición Inicial (Home)

Permite regresar el brazo a una posición segura e inicial.

```bash
python3 moveLoCoBot_brazo.py home
```

---

## Rangos Seguros de Operación

| Joint    | Mínimo (rad) | Máximo (rad) |
| -------- | ------------ | ------------ |
| waist    | -3.14        | 3.14         |
| shoulder | -1.88        | 1.57         |
| elbow    | -1.57        | 1.57         |
| wrist    | -1.57        | 1.57         |

Si un valor se encuentra fuera del rango permitido, el script ajustará automáticamente el valor al límite más cercano.

---

## Aplicaciones

Estos scripts fueron desarrollados como herramientas educativas para actividades de:

* Introducción a ROS.
* Programación de robots móviles.
* Manipulación robótica.
* Talleres de robótica con estudiantes.
* Demostraciones académicas utilizando plataformas LoCoBot.

---

## Autor
Ing. Jhon Alexander Rámirez Mártinez
Programa de Ingeniería Electrónica
Universidad ECCI
