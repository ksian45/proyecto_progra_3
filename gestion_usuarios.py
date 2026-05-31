import tkinter as tk
from tkinter import ttk, messagebox
import os
import db

def abrir_gestion_usuarios(arbol_personas):
    ventana = tk.Toplevel()
    ventana.title("Gestión de Usuarios")
    ventana.geometry("650x500")
    ventana.configure(bg='#f5f5f5')

    tk.Label(ventana, text="Listado General de Personas", font=("Arial", 12, "bold"), bg='#f5f5f5').pack(pady=10)

    frame_tabla = tk.Frame(ventana, bg='#f5f5f5')
    frame_tabla.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    tree = ttk.Treeview(frame_tabla, columns=("nombre", "tipo", "seccion"), show="headings")
    tree.heading("#0", text="Carnet")
    tree.heading("nombre", text="Nombre completo")
    tree.heading("tipo", text="Tipo")
    tree.heading("seccion", text="Sección")
    tree.column("#0", width=100)
    tree.column("nombre", width=220)
    tree.column("tipo", width=100)
    tree.column("seccion", width=80)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_lista():
        tree.delete(*tree.get_children())
        for carnet, datos in arbol_personas.listar_todos():
            nombre = f"{datos.get('nombre', '')} {datos.get('apellido', '')}"
            tipo = datos.get('tipo', '')
            seccion = datos.get('seccion', '')
            tree.insert("", tk.END, text=carnet, values=(nombre, tipo, seccion))

    cargar_lista()

    def eliminar_seleccionado():
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Seleccione una persona de la lista.")
            return
        item = tree.item(seleccion[0])
        carnet = item['text']
        datos = arbol_personas.obtener(carnet)
        if not datos:
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {datos['nombre']} {datos['apellido']} ({carnet})?"):
            db.eliminar_persona_bd(carnet)
            arbol_personas.remover(carnet)
            for ruta in [f"fotos/carnet_{carnet}.jpg", f"pdfs/ID_{carnet}.pdf"]:
                if os.path.exists(ruta):
                    os.remove(ruta)
            cargar_lista()
            messagebox.showinfo("Eliminado", f"Persona {carnet} eliminada.")

    def eliminar_todos():
        if not messagebox.askyesno("¡Precaución!", "¿Está seguro de ELIMINAR TODAS las personas?\n\nSe borrarán todos los registros, fotos y PDFs."):
            return
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM registros_ingreso")
        cursor.execute("DELETE FROM personas")
        conn.commit()
        conn.close()
        while arbol_personas.raiz:
            arbol_personas.remover(arbol_personas.raiz.clave)
        for carpeta in ['fotos', 'pdfs']:
            if os.path.exists(carpeta):
                for archivo in os.listdir(carpeta):
                    ruta = os.path.join(carpeta, archivo)
                    try:
                        os.remove(ruta)
                    except:
                        pass
        cargar_lista()
        messagebox.showinfo("Completado", "Todas las personas han sido eliminadas.")

    frame_botones = tk.Frame(ventana, bg='#f5f5f5')
    frame_botones.pack(pady=10)

    tk.Button(frame_botones, text="Eliminar seleccionado", command=eliminar_seleccionado,
              bg="#f44336", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_botones, text="Eliminar TODOS", command=eliminar_todos,
              bg="#d32f2f", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)