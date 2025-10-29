
class Jugador:
    def __init__(self, nombre, es_humano=True):
        self.nombre = nombre
        self.es_humano = es_humano
        self.puntajes = {}
        self.total = 0

    def asignar_puntaje(self, categoria, valor):
        if categoria in self.puntajes:
            raise ValueError(f"La categoría {categoria} ya fue utilizada.")
        self.puntajes[categoria] = int(valor)
        self.total = sum(self.puntajes.values())

    def obtener_puntaje_total(self):
        return self.total

    def categorias_disponibles(self):
        todas = ["1","2","3","4","5","6","Escalera","Full","Póker","Generala"]
        return [c for c in todas if c not in self.puntajes]
