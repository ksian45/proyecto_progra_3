import tkinter as tk
from tkinter import messagebox
import db

class LoginCatedratico:
    def __init__(self, on_success):
        self.on_success = on_success  # callback que recibe (datos_catedratico)
        self.ventana = tk.Toplevel()
        self.ventana.title("Acceso Catedrático")
        self.ventana.geometry("300x200")
        self.ventana.resizable(False, False)

        tk.Label(self.ventana, text="Carnet:").pack(pady=5)
        self.entry_carnet = tk.Entry(self.ventana)
        self.entry_carnet.pack()

        tk.Label(self.ventana, text="Contraseña:").pack(pady=5)
        self.entry_pass = tk.Entry(self.ventana, show="*")
        self.entry_pass.pack()

        tk.Button(self.ventana, text="Ingresar", command=self.validar).pack(pady=15)

    def validar(self):
        carnet = self.entry_carnet.get().strip()
        password = self.entry_pass.get().strip()
        if not carnet or not password:
            messagebox.showwarning("Campos incompletos", "Ingrese carnet y contraseña")
            return
        datos = db.verificar_catedratico(carnet, password)
        if datos:
            self.ventana.destroy()
            self.on_success(datos)
        else:
            messagebox.showerror("Error", "Credenciales inválidas o no es catedrático")