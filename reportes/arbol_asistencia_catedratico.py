import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import os
from PIL import Image, ImageTk
import db
from reportes.pdf_gen import generar_pdf_asistencia  # lo crearemos luego
from reportes.notificaciones import enviar_correo

def abrir_arbol_catedratico(datos_catedratico):
    """
    datos_catedratico: dict con carnet, nombre, apellido, seccion, correo, etc.
    """
    seccion = datos_catedratico['seccion'].strip().upper()
    fecha = date.today().strftime('%Y-%m-%d')
    nombre_catedratico = f"{datos_catedratico['nombre']} {datos_catedratico['apellido']}"
    correo_catedratico = datos_catedratico.get('correo', '')

    # Obtener estudiantes de la sección
    arbol_est = __import__('estructuras.avl', fromlist=['ArbolAVL']).ArbolAVL()
    db.cargar_estudiantes(arbol_est)
    estudiantes = []
    for carnet, datos in arbol_est.listar_todos():
        if datos.get('seccion', '').strip().upper() == seccion and datos.get('tipo') != 'catedratico':
            estudiantes.append((carnet, datos))

    if not estudiantes:
        messagebox.showinfo("Sin estudiantes", f"No hay estudiantes en la sección {seccion}")
        return

    # Obtener ingresos del día a ese salón
    conn = db.conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT carnet FROM registros_ingreso
        WHERE ubicacion = 'salon' AND aula_id = %s AND DATE(fecha_hora) = %s
    """, (f"Salón {seccion}", fecha))
    ingresos = {fila['carnet'] for fila in cursor}
    conn.close()

    # Ventana principal
    ventana = tk.Toplevel()
    ventana.title(f"Asistencia Sección {seccion} - {fecha}")
    ventana.geometry("800x600")

    tk.Label(ventana, text=f"Bienvenido, {nombre_catedratico}", font=("Arial", 12)).pack(pady=5)
    tk.Label(ventana, text=f"Curso: Sección {seccion} | Fecha: {fecha}", font=("Arial", 10, "bold")).pack()

    # Treeview con scrollbar
    frame_tree = ttk.Frame(ventana)
    frame_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    tree = ttk.Treeview(frame_tree, columns=("correo", "estado"), show="tree headings")
    tree.heading("#0", text="Estudiante")
    tree.heading("correo", text="Correo")
    tree.heading("estado", text="Estado")
    tree.column("#0", width=300)
    tree.column("correo", width=200)
    tree.column("estado", width=100)

    scrollbar = ttk.Scrollbar(frame_tree, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    tree.pack(fill=tk.BOTH, expand=True)

    # Cargar miniaturas de fotos (opcional, las mostraremos en una etiqueta aparte)
    for carnet, datos in estudiantes:
        presente = carnet in ingresos
        estado = "Presente" if presente else "Ausente"
        tag = "presente" if presente else "ausente"
                # Cargar miniatura de foto
        foto_path = datos.get('foto_ruta', '')
        img_tk = None
        if foto_path and os.path.exists(foto_path):
            try:
                img = Image.open(foto_path)
                img.thumbnail((50, 50))
                img_tk = ImageTk.PhotoImage(img)
            except:
                pass

        # Insertar con imagen (si existe)
        if img_tk:
            tree.insert("", tk.END, text=f"{datos['nombre']} {datos['apellido']} ({carnet})",
                        image=img_tk, values=(datos.get('correo', ''), estado), tags=(tag,))
            # Para evitar que la imagen sea eliminada por el recolector de basura, guardar referencia
            if not hasattr(tree, 'imagenes'):
                tree.imagenes = []
            tree.imagenes.append(img_tk)
        else:
            tree.insert("", tk.END, text=f"{datos['nombre']} {datos['apellido']} ({carnet})",
                        values=(datos.get('correo', ''), estado), tags=(tag,))
        tree.insert("", tk.END, text=f"{datos['nombre']} {datos['apellido']} ({carnet})",
                    values=(datos.get('correo', ''), estado), tags=(tag,))
    
    tree.tag_configure("presente", background="lightgreen")
    tree.tag_configure("ausente", background="lightcoral")

    # Función para confirmar asistencia
    def confirmar_asistencia():
        if not messagebox.askyesno("Confirmar", "¿Está seguro de confirmar la asistencia de este curso?"):
            return
        # Generar PDF de asistencia
        pdf_path = generar_pdf_asistencia(seccion, fecha, nombre_catedratico, estudiantes, ingresos)
        if pdf_path:
            # Enviar por correo al catedrático
            if correo_catedratico:
                enviar_correo(
                    destinatario=correo_catedratico,
                    asunto=f"Asistencia confirmada {seccion} - {fecha}",
                    mensaje=f"Adjuntamos el listado oficial de asistencia para la sección {seccion}.",
                    archivo_adjunto=pdf_path,
                    remitente="notificacionesumgbiometria@gmail.com",   # Configura tus credenciales
                    password="mvpdtuyfbylnsnys"
                )
                messagebox.showinfo("Éxito", f"Asistencia confirmada y PDF enviado a {correo_catedratico}")
            else:
                messagebox.showinfo("Éxito", "Asistencia confirmada, pero no se envió correo porque el catedrático no tiene correo registrado.")
            ventana.destroy()
        else:
            messagebox.showerror("Error", "No se pudo generar el PDF")

    tk.Button(ventana, text="Confirmar Asistencia del Curso", command=confirmar_asistencia,
              bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), padx=20, pady=5).pack(pady=20)

    ventana.transient()
    ventana.grab_set()
    ventana.wait_window()