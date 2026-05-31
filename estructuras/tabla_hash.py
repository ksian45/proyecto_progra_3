class TablaHash:
    def __init__(self, tamanio=101):
        self.tamanio = tamanio
        self.tabla = [[] for _ in range(tamanio)]  # encadenamiento

    def _hash(self, clave):
        try:
            num = int(clave) if isinstance(clave, str) else clave
        except ValueError:
            num = hash(clave)
        return num % self.tamanio

    def insertar(self, clave, valor):
        indice = self._hash(clave)
        bucket = self.tabla[indice]
        for i, (k, v) in enumerate(bucket):
            if k == clave:
                bucket[i] = (clave, valor)  # actualiza
                return
        bucket.append((clave, valor))

    def buscar(self, clave):
        indice = self._hash(clave)
        for k, v in self.tabla[indice]:
            if k == clave:
                return v
        return None

    def eliminar(self, clave):
        indice = self._hash(clave)
        bucket = self.tabla[indice]
        for i, (k, v) in enumerate(bucket):
            if k == clave:
                del bucket[i]
                return True
        return False