"""
DOOM BAR 3D - Motor de Raycasting
Autor: Luiz Tiago Wilcke

Renderiza o mundo 3D usando raycasting (técnica do Doom original)
"""

import pygame
import math
import numpy as np
from utils import *
from texturas import obter_textura

class MotorRaycasting:
    """Motor de renderização 3D por raycasting."""
    
    def __init__(self, tela, mapa):
        """
        Inicializa o motor.
        
        Args:
            tela: Superfície pygame para renderizar
            mapa: Objeto Mapa
        """
        self.tela = tela
        self.mapa = mapa
        self.largura = LARGURA_TELA
        self.altura = ALTURA_TELA
        
        # Cache de texturas
        self.texturas = {}
        
        # Cores
        self.cor_piso = CORES['marrom']
        self.cor_teto = CORES['cinza_escuro']
    
    def renderizar(self, jogador, sprites=[]):
        """
        Renderiza um frame completo.
        
        Args:
            jogador: Objeto Jogador
            sprites: Lista de objetos com posição para renderizar como sprites
        """
        # Limpar tela
        self.tela.fill(CORES['preto'])
        
        # Renderizar piso e teto
        self._renderizar_piso_teto()
        
        # Renderizar paredes (raycasting)
        z_buffer = self._renderizar_paredes(jogador)
        
        # Renderizar sprites (inimigos, itens)
        if sprites:
            self._renderizar_sprites(jogador, sprites, z_buffer)
    
    def _renderizar_piso_teto(self):
        """Renderiza piso e teto simples."""
        # Teto (metade superior)
        pygame.draw.rect(self.tela, self.cor_teto,
                        (0, 0, self.largura, self.altura // 2))
        
        # Piso (metade inferior)
        pygame.draw.rect(self.tela, self.cor_piso,
                        (0, self.altura // 2, self.largura, self.altura // 2))
    
    def _renderizar_paredes(self, jogador):
        """
        Renderiza paredes usando raycasting.
        
        Args:
            jogador: Objeto Jogador
            
        Returns:
            Lista com distâncias (z-buffer) para cada coluna
        """
        z_buffer = [0] * self.largura
        
        jog_x, jog_y, jog_ang = jogador.obter_posicao()
        
        # Para cada coluna da tela (ray)
        for x in range(0, self.largura, 2):  # Renderizar a cada 2 pixels para performance
            # Calcular ângulo do raio
            raio_angulo = (jog_ang - METADE_FOV) + (x / self.largura) * FOV
            
            # Lançar o raio
            resultado = self._lancar_raio(jog_x, jog_y, raio_angulo)
            
            if resultado:
                distancia, lado, hit_x, hit_y, tipo_parede = resultado
                
                # Correção de fish-eye
                distancia *= math.cos(raio_angulo - jog_ang)
                
                # Calcular altura da parede projetada
                if distancia > 0.1:  # Evitar divisão por zero
                    altura_parede = int(FATOR_ESCALA / distancia)
                else:
                    altura_parede = self.altura
                
                # Limitar altura
                altura_parede = min(altura_parede, self.altura * 2)
                
                # Calcular posição vertical
                topo = (self.altura - altura_parede) // 2
                base = topo + altura_parede
                
                # Obter textura
                textura = self._obter_textura_parede(tipo_parede)
                
                # Calcular coordenada de textura
                if lado == 0:  # Parede vertical
                    tex_x = int((hit_y % 1.0) * textura.get_width())
                else:  # Parede horizontal
                    tex_x = int((hit_x % 1.0) * textura.get_width())
                
                # Escalar e desenhar coluna de textura
                coluna = textura.subsurface((tex_x, 0, 1, textura.get_height()))
                coluna_escalada = pygame.transform.scale(coluna, (2, altura_parede))
                
                # Aplicar sombreamento baseado na distância
                fator_sombra = clamp(1.0 - (distancia / DISTANCIA_MAXIMA), 0.3, 1.0)
                
                # Escurecer se for parede perpendicular
                if lado == 1:
                    fator_sombra *= 0.7
                
                # Aplicar sombra
                if fator_sombra < 0.99:
                    coluna_escalada = self._aplicar_sombra(coluna_escalada, fator_sombra)
                
                # Desenhar na tela
                self.tela.blit(coluna_escalada, (x, topo))
                
                # Guardar distância no z-buffer
                z_buffer[x] = distancia
                if x + 1 < self.largura:
                    z_buffer[x + 1] = distancia
        
        return z_buffer
    
    def _lancar_raio(self, origem_x, origem_y, angulo):
        """
        Lança um raio e detecta colisão com parede.
        
        Args:
            origem_x, origem_y: Posição de origem do raio
            angulo: Ângulo do raio
            
        Returns:
            Tupla (distancia, lado, hit_x, hit_y, tipo_parede) ou None
        """
        # Direção do raio
        dir_x = math.cos(angulo)
        dir_y = math.sin(angulo)
        
        # Posição no grid
        map_x = int(origem_x)
        map_y = int(origem_y)
        
        # Distância para próxima linha do grid
        if dir_x != 0:
            delta_dist_x = abs(1 / dir_x)
        else:
            delta_dist_x = float('inf')
        
        if dir_y != 0:
            delta_dist_y = abs(1 / dir_y)
        else:
            delta_dist_y = float('inf')
        
        # Direção do passo
        if dir_x < 0:
            step_x = -1
            side_dist_x = (origem_x - map_x) * delta_dist_x
        else:
            step_x = 1
            side_dist_x = (map_x + 1.0 - origem_x) * delta_dist_x
        
        if dir_y < 0:
            step_y = -1
            side_dist_y = (origem_y - map_y) * delta_dist_y
        else:
            step_y = 1
            side_dist_y = (map_y + 1.0 - origem_y) * delta_dist_y
        
        # DDA (Digital Differential Analyzer)
        hit = False
        lado = 0  # 0 = vertical, 1 = horizontal
        max_passos = 50
        
        for _ in range(max_passos):
            # Avançar para próxima célula do grid
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                lado = 0
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                lado = 1
            
            # Verificar se atingiu uma parede
            if self.mapa.e_parede(map_x, map_y):
                hit = True
                break
        
        if not hit:
            return None
        
        # Calcular distância
        if lado == 0:
            dist = side_dist_x - delta_dist_x
        else:
            dist = side_dist_y - delta_dist_y
        
        # Calcular ponto exato de colisão
        if lado == 0:
            hit_y = origem_y + dist * dir_y
            hit_x = map_x
        else:
            hit_x = origem_x + dist * dir_x
            hit_y = map_y
        
        # Tipo de parede
        tipo_parede = self.mapa.obter_tile(map_x, map_y)
        
        return (dist, lado, hit_x, hit_y, tipo_parede)
    
    def _obter_textura_parede(self, tipo_tile):
        """Obt ém textura para um tipo de tile."""
        nome_tex = self.mapa.obter_nome_textura(tipo_tile)
        
        if nome_tex not in self.texturas:
            self.texturas[nome_tex] = obter_textura(nome_tex)
        
        return self.texturas[nome_tex]
    
    def _aplicar_sombra(self, surface, fator):
        """Aplica sombreamento a uma superfície."""
        # Criar cópia
        sombreado = surface.copy()
        
        # Criar overlay escuro
        overlay = pygame.Surface(sombreado.get_size())
        overlay.fill((0, 0, 0))
        overlay.set_alpha(int((1 - fator) * 255))
        
        # Aplicar
        sombreado.blit(overlay, (0, 0))
        
        return sombreado
    
    def _renderizar_sprites(self, jogador, sprites, z_buffer):
        """
        Renderiza sprites (inimigos, itens) com billboarding.
        
        Args:
            jogador: Objeto Jogador
            sprites: Lista de objetos com atributo 'x', 'y', 'sprite'
            z_buffer: Lista de distâncias das paredes
        """
        jog_x, jog_y, jog_ang = jogador.obter_posicao()
        
        # Calcular distância e ângulo para cada sprite
        sprite_data = []
        for sprite in sprites:
            # Vetor do jogador para o sprite
            sprite_x = sprite.x - jog_x
            sprite_y = sprite.y - jog_y
            
            # Distância
            dist = math.sqrt(sprite_x**2 + sprite_y**2)
            
            # Ângulo relativo à câmera
            angulo_sprite = math.atan2(sprite_y, sprite_x)
            angulo_relativo = normalizar_angulo(angulo_sprite - jog_ang)
            
            # Ajustar para -pi a pi
            if angulo_relativo > math.pi:
                angulo_relativo -= 2 * math.pi
            
            sprite_data.append((dist, angulo_relativo, sprite))
        
        # Ordenar por distância (mais longe primeiro)
        sprite_data.sort(reverse=True, key=lambda x: x[0])
        
        # Renderizar cada sprite
        for dist, angulo_rel, sprite in sprite_data:
            # Verificar se está no campo de visão
            if abs(angulo_rel) > METADE_FOV + 0.5:  # Margem extra
                continue
            
            # Calcular posição na tela
            tela_x = int((angulo_rel / FOV + 0.5) * self.largura)
            
            # Calcular tamanho do sprite
            if dist > 0.1:
                tamanho = int(FATOR_ESCALA / dist)
            else:
                tamanho = self.altura
            
            # Limitar tamanho
            tamanho = min(tamanho, self.altura)
            
            # Obter textura do sprite
            tex_sprite = sprite.sprite
            
            # Escalar sprite
            sprite_escalado = pygame.transform.scale(tex_sprite, (tamanho, tamanho))
            
            # Posição de desenho
            draw_x = tela_x - tamanho // 2
            draw_y = (self.altura - tamanho) // 2
            
            # Verificar z-buffer (não desenhar se atrás de parede)
            visivel = True
            if 0 <= tela_x < len(z_buffer):
                if z_buffer[tela_x] > 0 and dist > z_buffer[tela_x]:
                    visivel = False
            
            # Desenhar
            if visivel:
                # Aplicar sombreamento
                fator_sombra = clamp(1.0 - (dist / DISTANCIA_MAXIMA), 0.2, 1.0)
                if fator_sombra < 0.99:
                    sprite_escalado = self._aplicar_sombra(sprite_escalado, fator_sombra)
                
                self.tela.blit(sprite_escalado, (draw_x, draw_y))
