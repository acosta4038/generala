
from collections import Counter
from .dado import Dado

class GeneralaGame:
    def __init__(self, jugadores):
        self.jugadores = jugadores
        self.indice_actual = 0
        self.dados = [Dado() for _ in range(5)]
        self.lanzamientos_restantes = 3
    @property
    def jugador_actual(self):
        return self.jugadores[self.indice_actual]
    def reiniciar_turno(self):
        self.lanzamientos_restantes = 3
        for d in self.dados:
            d.bloqueado = False
    def siguiente_jugador(self):
        self.indice_actual = (self.indice_actual + 1) % len(self.jugadores)
        self.reiniciar_turno()
    def lanzar_dados(self):
        if self.lanzamientos_restantes<=0: return False
        for d in self.dados: d.lanzar()
        self.lanzamientos_restantes-=1
        return True
    def obtener_valores(self): return [d.valor for d in self.dados]
    @staticmethod
    def puntaje_categoria(categoria,valores):
        c=Counter(valores)
        if categoria in ["1","2","3","4","5","6"]:
            cara=int(categoria);return c[cara]*cara
        if categoria=="Escalera":
            sv=sorted(valores)
            return 20 if sv in ([1,2,3,4,5],[2,3,4,5,6]) else 0
        if categoria=="Full":
            vals=sorted(c.values());return 30 if vals==[2,3] else 0
        if categoria=="Póker": return 40 if 4 in c.values() else 0
        if categoria=="Generala": return 50 if 5 in c.values() else 0
        return 0
    def calcular_puntaje(self,cat): return self.puntaje_categoria(cat,self.obtener_valores())
    def ia_elegir_holds(self):
        from collections import Counter
        valores=self.obtener_valores(); c=Counter(valores)
        if not c:return set()
        most,_=c.most_common(1)[0]
        return {i for i,v in enumerate(valores) if v==most}
    def ia_mejor_categoria(self, jugador):
        """Devuelve la mejor categoría y su puntaje estimado para el jugador."""
        mejor_cat = None
        mejor_puntaje = -1
        valores = self.obtener_valores()

        for cat in jugador.categorias_disponibles():
            p = self.puntaje_categoria(cat, valores)
            if p > mejor_puntaje:
                mejor_puntaje = p
                mejor_cat = cat

        # Si no hay categorías disponibles (o todas dan 0)
        if mejor_cat is None:
            restantes = jugador.categorias_disponibles()
            if restantes:
                mejor_cat = restantes[0]
                mejor_puntaje = 0

        return mejor_cat, mejor_puntaje

