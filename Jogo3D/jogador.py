"""
DOOM BAR 3D - Classe do Jogador
Autor: Luiz Tiago Wilcke

Controla movimento, rotação e estado do jogador
"""

import math
import pygame
from utils import *

class Jogador:
    """Representa o jogador no jogo."""
    
    def __init__(self, x, y, angulo, mapa):
        """
        Inicializa o jogador.
        
        Args:
            x, y: Posição inicial
            angulo: Ângulo de visão inicial (radianos)
            mapa: Referência ao objeto Mapa
        """
        self.x = x
        self.y = y
        self.angulo = normalizar_angulo(angulo)
        self.mapa = mapa
        
        # Estado
        self.vida = VIDA_MAXIMA
        self.municao = MUNICAO_INICIAL
        self.vivo = True
        
        # Cooldown de tiro
        self.ultimo_tiro = 0
        
    def mover(self, direcao, delta_time):
        """
        Move o jogador em uma direção.
        
        Args:
            direcao: 'frente', 'tras', 'esquerda', 'direita'
            delta_time: Tempo desde último frame
        """
        if not self.vivo:
            return
        
        velocidade = VELOCIDADE_MOVIMENTO * delta_time
        
        # Calcular vetores de movimento
        if direcao == 'frente':
            novo_x = self.x + math.cos(self.angulo) * velocidade
            novo_y = self.y + math.sin(self.angulo) * velocidade
        elif direcao == 'tras':
            novo_x = self.x - math.cos(self.angulo) * velocidade
            novo_y = self.y - math.sin(self.angulo) * velocidade
        elif direcao == 'esquerda':
            novo_x = self.x + math.cos(self.angulo - math.pi/2) * velocidade
            novo_y = self.y + math.sin(self.angulo - math.pi/2) * velocidade
        elif direcao == 'direita':
            novo_x = self.x + math.cos(self.angulo + math.pi/2) * velocidade
            novo_y = self.y + math.sin(self.angulo + math.pi/2) * velocidade
        else:
            return
        
        # Verificar colisão antes de mover
        if not self._colidiu(novo_x, novo_y):
            self.x = novo_x
            self.y = novo_y
    
    def rotacionar(self, delta_angulo):
        """
        Rotaciona o jogador.
        
        Args:
            delta_angulo: Mudança no ângulo (radianos)
        """
        # Permitir rotação mesmo morto (Death Cam)
        self.angulo = normalizar_angulo(self.angulo + delta_angulo)
    
    def atirar(self, tempo_atual):
        """
        Tenta atirar a arma.
        
        Args:
            tempo_atual: Tempo atual do jogo em segundos
            
        Returns:
            True se atirou, False se não pode atirar
        """
        if not self.vivo:
            return False
        
        # Verificar cooldown
        if tempo_atual - self.ultimo_tiro < TAXA_DISPARO:
            return False
        
        # Verificar munição
        if self.municao < CUSTO_TIRO:
            return False
        
        # Atirar
        self.municao -= CUSTO_TIRO
        self.ultimo_tiro = tempo_atual
        
        return True
    
    def receber_dano(self, quantidade):
        """
        Jogador recebe dano.
        
        Args:
            quantidade: Quantidade de dano
        """
        if not self.vivo:
            return
        
        self.vida -= quantidade
        
        if self.vida <= 0:
            self.vida = 0
            self.vivo = False
    
    def curar(self, quantidade):
        """Cura o jogador."""
        self.vida = min(self.vida + quantidade, VIDA_MAXIMA)
    
    def adicionar_municao(self, quantidade):
        """Adiciona munição."""
        self.municao = min(self.municao + quantidade, MUNICAO_MAXIMA)
    
    def _colidiu(self, x, y):
        """
        Verifica se a posição colide com uma parede.
        
        Args:
            x, y: Posição a verificar
            
        Returns:
            True se colidiu, False caso contrário
        """
        # Verificar múltiplos pontos ao redor do jogador (círculo de colisão)
        for angulo in [0, math.pi/4, math.pi/2, 3*math.pi/4, math.pi,
                      5*math.pi/4, 3*math.pi/2, 7*math.pi/4]:
            check_x = x + math.cos(angulo) * RAIO_COLISAO
            check_y = y + math.sin(angulo) * RAIO_COLISAO
            
            if self.mapa.e_parede(check_x, check_y):
                return True
        
        return False
    
    def obter_posicao(self):
        """Retorna posição atual como tupla (x, y, angulo)."""
        return (self.x, self.y, self.angulo)
    
    def obter_direcao(self):
        """Retorna vetor de direção (cos, sin) do ângulo atual."""
        return (math.cos(self.angulo), math.sin(self.angulo))
