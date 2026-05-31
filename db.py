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

def obtener_todos_estudiantes():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM personas WHERE tipo != 'catedratico'")
    estudiantes = cursor.fetchall()
    conn.close()
    return estudiantes

def eliminar_todos_estudiantes():
    conn = conectar()
    cursor = conn.cursor()
    # Eliminar registros de ingreso asociados a estudiantes
    cursor.execute("DELETE FROM registros_ingreso WHERE carnet IN (SELECT carnet FROM personas WHERE tipo != 'catedratico')")
    # Eliminar personas que no sean catedráticos
    cursor.execute("DELETE FROM personas WHERE tipo != 'catedratico'")
    conn.commit()
    conn.close()

def obtener_siguiente_carnet():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(CAST(carnet AS UNSIGNED)) FROM personas WHERE carnet LIKE '2025%'")
    max_carnet = cursor.fetchone()[0]
    conn.close()
    if max_carnet is None:
        return "202500001"
    return str(max_carnet + 1)