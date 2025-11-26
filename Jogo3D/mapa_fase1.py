"""
DEMONIOS VS HUMANOS - Mapa Fase 1
Autor: Luiz Tiago Wilcke

Fase inspirada no E1M1 do Doom
"""

import math
from utils import *

# 1 = Parede Pedra UAC
# 2 = Parede Metal
# 3 = Porta
# 4 = Janela
# 5 = Parede Tijolo Inferno

MAPA_FASE1 = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,1,1,3,1,1,1,1,1,1,1,1,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

SPAWNS_INIMIGOS = [
    (10, 2, "imp"),
    (15, 2, "imp"),
    (5, 5, "demon"),
    (12, 10, "cacodemon"),
    (16, 12, "imp"),
    (3, 12, "demon"),
    (8, 12, "imp"),
]

POSICAO_INICIAL_JOGADOR = (2, 2, 0)

POSICOES_ITENS = [
    ('vida', 4, 2),
    ('municao', 2, 4),
    ('vida', 18, 12),
    ('municao', 10, 12),
]

class Mapa:
    """Gerencia o mapa do jogo."""
    
    def __init__(self):
        self.dados = MAPA_FASE1
        self.largura = len(self.dados[0])
        self.altura = len(self.dados)
        
        self.mapa_texturas = {
            TILE_VAZIO: None,
            1: "pedra_uac",
            2: "metal",
            3: "porta",
            4: "metal",
            5: "tijolo",
        }
    
    def obter_tile(self, x, y):
        if x < 0 or y < 0 or y >= self.altura or x >= self.largura:
            return 1
        return self.dados[int(y)][int(x)]
    
    def e_parede(self, x, y):
        tile = self.obter_tile(x, y)
        return tile != TILE_VAZIO
    
    def obter_nome_textura(self, tipo_tile):
        return self.mapa_texturas.get(tipo_tile, "tijolo")
    
    def e_valido(self, x, y):
        return 0 <= x < self.largura and 0 <= y < self.altura
    
    def obter_spawn_jogador(self):
        return POSICAO_INICIAL_JOGADOR
    
    def obter_spawns_inimigos(self):
        return SPAWNS_INIMIGOS.copy()
    
    def obter_posicoes_itens(self):
        return POSICOES_ITENS.copy()
    
    def desenhar_minimap(self, surface, escala=10, pos_jogador=None):
        # (Mesma implementação do anterior, simplificada)
        import pygame
        for y in range(self.altura):
            for x in range(self.largura):
                tile = self.obter_tile(x, y)
                if tile != 0:
                    pygame.draw.rect(surface, (100, 100, 100), (x*escala, y*escala, escala, escala))
        
        if pos_jogador:
            jx, jy, _ = pos_jogador
            pygame.draw.circle(surface, (0, 255, 0), (int(jx*escala), int(jy*escala)), 3)
