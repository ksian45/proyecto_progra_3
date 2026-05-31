from memoria.gestor import GestorMemoria

gestor = GestorMemoria(20, 256)  # 20 bloques de 256 bytes para prueba

# Asignar un log de 1000 bytes (requiere 4 bloques de 256)
exito = gestor.asignar("20250001", 1000)
print("Asignación 20250001:", "Éxito" if exito else "Falló")
print("Estado:", gestor.estado_memoria())

# Asignar otro log
gestor.asignar("20250002", 500)
print("Estado después de segunda asignación:", gestor.estado_memoria())

# Liberar el primero
gestor.liberar("20250001")
print("Estado después de liberar 20250001:", gestor.estado_memoria())
print("Bloques libres:", gestor.bloques_libres())