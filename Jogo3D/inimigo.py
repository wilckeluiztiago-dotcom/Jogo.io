"""
DEMONIOS VS HUMANOS - Sistema de Inimigos
Autor: Luiz Tiago Wilcke

IA e comportamento dos demônios
"""

import math
import random
from utils import *
from texturas import gerar_sprite_inimigo, gerar_sprite_imp, gerar_sprite_cacodemon

class Inimigo:
    """Classe base para inimigos."""
    
    def __init__(self, x, y, tipo="imp"):
        self.x = x
        self.y = y
        self.tipo = tipo
        self.vivo = True
        self.estado = "patrulha" # patrulha, perseguicao, ataque, dor
        self.tempo_estado = 0
        
        # Configurar atributos baseados no tipo
        if tipo == "imp":
            self.vida = 60
            self.velocidade = 2.0
            self.dano = 10
            self.distancia_ataque = 8.0 # Ataca de longe
            self.sprite_base = gerar_sprite_imp()
            self.voador = False
        elif tipo == "cacodemon":
            self.vida = 150
            self.velocidade = 1.5
            self.dano = 20
            self.distancia_ataque = 6.0
            self.sprite_base = gerar_sprite_cacodemon()
            self.voador = True
        else: # Demon padrão
            self.vida = 100
            self.velocidade = 3.0
            self.dano = 15
            self.distancia_ataque = 1.5 # Corpo a corpo
            self.sprite_base = gerar_sprite_inimigo()
            self.voador = False
            
        self.sprite = self.sprite_base
        self.z = 0.5 if self.voador else 0 # Altura do chão
        
    def receber_dano(self, dano):
        """Recebe dano e reage."""
        self.vida -= dano
        self.estado = "dor"
        self.tempo_estado = 0.5 # Tempo atordoado
        
        if self.vida <= 0:
            self.vivo = False
            
    def atualizar(self, jogador, tempo_atual, delta_time, mapa):
        """Atualiza IA do inimigo."""
        if not self.vivo: return
        
        dist = distancia(self.x, self.y, jogador.x, jogador.y)
        visivel = linha_de_visao(self.x, self.y, jogador.x, jogador.y, mapa.dados)
        
        # Máquina de estados simples
        if self.estado == "dor":
            self.tempo_estado -= delta_time
            if self.tempo_estado <= 0:
                self.estado = "perseguicao"
            return # Não faz nada enquanto sente dor
            
        if self.estado == "patrulha":
            if visivel and dist < 15.0:
                self.estado = "perseguicao"
            else:
                # Movimento aleatório simples
                self.tempo_estado -= delta_time
                if self.tempo_estado <= 0:
                    self.tempo_estado = random.uniform(1.0, 3.0)
                    self.angulo_patrulha = random.uniform(0, 2 * math.pi)
                
                # Mover
                novo_x = self.x + math.cos(self.angulo_patrulha) * (self.velocidade * 0.5) * delta_time
                novo_y = self.y + math.sin(self.angulo_patrulha) * (self.velocidade * 0.5) * delta_time
                
                if not mapa.e_parede(novo_x, novo_y):
                    self.x = novo_x
                    self.y = novo_y
                else:
                    self.tempo_estado = 0 # Mudar direção
                
        elif self.estado == "perseguicao":
            if dist < self.distancia_ataque and visivel:
                self.estado = "ataque"
                self.tempo_estado = 1.0 # Tempo de preparação
            elif visivel:
                # Mover em direção ao jogador
                dx = jogador.x - self.x
                dy = jogador.y - self.y
                angulo = math.atan2(dy, dx)
                
                novo_x = self.x + math.cos(angulo) * self.velocidade * delta_time
                novo_y = self.y + math.sin(angulo) * self.velocidade * delta_time
                
                if not mapa.e_parede(novo_x, novo_y):
                    self.x = novo_x
                    self.y = novo_y
            else:
                self.estado = "patrulha"
                
        elif self.estado == "ataque":
            self.tempo_estado -= delta_time
            if self.tempo_estado <= 0:
                # O ataque real é tratado no main para criar projéteis
                self.estado = "perseguicao"
                return "atacar" # Sinal para o main
                
        # Animação de flutuação para cacodemon
        if self.voador:
            self.z = 0.5 + math.sin(tempo_atual * 2) * 0.1
            
        return None
