import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
import sys
import subprocess
import db
from estructuras.avl import ArbolAVL
from biometrica.captura import capturar_foto
from reportes.pdf_gen import generar_carnet_pdf
from reportes.notificaciones import enviar_correo, enviar_whatsapp
from memoria.gestor import GestorMemoria
from grafo.visualizacion import mostrar_grafo_completo
from gestion_usuarios import abrir_gestion_usuarios
from login_catedratico import LoginCatedratico
from reportes.arbol_asistencia_catedratico import abrir_arbol_catedratico

# -------------------------------------------------------------------
# Estructuras de datos
# -------------------------------------------------------------------
arbol_estudiantes = ArbolAVL()
db.cargar_estudiantes(arbol_estudiantes)
gestor_memoria = GestorMemoria(num_bloques=100, tam_bloque=512)

# -------------------------------------------------------------------
# Funciones
# -------------------------------------------------------------------
def generar_carnet():
    return db.obtener_siguiente_carnet()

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
    password = None
    if datos['tipo'] == 'catedratico':
        p1 = entry_password.get()
        p2 = entry_password_confirm.get()
        if not p1 or not p2:
            messagebox.showwarning("Contraseña requerida", "El catedrático debe tener una contraseña.")
            return
        if p1 != p2:
            messagebox.showerror("Error", "Las contraseñas no coinciden.")
            return
        password = p1

    try:
        db.insertar_persona_bd(carnet, datos)
        if password:
            conn = db.conectar()
            cursor = conn.cursor()
            cursor.execute("UPDATE personas SET password = %s WHERE carnet = %s", (password, carnet))
            conn.commit()
            conn.close()
        arbol_estudiantes.agregar(carnet, datos)
        messagebox.showinfo("Éxito", f"Persona registrada con carnet {carnet}")

        # Diálogo de foto genérico
        tomar = messagebox.askyesno("Fotografía", "¿Desea capturar la fotografía de la persona ahora?")
        ruta = None
        if tomar:
            ruta = capturar_foto(carnet)
            if ruta:
                conn = db.conectar()
                cursor = conn.cursor()
                cursor.execute("UPDATE personas SET foto_ruta = %s WHERE carnet = %s", (ruta, carnet))
                conn.commit()
                conn.close()
                messagebox.showinfo("Foto guardada", f"Foto asociada al carnet {carnet}")

        # Generar PDF y notificaciones
        pdf_path = generar_carnet_pdf(carnet, datos, ruta_foto=ruta if tomar else None)

        # Envío de correo (configura aquí tus credenciales o déjalas en notificaciones.py)
        if datos.get('correo'):
            enviar_correo(
                destinatario=datos['correo'],
                asunto="Tu ID Digital UMG",
                mensaje=f"Adjunto tu identificación digital. Carnet: {carnet}",
                archivo_adjunto=pdf_path,
                remitente="notificacionesumgbiometria@gmail.com",        # ← Cambiar por tu correo
                password="mvpdtuyfbylnsnys"          # ← Cambiar por tu contraseña de aplicación
            )

        # WhatsApp con número limpio
        if datos.get('telefono'):
            telefono = ''.join(filter(str.isdigit, datos['telefono']))
            if telefono.startswith('502') and len(telefono) >= 11:
                numero = telefono
            elif len(telefono) == 8:
                numero = "502" + telefono
            else:
                numero = telefono
            mensaje = f"Registrado en UMG. Carnet: {carnet}. Revise su correo para el PDF."
            enviar_whatsapp(numero, mensaje)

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
    entry_password.delete(0, tk.END)
    entry_password_confirm.delete(0, tk.END)
    toggle_password_campos()
    actualizar_label_carrera()

