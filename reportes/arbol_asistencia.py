# reportes/arbol_asistencia.py

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import db
from estructuras.avl import ArbolAVL

def generar_arbol_asistencia(seccion, fecha=None):
    """
    Muestra una ventana con el árbol de asistencia.
    seccion: str, letra de la sección (ej. 'A')
    fecha: str en formato YYYY-MM-DD o None para hoy
    """
    if fecha is None:
        fecha = date.today().strftime('%Y-%m-%d')

    # 1. Cargar todos los estudiantes de esa sección desde la BD
    arbol = ArbolAVL()
    db.cargar_estudiantes(arbol)  # cargar todos y luego filtrar, o hacer consulta específica
    # También se puede hacer una consulta directa a MySQL para obtener solo los de la sección
    # Para mantener simplicidad, filtramos sobre el árbol
    estudiantes_seccion = []
    for carnet, datos in arbol.listar_todos():
        if datos.get('seccion', '').strip().upper() == seccion.upper():
            estudiantes_seccion.append((carnet, datos))

    if not estudiantes_seccion:
        messagebox.showinfo("Sin estudiantes", f"No hay estudiantes en la sección {seccion}")
        return

    # 2. Obtener ingresos a salón en esa fecha
    conn = db.conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT carnet FROM registros_ingreso
        WHERE ubicacion = 'salon' AND DATE(fecha_hora) = %s
    """, (fecha,))
    ingresos = {fila['carnet'] for fila in cursor}
    conn.close()

    # 3. Construir ventana con Treeview simulando un árbol
    ventana = tk.Toplevel()
    ventana.title(f"Asistencia Sección {seccion} - {fecha}")
    ventana.geometry("500x600")

    tk.Label(ventana, text=f"Árbol de Asistencia - Sección {seccion}", font=("Arial", 14, "bold")).pack(pady=10)
    tk.Label(ventana, text=f"Fecha: {fecha}").pack()

    # Frame para el Treeview
    frame_tree = ttk.Frame(ventana)
    frame_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    tree = ttk.Treeview(frame_tree, columns=("asistencia"), show="tree")
    tree.heading("#0", text="Estudiante")
    tree.column("#0", width=350)
    tree.pack(fill=tk.BOTH, expand=True)

    # Insertar estudiantes como nodos de un árbol
    for carnet, datos in estudiantes_seccion:
        nombre = f"{datos['nombre']} {datos['apellido']} ({carnet})"
        presente = carnet in ingresos
        icono = "✅" if presente else "❌"
        tree.insert("", tk.END, text=f"{icono} {nombre}", values=(presente,))

    # 4. Botón para confirmar asistencia
    def confirmar_asistencia():
        respuesta = messagebox.askyesno("Confirmar", "¿Desea confirmar esta lista de asistencia?")
        if respuesta:
            # Aquí se podría guardar en una tabla de asistencia confirmada
            messagebox.showinfo("Confirmado", "Lista de asistencia confirmada exitosamente.")
            ventana.destroy()

    btn_confirmar = tk.Button(ventana, text="Confirmar Asistencia", command=confirmar_asistencia, bg="green", fg="white")
    btn_confirmar.pack(pady=20)

    ventana.transient()
    ventana.grab_set()
    ventana.wait_window()