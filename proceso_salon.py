import cv2
import datetime
import tkinter as tk
from tkinter import messagebox
import os
import sys
import time

sys.path.append(os.path.dirname(__file__))

from biometrica.reconocimiento import entrenar_modelo_lbph, reconocer_rostro
from estructuras.avl import ArbolAVL
from memoria.gestor import GestorMemoria
import db

# Configurar salón
if len(sys.argv) > 1:
    SALON = sys.argv[1]
else:
    import tkinter.simpledialog as sd
    root_tmp = tk.Tk()
    root_tmp.withdraw()
    SALON = sd.askstring("Configurar Salón", "Ingrese el nombre del salón (ej: Salón A):")
    root_tmp.destroy()
    if not SALON:
        print("Debe especificar un salón.")
        exit()

print(f"🏫 Controlando acceso al: {SALON}")

print("🔄 Cargando modelo facial...")
reconocedor, etiqueta_a_carnet = entrenar_modelo_lbph()
if reconocedor is None:
    print("⚠️ No hay modelo entrenado.")
    exit()

arbol_estudiantes = ArbolAVL()
db.cargar_estudiantes(arbol_estudiantes)
gestor_memoria = GestorMemoria(num_bloques=100, tam_bloque=512)

ULTIMO_RECONOCIMIENTO = 0
INTERVALO_RECONOCIMIENTO = 2.0
ultimo_carnet = None
tiempo_ultimo_reconocido = 0

def registrar_ingreso_salon(carnet, salon):
    ahora = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO registros_ingreso (carnet, ubicacion, aula_id, fecha_hora) VALUES (%s, %s, %s, %s)",
        (carnet, 'salon', salon, ahora)
    )
    conn.commit()
    conn.close()
    if not gestor_memoria.asignar(carnet, 1024):
        print("❌ Memoria llena")
    else:
        print(f"📦 Log en memoria para {carnet}")

def iniciar_puerta_salon():
    global ULTIMO_RECONOCIMIENTO, ultimo_carnet, tiempo_ultimo_reconocido
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Error", "No se pudo abrir la cámara")
        return
    print(f"🚪 Puerta del {SALON} activa. ESC para salir.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow(f'Puerta {SALON} - ESC para salir', frame)
        key = cv2.waitKey(1) & 0xFF
        ahora = time.time()
        if ahora - ULTIMO_RECONOCIMIENTO >= INTERVALO_RECONOCIMIENTO:
            ULTIMO_RECONOCIMIENTO = ahora
            resultados = reconocer_rostro(frame, reconocedor, etiqueta_a_carnet)
            for res in resultados:
                x, y, w, h = res['rect']
                carnet = res['carnet']

                if carnet is None:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "No registrado", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)
                    cv2.imshow(f'Puerta {SALON} - ESC para salir', frame)
                    cv2.waitKey(1500)
                    continue

                if carnet == ultimo_carnet and (ahora - tiempo_ultimo_reconocido) < 10:
                    continue
                ultimo_carnet = carnet
                tiempo_ultimo_reconocido = ahora

                datos = arbol_estudiantes.obtener(carnet)
                if not datos:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "No registrado", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)
                    cv2.imshow(f'Puerta {SALON} - ESC para salir', frame)
                    cv2.waitKey(1500)
                    continue

                seccion = datos.get('seccion', '').strip()
                salon_esperado = f"Salón {seccion}"
                if salon_esperado != SALON:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, f"No autorizado para {SALON}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
                    cv2.imshow(f'Puerta {SALON} - ESC para salir', frame)
                    cv2.waitKey(1500)
                    continue

                nombre_completo = f"{datos['nombre']} {datos['apellido']}"
                print(f"✅ Ingreso a {SALON}: {nombre_completo} ({carnet})")
                registrar_ingreso_salon(carnet, SALON)

                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"{nombre_completo} - {SALON}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
                cv2.imshow(f'Puerta {SALON} - ESC para salir', frame)
                cv2.waitKey(1500)

        if key == 27:
            break
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    iniciar_puerta_salon()