import cv2
import datetime
import tkinter as tk
from tkinter import messagebox
import os
import sys
import threading
import time

sys.path.append(os.path.dirname(__file__))

from biometrica.reconocimiento import entrenar_modelo_lbph, reconocer_rostro
from estructuras.tabla_hash import TablaHash
from estructuras.avl import ArbolAVL
from grafo.campus import grafo
from memoria.gestor import GestorMemoria
import db

# -------------------------------------------------------------------
# 1. Cargar modelo LBPH y estructuras desde la BD
# -------------------------------------------------------------------
print("🔄 Cargando modelo facial y estructuras de datos...")
reconocedor, etiqueta_a_carnet = entrenar_modelo_lbph()
if reconocedor is None:
    print("⚠️ No hay modelo facial entrenado. Registre al menos una persona con foto en el sistema.")
    print("Ejecute main.py y registre un estudiante con fotografía.")
    exit()

arbol_estudiantes = ArbolAVL()
db.cargar_estudiantes(arbol_estudiantes)

lista_negra = TablaHash()
db.cargar_lista_negra(lista_negra)

gestor_memoria = GestorMemoria(num_bloques=100, tam_bloque=512)

# Variables para control de reconocimiento
ULTIMO_RECONOCIMIENTO = 0
INTERVALO_RECONOCIMIENTO = 2.0  # segundos entre cada intento de reconocimiento
ultimo_carnet = None
tiempo_ultimo_reconocido = 0

# -------------------------------------------------------------------
# 2. Función para registrar ingreso
# -------------------------------------------------------------------
def registrar_ingreso(carnet, ubicacion="puerta_principal", aula_id=None):
    ahora = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO registros_ingreso (carnet, ubicacion, aula_id, fecha_hora) VALUES (%s, %s, %s, %s)",
        (carnet, ubicacion, aula_id, ahora)
    )
    conn.commit()
    conn.close()

    if not gestor_memoria.asignar(carnet, 1024):
        print("❌ Memoria llena: no se pudo almacenar el log temporal.")
    else:
        print(f"📦 Log en memoria para {carnet} ({gestor_memoria.bloques_ocupados()} bloques ocupados)")

# -------------------------------------------------------------------
# 3. Función para mostrar la ruta en el grafo (ventana emergente)
# -------------------------------------------------------------------
def mostrar_ruta_grafo(origen, destino, ruta, distancia, nombre_estudiante):
    """Abre una ventana Tkinter con el grafo del campus y la ruta resaltada."""
    ventana_grafo = tk.Toplevel()
    ventana_grafo.title(f"Ruta hacia {destino}")
    ventana_grafo.geometry("800x600")
    
    canvas = tk.Canvas(ventana_grafo, width=800, height=550, bg='white')
    canvas.pack(padx=10, pady=10)

    label_info = tk.Label(ventana_grafo, text=f"{nombre_estudiante} → {destino} | Distancia: {distancia} m")
    label_info.pack()

    # Dibujar el grafo
    import math
    posiciones = {}
    nodos = list(grafo.adyacencia.keys())
    
    centro_x, centro_y = 400, 300
    radio = 200
    for i, nodo in enumerate(nodos):
        angulo = 2 * math.pi * i / len(nodos)
        x = centro_x + radio * math.cos(angulo)
        y = centro_y + radio * math.sin(angulo)
        posiciones[nodo] = (x, y)

    # Dibujar aristas
    for nodo, vecinos in grafo.adyacencia.items():
        x1, y1 = posiciones[nodo]
        for vecino, peso in vecinos:
            x2, y2 = posiciones[vecino]
            # Si la arista está en la ruta, resaltarla
            en_ruta = False
            if ruta:
                for i in range(len(ruta)-1):
                    if (ruta[i] == nodo and ruta[i+1] == vecino) or (ruta[i] == vecino and ruta[i+1] == nodo):
                        en_ruta = True
                        break
            color = 'red' if en_ruta else 'gray'
            ancho = 3 if en_ruta else 1
            canvas.create_line(x1, y1, x2, y2, fill=color, width=ancho)
            # Mostrar peso
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            canvas.create_text(mx, my, text=str(peso), fill='blue', font=('Arial', 8))

    # Dibujar nodos
    for nodo, (x, y) in posiciones.items():
        color = 'green' if nodo == destino else ('orange' if nodo == origen else 'lightblue')
        canvas.create_oval(x-20, y-20, x+20, y+20, fill=color, outline='black')
        canvas.create_text(x, y, text=nodo, font=('Arial', 7, 'bold'))

    # Cerrar automáticamente después de 10 segundos
    ventana_grafo.after(10000, ventana_grafo.destroy)

# -------------------------------------------------------------------
# 4. Bucle principal de la puerta
# -------------------------------------------------------------------
def iniciar_puerta_principal():
    global ULTIMO_RECONOCIMIENTO, ultimo_carnet, tiempo_ultimo_reconocido

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Error", "No se pudo abrir la cámara")
        return

    print("🚪 Puerta Principal activa. Presione ESC para salir.")
    print("👤 El reconocimiento es automático cada 2 segundos.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow('Puerta Principal - ESC para salir', frame)
        key = cv2.waitKey(1) & 0xFF

        ahora = time.time()
        if ahora - ULTIMO_RECONOCIMIENTO >= INTERVALO_RECONOCIMIENTO:
            ULTIMO_RECONOCIMIENTO = ahora
            resultados = reconocer_rostro(frame, reconocedor, etiqueta_a_carnet)

            for res in resultados:
                x, y, w, h = res['rect']
                carnet = res['carnet']

                # Rostro no reconocido → mostrar mensaje gráfico
                if carnet is None:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "No registrado", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)
                    cv2.imshow('Puerta Principal - ESC para salir', frame)
                    cv2.waitKey(1500)  # Mostrar mensaje 1.5 segundos
                    continue

                # Evitar procesar repetidamente el mismo carnet en 10 segundos
                if carnet == ultimo_carnet and (ahora - tiempo_ultimo_reconocido) < 10:
                    continue

                ultimo_carnet = carnet
                tiempo_ultimo_reconocido = ahora

                # Verificar lista negra
                restriccion = lista_negra.buscar(carnet)
                if restriccion:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "RESTRINGIDO", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)
                    cv2.imshow('Puerta Principal - ESC para salir', frame)
                    cv2.waitKey(1500)
                    continue

                datos = arbol_estudiantes.obtener(carnet)
                if not datos:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "No registrado", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)
                    cv2.imshow('Puerta Principal - ESC para salir', frame)
                    cv2.waitKey(1500)
                    continue

                nombre_completo = f"{datos['nombre']} {datos['apellido']}"
                print(f"✅ Acceso permitido: {nombre_completo} ({carnet})")
                registrar_ingreso(carnet, ubicacion="puerta_principal")

                # Ruta al salón (solo visual, sin texto en consola)
                seccion = datos.get('seccion', '').strip()
                salon_destino = f"Salón {seccion}" if seccion else None
                if salon_destino and salon_destino in grafo.adyacencia:
                    ruta, distancia = grafo.dijkstra("Entrada Principal", salon_destino)
                    if ruta:
                        threading.Thread(
                            target=mostrar_ruta_grafo,
                            args=("Entrada Principal", salon_destino, ruta, distancia, nombre_completo),
                            daemon=True
                        ).start()

                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, nombre_completo, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
                cv2.imshow('Puerta Principal - ESC para salir', frame)
                cv2.waitKey(1500)

        if key == 27:  # ESC
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Puerta Principal detenida.")

if __name__ == "__main__":
    iniciar_puerta_principal()