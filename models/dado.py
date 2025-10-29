
import random
class Dado:
    def __init__(self):
        self.valor = 1
        self.bloqueado = False
    def lanzar(self):
        if not self.bloqueado:
            self.valor = random.randint(1,6)
    def toggle_bloqueado(self):
        self.bloqueado = not self.bloqueado
    def set_valor(self,v):
        self.valor = int(v)
