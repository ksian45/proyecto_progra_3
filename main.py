import tkinter as tk
from tkinter import ttk, messagebox
import db
import os
import sys
from tkinter import simpledialog
from estructuras.avl import ArbolAVL
from biometrica.captura import capturar_foto
from reportes.pdf_gen import generar_carnet_pdf
from reportes.notificaciones import enviar_correo, enviar_whatsapp
from memoria.gestor import GestorMemoria
from reportes.arbol_asistencia import generar_arbol_asistencia
import subprocess
gestor_memoria = GestorMemoria(num_bloques=100, tam_bloque=512)
from login_catedratico import LoginCatedratico
from reportes.arbol_asistencia_catedratico import abrir_arbol_catedratico

# Inicializar el árbol de estudiantes en memoria
arbol_estudiantes = ArbolAVL()
db.cargar_estudiantes(arbol_estudiantes)

def generar_carnet():
    # Genera un carnet simple: año + 5 dígitos consecutivos (simulado)
    return f"2025{len(arbol_estudiantes.listar_todos()) + 1:05d}"

def guardar_persona():
    carnet = generar_carnet()
    datos = {
        'nombre': entry_nombre.get(),
        'apellido': entry_apellido.get(),
        'telefono': entry_telefono.get(),
        'correo': entry_correo.get(),
        'tipo': combo_tipo.get(),
        'carrera': entry_carrera.get(),
        'seccion': entry_seccion.get()
    }
    if not datos['nombre'] or not datos['apellido'] or not datos['correo']:
        messagebox.showwarning("Campos obligatorios", "Nombre, apellido y correo son obligatorios")
        return

    try:
        db.insertar_persona_bd(carnet, datos)
        arbol_estudiantes.agregar(carnet, datos)
        messagebox.showinfo("Éxito", f"Persona registrada con carnet {carnet}")
        
        # ---------- NUEVO: Preguntar por la foto ----------
        tomar = messagebox.askyesno("Fotografía", "¿Desea capturar la fotografía del estudiante ahora?")
        if tomar:
            ruta = capturar_foto(carnet)   # Llamada a la cámara
            if ruta:
                conn = db.conectar()
                cursor = conn.cursor()
                cursor.execute("UPDATE personas SET foto_ruta = %s WHERE carnet = %s", (ruta, carnet))
                conn.commit()
                conn.close()
                messagebox.showinfo("Foto guardada", f"Foto asociada al carnet {carnet}")
        # --------------------------------------------------
        
                # Generar PDF automáticamente
        try:
            pdf_path = generar_carnet_pdf(carnet, datos, ruta_foto=ruta if tomar else None)
            # Enviar correo (si configuraste remitente y contraseña)
            # Si no quieres configurar correo real, omite o comenta esta línea
            enviar_correo(datos['correo'], "Tu ID Digital UMG", f"Adjunto tu identificación digital. Carnet: {carnet}", archivo_adjunto=pdf_path, remitente="notificacionesumgbiometria@gmail.com", password="zjblcqlvgvtwlepg")
            
            # WhatsApp (si tienes número de teléfono)
            if datos.get('telefono'):
                numero = "502" + datos['telefono']
                mensaje_wsp = (
                    f"Usted ha sido registrado en el sistema biométrico UMG. "
                    f"Su carnet es {carnet}. "
                    f"El carnet digital en PDF ha sido enviado a su correo electrónico."
                )
                enviar_whatsapp(numero, mensaje_wsp)
        except Exception as e:
            print(f"Error en PDF/notificaciones: {e}")


        limpiar_formulario()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar: {e}")

def limpiar_formulario():
    entry_nombre.delete(0, tk.END)
    entry_apellido.delete(0, tk.END)
    entry_telefono.delete(0, tk.END)
    entry_correo.delete(0, tk.END)
    entry_carrera.delete(0, tk.END)
    entry_seccion.delete(0, tk.END)
    combo_tipo.set('estudiante')

def eliminar_estudiante():
    carnet = simpledialog.askstring("Eliminar", "Ingrese el número de carnet a eliminar:")
    if carnet:
        # Buscar en el árbol para confirmar
        datos = arbol_estudiantes.obtener(carnet)
        if not datos:
            messagebox.showwarning("No encontrado", f"No existe estudiante con carnet {carnet}")
            return
        respuesta = messagebox.askyesno("Confirmar", f"¿Eliminar a {datos['nombre']} {datos['apellido']}?")
        if respuesta:
            try:
                # Eliminar de la BD
                db.eliminar_persona_bd(carnet)
                # Eliminar del árbol AVL
                arbol_estudiantes.remover(carnet)
                # Eliminar foto asociada (si existe)
                ruta_foto = os.path.join('fotos', f'carnet_{carnet}.jpg')
                if os.path.exists(ruta_foto):
                    os.remove(ruta_foto)
                # Eliminar PDF asociado (si existe)
                ruta_pdf = os.path.join('pdfs', f'ID_{carnet}.pdf')
                if os.path.exists(ruta_pdf):
                    os.remove(ruta_pdf)
                messagebox.showinfo("Éxito", f"Estudiante {carnet} eliminado correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")

