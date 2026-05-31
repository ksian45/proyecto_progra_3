from estructuras.avl import ArbolAVL
from estructuras.tabla_hash import TablaHash
import db

# Probar carga de estudiantes en AVL
arbol = ArbolAVL()
try:
    db.cargar_estudiantes(arbol)
    print("Estudiantes cargados en AVL:")
    for carnet, datos in arbol.listar_todos():
        print(f"  {carnet} - {datos['nombre']} {datos['apellido']}")

    est = arbol.obtener("20250001")
    print(f"\nBúsqueda carnet 20250001: {est}")
except Exception as e:
    print("Error al cargar estudiantes:", e)

# Probar lista negra
lista_negra = TablaHash()
try:
    db.cargar_lista_negra(lista_negra)
    restriccion = lista_negra.buscar("20250001")
    print(f"\nLista negra (20250001): {restriccion}")
except Exception as e:
    print("Error en lista negra:", e)