def abrir_mapa_memoria():
    ventana_mem = tk.Toplevel(root)
    ventana_mem.title("Mapa de Memoria - Logs de Ingreso")
    ventana_mem.configure(bg='white')
    canvas = tk.Canvas(ventana_mem, width=600, height=400, bg='white')
    canvas.pack(padx=10, pady=10)

    def dibujar():
        canvas.delete("all")
        estado = gestor_memoria.estado_memoria()
        filas, columnas = 5, len(estado)//5
        for i, ocupado in enumerate(estado):
            f, c = i//columnas, i%columnas
            x1, y1 = c*25+10, f*25+10
            x2, y2 = x1+23, y1+23
            color = 'red' if ocupado else 'green'
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='black')
    tk.Button(ventana_mem, text="Actualizar", command=dibujar, bg="#003366", fg="white").pack()
    dibujar()

def abrir_puerta_principal():
    subprocess.Popen([sys.executable, "proceso_puerta.py"])

def abrir_puerta_salon():
    salon = simpledialog.askstring("Puerta de Salón", "Ingrese el nombre del salón (ej: Salón A):")
    if salon:
        subprocess.Popen([sys.executable, "proceso_salon.py", salon])

def abrir_login_catedratico():
    def on_login(datos):
        abrir_arbol_catedratico(datos)
    LoginCatedratico(on_login)

def abrir_gestion():
    abrir_gestion_usuarios(arbol_estudiantes)

# -------------------------------------------------------------------
# Interfaz gráfica principal
# -------------------------------------------------------------------
root = tk.Tk()
root.title("UMG - Registro Biométrico de Ingreso")
root.geometry("720x720")
root.minsize(600, 500)
root.configure(bg='#f0f4f8')

style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background='#f0f4f8')
style.configure('TLabel', background='#f0f4f8', font=('Arial', 10))
style.configure('TButton', font=('Arial', 10, 'bold'), foreground='white', background='#003366')
style.map('TButton', background=[('active', '#005599')])

# Logo y encabezado
if os.path.exists('logo_umg.png'):
    from PIL import Image, ImageTk
    img = Image.open('logo_umg.png').resize((90, 90), Image.LANCZOS)
    logo = ImageTk.PhotoImage(img)
    tk.Label(root, image=logo, bg='#f0f4f8').pack(pady=(15, 0))
    root.logo = logo

tk.Label(root, text="UNIVERSIDAD MARIANO GALVEZ", font=("Arial", 14, "bold"), fg='white', bg='#003366', pady=8).pack(fill=tk.X)
tk.Label(root, text="Sede Boca del Monte - Registro Biométrico", font=("Arial", 10, "italic"), fg='white', bg='#003366', pady=2).pack(fill=tk.X)

# Canvas con scroll
canvas = tk.Canvas(root, bg='#f0f4f8', highlightthickness=0)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

frame = ttk.Frame(canvas, padding="20")
canvas.create_window((0, 0), window=frame, anchor="nw")

def configurar_scroll(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
frame.bind("<Configure>", configurar_scroll)

# Función para crear entries
def crear_entry(parent, label, row):
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=4)
    entry = ttk.Entry(parent, width=45, font=('Arial', 10))
    entry.grid(row=row, column=1, pady=4)
    return entry

entry_nombre = crear_entry(frame, "Nombre *", 0)
entry_apellido = crear_entry(frame, "Apellido *", 1)
entry_telefono = crear_entry(frame, "Teléfono", 2)
entry_correo = crear_entry(frame, "Correo electrónico *", 3)

ttk.Label(frame, text="Tipo de persona").grid(row=4, column=0, sticky=tk.W, pady=4)
combo_tipo = ttk.Combobox(frame, values=['estudiante', 'catedratico', 'administrativo', 'operativo'],
                          state='readonly', width=30, font=('Arial', 10))
combo_tipo.current(0)
combo_tipo.grid(row=4, column=1, sticky=tk.W, pady=4)

# Campos de contraseña (ocultos inicialmente)
lbl_password = ttk.Label(frame, text="Contraseña *")
entry_password = ttk.Entry(frame, width=45, show="*")
lbl_password_confirm = ttk.Label(frame, text="Confirmar contraseña *")
entry_password_confirm = ttk.Entry(frame, width=45, show="*")

