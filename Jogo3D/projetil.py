"""
DEMONIOS VS HUMANOS - Sistema de Projéteis
Autor: Luiz Tiago Wilcke

Gerencia projéteis como tiros de laser e bolas de fogo.
"""

import math
from utils import *
from texturas import gerar_projetil_laser

class Projetil:
    """Classe base para projéteis."""
    
    def __init__(self, x, y, angulo, velocidade, dano, tipo="laser"):
        self.x = x
        self.y = y
        self.angulo = angulo
        self.velocidade = velocidade
        self.dano = dano
        self.tipo = tipo
        self.ativo = True
        
        # Sprite
        if tipo == "laser":
            self.sprite = gerar_projetil_laser()
        else:
            self.sprite = gerar_projetil_laser() # Placeholder para outros tipos
            
    def atualizar(self, delta_time, mapa, inimigos, jogador):
        """
        Atualiza posição e verifica colisões.
        Retorna True se atingiu algo (para criar efeito).
        """
        if not self.ativo:
            return None
            
        # Mover
        dx = math.cos(self.angulo) * self.velocidade * delta_time
        dy = math.sin(self.angulo) * self.velocidade * delta_time
        
        novo_x = self.x + dx
        novo_y = self.y + dy
        
        # Colisão com paredes
        if mapa.e_parede(novo_x, novo_y):
            self.ativo = False
            return ("parede", novo_x, novo_y)
            
        # Colisão com inimigos (se for tiro do jogador)
        if self.tipo == "laser":
            for inimigo in inimigos:
                if not inimigo.vivo: continue
                
                dist = distancia(novo_x, novo_y, inimigo.x, inimigo.y)
                if dist < 0.4:  # Raio de colisão do inimigo
                    inimigo.receber_dano(self.dano)
                    self.ativo = False
                    return ("inimigo", novo_x, novo_y)
                    
        # Atualizar posição
        self.x = novo_x
        self.y = novo_y
        
        # Remover se sair muito longe
        if not mapa.e_valido(self.x, self.y):
            self.ativo = False
            
        return None
