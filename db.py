import mysql.connector

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="admin123",   # <-- Cambiar aquí
        database="umg_biometrico"
    )

def cargar_estudiantes(arbol_avl):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM personas")
    for fila in cursor:
        carnet = fila.pop('carnet')
        arbol_avl.agregar(carnet, fila)
    conn.close()

def cargar_lista_negra(tabla_hash):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT carnet, motivo, fecha_restriccion FROM lista_negra")
    for fila in cursor:
        carnet = fila['carnet']
        tabla_hash.insertar(carnet, fila)
    conn.close()

def insertar_persona_bd(carnet, datos):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO personas (carnet, nombre, apellido, telefono, correo, tipo, carrera, seccion)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (carnet, datos['nombre'], datos['apellido'], datos['telefono'],
          datos['correo'], datos['tipo'], datos['carrera'], datos['seccion']))
    conn.commit()
    conn.close()

def eliminar_persona_bd(carnet):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM personas WHERE carnet = %s", (carnet,))
    conn.commit()
    conn.close()

def verificar_catedratico(carnet, password):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM personas WHERE carnet = %s AND tipo = 'catedratico' AND password = %s", (carnet, password))
    resultado = cursor.fetchone()
    conn.close()
    return resultado