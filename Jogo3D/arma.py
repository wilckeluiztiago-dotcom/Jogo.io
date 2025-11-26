"""
DEMONIOS VS HUMANOS - Sistema de Armas
Autor: Luiz Tiago Wilcke

Sistema de armas e combate
"""

import pygame
import math
from utils import *
from texturas import gerar_sprite_arma_demonio, gerar_sprite_arma_laser
from projetil import Projetil

class Arma:
    """Classe base para armas."""
    def __init__(self, nome, sprite, dano, taxa_disparo):
        self.nome = nome
        self.sprite = sprite
        self.sprite_original = sprite.copy()
        self.dano = dano
        self.taxa_disparo = taxa_disparo
        self.tempo_desde_ultimo_tiro = 0
        self.atirando = False
        self.tempo_animacao = 0
        self.duracao_animacao = 0.2
        self.escala = 0.5
        
    def pode_atirar(self, tempo_atual):
        return tempo_atual - self.tempo_desde_ultimo_tiro >= self.taxa_disparo
        
    def atirar(self, tempo_atual):
        if self.pode_atirar(tempo_atual):
            self.tempo_desde_ultimo_tiro = tempo_atual
            self.atirando = True
            self.tempo_animacao = 0
            return True
        return False
        
    def atualizar(self, delta_time):
        if self.atirando:
            self.tempo_animacao += delta_time
            if self.tempo_animacao >= self.duracao_animacao:
                self.atirando = False
                self.tempo_animacao = 0
                
    def renderizar(self, tela):
        largura_tela = tela.get_width()
        altura_tela = tela.get_height()
        
        sprite_largura = int(self.sprite.get_width() * self.escala)
        sprite_altura = int(self.sprite.get_height() * self.escala)
        
        pos_x = (largura_tela - sprite_largura) // 2
        pos_y = altura_tela - sprite_altura
        
        if self.atirando:
            progresso = self.tempo_animacao / self.duracao_animacao
            recuo = int(20 * math.sin(progresso * math.pi))
            pos_y += recuo
            
            # Flash de tiro (opcional, pode ser melhorado)
            if progresso < 0.3:
                # Desenhar flash simples
                pass
                
        sprite_escalado = pygame.transform.scale(self.sprite, (sprite_largura, sprite_altura))
        tela.blit(sprite_escalado, (pos_x, pos_y))

class ArmaCabecaDemonio(Arma):
    """Arma corpo-a-corpo."""
    def __init__(self):
        super().__init__("Cabeça de Demônio", gerar_sprite_arma_demonio(), 25, 0.5)
        
    def verificar_acerto(self, jogador, inimigos, mapa):
        # Lógica de hitscan curto alcance (mordida)
        jog_x, jog_y, jog_ang = jogador.obter_posicao()
        
        melhor_inimigo = None
        melhor_dist = 2.0  # Alcance curto
        
        for inimigo in inimigos:
            if not inimigo.vivo: continue
            
            dist = distancia(jog_x, jog_y, inimigo.x, inimigo.y)
            if dist > melhor_dist: continue
            
            # Verificar ângulo
            dx = inimigo.x - jog_x
            dy = inimigo.y - jog_y
            angulo_inimigo = math.atan2(dy, dx)
            diff = abs(normalizar_angulo(angulo_inimigo - jog_ang))
            
            if diff < 0.5: # Cone de ataque
                melhor_inimigo = inimigo
                melhor_dist = dist
                
        return melhor_inimigo

class ArmaLaser(Arma):
    """Arma de laser futurista."""
    def __init__(self):
        super().__init__("Laser Plasma", gerar_sprite_arma_laser(), 40, 0.2)
        
    def criar_projetil(self, jogador):
        x, y, ang = jogador.obter_posicao()
        # Ajustar posição inicial para não colidir com jogador
        x += math.cos(ang) * 0.5
        y += math.sin(ang) * 0.5
        return Projetil(x, y, ang, 15.0, self.dano, "laser")

class GerenciadorArmas:
    """Gerencia troca de armas."""
    def __init__(self):
        self.armas = [ArmaCabecaDemonio(), ArmaLaser()]
        self.indice_atual = 1 # Começar com laser
        
    def obter_arma_atual(self):
        return self.armas[self.indice_atual]
        
    def trocar_arma(self):
        self.indice_atual = (self.indice_atual + 1) % len(self.armas)
        
    def selecionar_arma(self, indice):
        if 0 <= indice < len(self.armas):
            self.indice_atual = indice
