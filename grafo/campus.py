# grafo/campus.py

import heapq

class GrafoCampus:
    def __init__(self):
        self.adyacencia = {}

    def agregar_nodo(self, nombre):
        if nombre not in self.adyacencia:
            self.adyacencia[nombre] = []

    def agregar_arista(self, nodo1, nodo2, peso):
        self.agregar_nodo(nodo1)
        self.agregar_nodo(nodo2)
        self.adyacencia[nodo1].append((nodo2, peso))
        self.adyacencia[nodo2].append((nodo1, peso))

    def dijkstra(self, origen, destino):
        distancias = {nodo: float('inf') for nodo in self.adyacencia}
        distancias[origen] = 0
        predecesor = {nodo: None for nodo in self.adyacencia}
        cola = [(0, origen)]

        while cola:
            dist_actual, actual = heapq.heappop(cola)
            if dist_actual > distancias[actual]:
                continue
            if actual == destino:
                break
            for vecino, peso in self.adyacencia[actual]:
                nueva_dist = dist_actual + peso
                if nueva_dist < distancias[vecino]:
                    distancias[vecino] = nueva_dist
                    predecesor[vecino] = actual
                    heapq.heappush(cola, (nueva_dist, vecino))

        if distancias[destino] == float('inf'):
            return None, float('inf')

        ruta = []
        actual = destino
        while actual is not None:
            ruta.append(actual)
            actual = predecesor[actual]
        ruta.reverse()
        return ruta, distancias[destino]

grafo = GrafoCampus()

def inicializar_grafo():
    # Nodos de ejemplo (reemplaza con los reales cuando los tengas)
    grafo.agregar_nodo("Entrada Principal")
    grafo.agregar_nodo("Pasillo Central")
    grafo.agregar_nodo("Salón A")
    grafo.agregar_nodo("Salón B")
    grafo.agregar_nodo("Salón C")
    grafo.agregar_nodo("Administración")
    grafo.agregar_nodo("Laboratorio")
    grafo.agregar_nodo("Cafetería")

    # Aristas de ejemplo
    grafo.agregar_arista("Entrada Principal", "Pasillo Central", 5)
    grafo.agregar_arista("Pasillo Central", "Salón A", 10)
    grafo.agregar_arista("Pasillo Central", "Salón B", 12)
    grafo.agregar_arista("Pasillo Central", "Salón C", 15)
    grafo.agregar_arista("Pasillo Central", "Administración", 8)
    grafo.agregar_arista("Pasillo Central", "Laboratorio", 18)
    grafo.agregar_arista("Pasillo Central", "Cafetería", 20)
    grafo.agregar_arista("Laboratorio", "Cafetería", 5)

inicializar_grafo()