def toggle_password_campos(event=None):
    if combo_tipo.get() == 'catedratico':
        lbl_password.grid(row=5, column=0, sticky=tk.W, pady=4)
        entry_password.grid(row=5, column=1, pady=4)
        lbl_password_confirm.grid(row=6, column=0, sticky=tk.W, pady=4)
        entry_password_confirm.grid(row=6, column=1, pady=4)
    else:
        lbl_password.grid_remove()
        entry_password.grid_remove()
        lbl_password_confirm.grid_remove()
        entry_password_confirm.grid_remove()

# Etiqueta carrera/curso dinámica
lbl_carrera = ttk.Label(frame, text="Carrera")
lbl_carrera.grid(row=7, column=0, sticky=tk.W, pady=4)
entry_carrera = ttk.Entry(frame, width=45, font=('Arial', 10))
entry_carrera.grid(row=7, column=1, pady=4)

def actualizar_label_carrera(event=None):
    if combo_tipo.get() == 'catedratico':
        lbl_carrera.config(text="Curso")
    else:
        lbl_carrera.config(text="Carrera")

# Vincular evento de cambio de tipo para ambos
combo_tipo.bind('<<ComboboxSelected>>', lambda e: [toggle_password_campos(), actualizar_label_carrera()])

# Inicializar estados
toggle_password_campos()
actualizar_label_carrera()

entry_seccion = crear_entry(frame, "Sección", 8)

# -------------------------------------------------------------------
# Botones en cuadrícula
# -------------------------------------------------------------------
frame_botones = ttk.Frame(frame)
frame_botones.grid(row=9, column=0, columnspan=2, pady=(20, 10), sticky="nsew")
frame_botones.columnconfigure(0, weight=1)
frame_botones.columnconfigure(1, weight=1)

def boton(parent, texto, comando, bg='#003366', fg='white'):
    return tk.Button(parent, text=texto, command=comando, bg=bg, fg=fg,
                     font=('Arial', 10, 'bold'), relief='flat', padx=8, pady=6)

# Grupo Registro
grp_registro = ttk.LabelFrame(frame_botones, text="Registro", padding=10)
grp_registro.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
boton(grp_registro, "Guardar", guardar_persona).pack(fill=tk.X, pady=2)
boton(grp_registro, "Limpiar", limpiar_formulario).pack(fill=tk.X, pady=2)

# Grupo Gestión
grp_gestion = ttk.LabelFrame(frame_botones, text="Gestión", padding=10)
grp_gestion.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
boton(grp_gestion, "Gestionar Usuarios", abrir_gestion).pack(fill=tk.X, pady=2)
boton(grp_gestion, "Acceso Catedrático", abrir_login_catedratico).pack(fill=tk.X, pady=2)

# Grupo Mapas y Monitoreo
grp_mapas = ttk.LabelFrame(frame_botones, text="Mapas y Monitoreo", padding=10)
grp_mapas.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
boton(grp_mapas, "Mapa del Campus", mostrar_grafo_completo).pack(fill=tk.X, pady=2)
boton(grp_mapas, "Mapa de Memoria", abrir_mapa_memoria).pack(fill=tk.X, pady=2)

# Grupo Puertas (Cámaras)
grp_puertas = ttk.LabelFrame(frame_botones, text="Puertas (Cámaras)", padding=10)
grp_puertas.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
boton(grp_puertas, "Puerta Principal", abrir_puerta_principal, bg='#2e7d32').pack(fill=tk.X, pady=2)
boton(grp_puertas, "Puerta de Salón", abrir_puerta_salon, bg='#2e7d32').pack(fill=tk.X, pady=2)

# Scroll con rueda del ratón
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
canvas.bind_all("<MouseWheel>", _on_mousewheel)

root.mainloop()