def abrir_mapa_memoria():
    """Abre una ventana con el mapa de memoria visual."""
    ventana_mem = tk.Toplevel(root)
    ventana_mem.title("Mapa de Memoria - Logs de Ingreso")
    canvas = tk.Canvas(ventana_mem, width=600, height=400, bg='white')
    canvas.pack(padx=10, pady=10)

    def dibujar_mapa():
        canvas.delete("all")
        estado = gestor_memoria.estado_memoria()
        # Dividir en filas de 20 bloques para que quepa
        filas = 5
        columnas = len(estado) // filas
        ancho_bloque = 25
        alto_bloque = 25
        for i, ocupado in enumerate(estado):
            fila = i // columnas
            col = i % columnas
            x1 = col * ancho_bloque + 10
            y1 = fila * alto_bloque + 10
            x2 = x1 + ancho_bloque - 2
            y2 = y1 + alto_bloque - 2
            color = 'red' if ocupado else 'green'
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='black')
        canvas.update()

    btn_actualizar = tk.Button(ventana_mem, text="Actualizar", command=dibujar_mapa)
    btn_actualizar.pack()
    dibujar_mapa()


def abrir_puerta_principal():
    subprocess.Popen([sys.executable, "proceso_puerta.py"])

def abrir_puerta_salon():
    salon = simpledialog.askstring("Puerta de Salón", "Ingrese el nombre del salón (ej: Salón A):")
    if salon:
        # sys.executable es la ruta al python.exe de tu entorno virtual
        subprocess.Popen([sys.executable, "proceso_salon.py", salon])

def abrir_arbol_asistencia():
    seccion = simpledialog.askstring("Árbol de Asistencia", "Ingrese la sección (ej. A):")
    if seccion:
        generar_arbol_asistencia(seccion.strip().upper())

def abrir_login_catedratico():
    def on_login(datos):
        abrir_arbol_catedratico(datos)
    LoginCatedratico(on_login)

# Interfaz gráfica
root = tk.Tk()
root.title("Registro de Personas - UMG Biométrico")

frame = ttk.Frame(root, padding="20")
frame.grid(row=0, column=0, sticky=(tk.W, tk.E))

ttk.Label(frame, text="Nombre *").grid(row=0, column=0, sticky=tk.W, pady=2)
entry_nombre = ttk.Entry(frame, width=40)
entry_nombre.grid(row=0, column=1, pady=2)

ttk.Label(frame, text="Apellido *").grid(row=1, column=0, sticky=tk.W, pady=2)
entry_apellido = ttk.Entry(frame, width=40)
entry_apellido.grid(row=1, column=1, pady=2)

ttk.Label(frame, text="Teléfono").grid(row=2, column=0, sticky=tk.W, pady=2)
entry_telefono = ttk.Entry(frame, width=40)
entry_telefono.grid(row=2, column=1, pady=2)

ttk.Label(frame, text="Correo electrónico *").grid(row=3, column=0, sticky=tk.W, pady=2)
entry_correo = ttk.Entry(frame, width=40)
entry_correo.grid(row=3, column=1, pady=2)

ttk.Label(frame, text="Tipo de persona").grid(row=4, column=0, sticky=tk.W, pady=2)
combo_tipo = ttk.Combobox(frame, values=['estudiante', 'catedratico', 'administrativo', 'operativo'], state='readonly')
combo_tipo.current(0)
combo_tipo.grid(row=4, column=1, pady=2)

ttk.Label(frame, text="Carrera").grid(row=5, column=0, sticky=tk.W, pady=2)
entry_carrera = ttk.Entry(frame, width=40)
entry_carrera.grid(row=5, column=1, pady=2)

ttk.Label(frame, text="Sección").grid(row=6, column=0, sticky=tk.W, pady=2)
entry_seccion = ttk.Entry(frame, width=40)
entry_seccion.grid(row=6, column=1, pady=2)

ttk.Button(frame, text="Guardar", command=guardar_persona).grid(row=7, column=0, columnspan=2, pady=15)
ttk.Button(frame, text="Limpiar", command=limpiar_formulario).grid(row=8, column=0, columnspan=2)
ttk.Button(frame, text="Eliminar Estudiante", command=eliminar_estudiante).grid(row=9, column=0, columnspan=2, pady=5)
ttk.Button(frame, text="Abrir Mapa de Memoria", command=abrir_mapa_memoria).grid(row=9, column=0, columnspan=2, pady=5)
ttk.Button(frame, text="Iniciar Puerta Principal (Cámara)", command=abrir_puerta_principal).grid(row=11, column=0, columnspan=2, pady=10)
ttk.Button(frame, text="Iniciar Puerta de Salón (Cámara)", command=abrir_puerta_salon).grid(row=12, column=0, columnspan=2, pady=5)
ttk.Button(frame, text="Ver Árbol de Asistencia", command=abrir_arbol_asistencia).grid(row=13, column=0, columnspan=2, pady=5)
ttk.Button(frame, text="Acceso Catedrático", command=abrir_login_catedratico).grid(row=13, column=0, columnspan=2, pady=5)

root.mainloop()