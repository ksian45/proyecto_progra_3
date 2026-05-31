class NodoAVL:
    def __init__(self, clave, datos):
        self.clave = clave          # carnet
        self.datos = datos          # diccionario con los campos
        self.izq = None
        self.der = None
        self.altura = 1

class ArbolAVL:
    def __init__(self):
        self.raiz = None

    def altura(self, nodo):
        return nodo.altura if nodo else 0

    def balance(self, nodo):
        return self.altura(nodo.izq) - self.altura(nodo.der) if nodo else 0

    def rotar_derecha(self, y):
        x = y.izq
        T2 = x.der
        x.der = y
        y.izq = T2
        y.altura = 1 + max(self.altura(y.izq), self.altura(y.der))
        x.altura = 1 + max(self.altura(x.izq), self.altura(x.der))
        return x

    def rotar_izquierda(self, x):
        y = x.der
        T2 = y.izq
        y.izq = x
        x.der = T2
        x.altura = 1 + max(self.altura(x.izq), self.altura(x.der))
        y.altura = 1 + max(self.altura(y.izq), self.altura(y.der))
        return y

    def insertar(self, nodo, clave, datos):
        if not nodo:
            return NodoAVL(clave, datos)
        if clave < nodo.clave:
            nodo.izq = self.insertar(nodo.izq, clave, datos)
        elif clave > nodo.clave:
            nodo.der = self.insertar(nodo.der, clave, datos)
        else:
            nodo.datos = datos  # actualizar
            return nodo

        nodo.altura = 1 + max(self.altura(nodo.izq), self.altura(nodo.der))
        balance = self.balance(nodo)

        # Rotaciones
        if balance > 1 and clave < nodo.izq.clave:
            return self.rotar_derecha(nodo)
        if balance < -1 and clave > nodo.der.clave:
            return self.rotar_izquierda(nodo)
        if balance > 1 and clave > nodo.izq.clave:
            nodo.izq = self.rotar_izquierda(nodo.izq)
            return self.rotar_derecha(nodo)
        if balance < -1 and clave < nodo.der.clave:
            nodo.der = self.rotar_derecha(nodo.der)
            return self.rotar_izquierda(nodo)
        return nodo

    def min_valor_nodo(self, nodo):
        actual = nodo
        while actual.izq:
            actual = actual.izq
        return actual

    def eliminar(self, nodo, clave):
        if not nodo:
            return nodo
        if clave < nodo.clave:
            nodo.izq = self.eliminar(nodo.izq, clave)
        elif clave > nodo.clave:
            nodo.der = self.eliminar(nodo.der, clave)
        else:
            # Nodo con un solo hijo o sin hijos
            if not nodo.izq:
                return nodo.der
            elif not nodo.der:
                return nodo.izq
            # Nodo con dos hijos: obtener el sucesor inorden (mínimo del subárbol derecho)
            temp = self.min_valor_nodo(nodo.der)
            nodo.clave = temp.clave
            nodo.datos = temp.datos
            nodo.der = self.eliminar(nodo.der, temp.clave)

        if not nodo:
            return nodo

        nodo.altura = 1 + max(self.altura(nodo.izq), self.altura(nodo.der))
        balance = self.balance(nodo)

        # Rotaciones si es necesario
        if balance > 1 and self.balance(nodo.izq) >= 0:
            return self.rotar_derecha(nodo)
        if balance < -1 and self.balance(nodo.der) <= 0:
            return self.rotar_izquierda(nodo)
        if balance > 1 and self.balance(nodo.izq) < 0:
            nodo.izq = self.rotar_izquierda(nodo.izq)
            return self.rotar_derecha(nodo)
        if balance < -1 and self.balance(nodo.der) > 0:
            nodo.der = self.rotar_derecha(nodo.der)
            return self.rotar_izquierda(nodo)

        return nodo

    # Método público para eliminar
    def remover(self, clave):
        self.raiz = self.eliminar(self.raiz, clave)

    def buscar(self, nodo, clave):
        if not nodo:
            return None
        if clave == nodo.clave:
            return nodo.datos
        elif clave < nodo.clave:
            return self.buscar(nodo.izq, clave)
        else:
            return self.buscar(nodo.der, clave)

    def inorden(self, nodo):
        if nodo:
            yield from self.inorden(nodo.izq)
            yield nodo.clave, nodo.datos
            yield from self.inorden(nodo.der)

    # Métodos públicos
    def agregar(self, clave, datos):
        self.raiz = self.insertar(self.raiz, clave, datos)

    def obtener(self, clave):
        return self.buscar(self.raiz, clave)

    def listar_todos(self):
        return list(self.inorden(self.raiz))