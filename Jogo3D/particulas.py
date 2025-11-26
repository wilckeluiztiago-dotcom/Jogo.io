"""
DEMONIOS VS HUMANOS - Sistema de Partículas
Autor: Luiz Tiago Wilcke

Gerencia efeitos visuais como explosões, sangue e impactos de laser.
"""

import pygame
import random
import math
from utils import *

class Particula:
    """Uma única partícula no mundo 3D."""
    
    def __init__(self, x, y, z, cor, tamanho, vida_util):
        self.x = x
        self.y = y
        self.z = z  # Altura (0 a 1)
        self.cor = cor
        self.tamanho = tamanho
        self.vida_util = vida_util
        self.vida_atual = vida_util
        
        # Velocidade aleatória
        angulo = random.uniform(0, 2 * math.pi)
        velocidade = random.uniform(0.5, 2.0)
        self.vx = math.cos(angulo) * velocidade
        self.vy = math.sin(angulo) * velocidade
        self.vz = random.uniform(-0.5, 0.5)  # Gravidade/Subida
        
    def atualizar(self, delta_time):
        """Atualiza posição e vida da partícula."""
        self.x += self.vx * delta_time
        self.y += self.vy * delta_time
        self.z += self.vz * delta_time
        
        # Gravidade simples
        self.vz -= 2.0 * delta_time
        
        # Chão
        if self.z < 0:
            self.z = 0
            self.vx *= 0.5
            self.vy *= 0.5
            
        self.vida_atual -= delta_time
        return self.vida_atual > 0

class SistemaParticulas:
    """Gerencia todas as partículas do jogo."""
    
    def __init__(self):
        self.particulas = []
        
    def adicionar_explosao(self, x, y, cor=(255, 100, 0), num_particulas=20):
        """Cria uma explosão de partículas."""
        for _ in range(num_particulas):
            p = Particula(
                x, y, 0.5,
                cor,
                random.randint(2, 5),
                random.uniform(0.5, 1.0)
            )
            self.particulas.append(p)
            
    def adicionar_sangue(self, x, y):
        """Cria efeito de sangue."""
        self.adicionar_explosao(x, y, cor=(200, 0, 0), num_particulas=15)
        
    def adicionar_impacto_laser(self, x, y):
        """Cria faíscas de laser."""
        self.adicionar_explosao(x, y, cor=(0, 255, 255), num_particulas=10)
        
    def atualizar(self, delta_time):
        """Atualiza todas as partículas."""
        self.particulas = [p for p in self.particulas if p.atualizar(delta_time)]
        
    def renderizar(self, tela, motor, jogador):
        """
        Renderiza partículas no mundo 3D.
        Usa o motor de raycasting para projeção correta.
        """
        jog_x, jog_y, jog_ang = jogador.obter_posicao()
        
        # Ordenar por distância (painter's algorithm)
        particulas_ordenadas = []
        for p in self.particulas:
            dist = math.sqrt((p.x - jog_x)**2 + (p.y - jog_y)**2)
            particulas_ordenadas.append((dist, p))
            
        particulas_ordenadas.sort(key=lambda x: x[0], reverse=True)
        
        largura_tela = tela.get_width()
        altura_tela = tela.get_height()
        
        for dist, p in particulas_ordenadas:
            if dist < 0.1: continue
            
            # Projeção similar aos sprites
            dx = p.x - jog_x
            dy = p.y - jog_y
            
            angulo_sprite = math.atan2(dy, dx)
            angulo_relativo = normalizar_angulo(angulo_sprite - jog_ang)
            
            if angulo_relativo > math.pi:
                angulo_relativo -= 2 * math.pi
                
            if abs(angulo_relativo) > METADE_FOV + 0.5:
                continue
                
            # Posição na tela
            tela_x = int((angulo_relativo / FOV + 0.5) * largura_tela)
            
            # Altura na tela (considerando Z)
            altura_projetada = int(FATOR_ESCALA / dist)
            tela_y = (altura_tela - altura_projetada) // 2
            
            # Ajuste vertical baseado no Z da partícula
            offset_z = int(altura_projetada * (0.5 - p.z))
            tela_y += offset_z
            
            # Tamanho da partícula diminui com distância
            tamanho_tela = max(1, int(p.tamanho * 5 / dist))
            
            pygame.draw.circle(tela, p.cor, (tela_x, tela_y), tamanho_tela)
