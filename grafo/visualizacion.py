import tkinter as tk
import math
from .campus import grafo  # Importa el grafo desde el mismo paquete

def mostrar_grafo_completo():
    """Abre una ventana mostrando el grafo del campus sin ruta resaltada."""
    ventana = tk.Toplevel()
    ventana.title("Mapa del Campus - UMG Boca del Monte")
    ventana.geometry("800x600")

    canvas = tk.Canvas(ventana, width=800, height=550, bg='white')
    canvas.pack(padx=10, pady=10)

    tk.Label(ventana, text="Mapa del Campus Universitario", font=("Arial", 12, "bold")).pack()

    # Posiciones de los nodos (distribución circular)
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
            canvas.create_line(x1, y1, x2, y2, fill='gray', width=2)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            canvas.create_text(mx, my, text=str(peso), fill='blue', font=('Arial', 8, 'bold'))

    # Dibujar nodos
    for nodo, (x, y) in posiciones.items():
        # Color según tipo (simple: entrada en naranja, salones en celeste, otros gris)
        if "Entrada" in nodo:
            color = 'orange'
        elif "Salón" in nodo:
            color = 'lightblue'
        elif "Administración" in nodo:
            color = 'lightgreen'
        elif "Laboratorio" in nodo:
            color = 'plum'
        elif "Cafetería" in nodo:
            color = 'khaki'
        else:
            color = 'lightgray'

        canvas.create_oval(x-25, y-25, x+25, y+25, fill=color, outline='black', width=2)
        canvas.create_text(x, y, text=nodo.replace("Salón ", "S."), font=('Arial', 8, 'bold'))

    ventana.transient()
    ventana.grab_set()