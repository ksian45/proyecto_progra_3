# memoria/gestor.py

class Bloque:
    def __init__(self, id_bloque):
        self.id = id_bloque
        self.ocupado = False
        self.proceso_id = None   # Carnet de la persona que genera el log

class GestorMemoria:
    def __init__(self, num_bloques=100, tam_bloque=512):
        """
        num_bloques: cantidad total de bloques en memoria.
        tam_bloque: tamaño fijo de cada bloque en bytes.
        """
        self.num_bloques = num_bloques
        self.tam_bloque = tam_bloque
        self.bloques = [Bloque(i) for i in range(num_bloques)]

    def first_fit(self, bytes_necesarios):
        """Devuelve el índice del primer bloque donde entre la solicitud, o -1 si no hay espacio."""
        bloques_requeridos = -(-bytes_necesarios // self.tam_bloque)  # división techo
        contiguos_libres = 0
        inicio = -1
        for i, bloque in enumerate(self.bloques):
            if not bloque.ocupado:
                if inicio == -1:
                    inicio = i
                contiguos_libres += 1
                if contiguos_libres >= bloques_requeridos:
                    return inicio
            else:
                inicio = -1
                contiguos_libres = 0
        return -1

    def asignar(self, proceso_id, bytes_necesarios):
        """Asigna memoria a un proceso (log de ingreso). Retorna True si se asignó, False en caso contrario."""
        indice = self.first_fit(bytes_necesarios)
        if indice == -1:
            return False
        bloques_requeridos = -(-bytes_necesarios // self.tam_bloque)
        for i in range(indice, indice + bloques_requeridos):
            self.bloques[i].ocupado = True
            self.bloques[i].proceso_id = proceso_id
        return True

    def liberar(self, proceso_id):
        """Libera todos los bloques ocupados por un proceso (log)."""
        for bloque in self.bloques:
            if bloque.ocupado and bloque.proceso_id == proceso_id:
                bloque.ocupado = False
                bloque.proceso_id = None

    def estado_memoria(self):
        """Devuelve una lista con el estado de cada bloque (0 = libre, 1 = ocupado)."""
        return [1 if b.ocupado else 0 for b in self.bloques]

    def bloques_libres(self):
        return sum(1 for b in self.bloques if not b.ocupado)

    def bloques_ocupados(self):
        return self.num_bloques - self.bloques_libres()