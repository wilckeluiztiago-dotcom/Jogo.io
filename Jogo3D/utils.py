"""
DOOM BAR 3D - Constantes e Utilitários
Autor: Luiz Tiago Wilcke
Data: 2025-11-25

Configurações e funções auxiliares do jogo
"""

import math
import numpy as np

# =============================================================================
# CONFIGURAÇÕES DA JANELA
# =============================================================================
LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60
TITULO_JOGO = "Demonios Vs Humanos - Luiz Tiago Wilcke"

# =============================================================================
# CONFIGURAÇÕES DO RAYCASTING
# =============================================================================
FOV = math.pi / 3  # 60 graus de campo de visão
METADE_FOV = FOV / 2
NUMERO_RAIOS = LARGURA_TELA  # Um raio por coluna de pixel
ANGULO_DELTA = FOV / NUMERO_RAIOS
DISTANCIA_MAXIMA = 20  # Distância máxima de renderização

# Altura da parede projetada
FATOR_ESCALA = LARGURA_TELA / math.tan(FOV / 2)

# =============================================================================
# CONFIGURAÇÕES DO MAPA
# =============================================================================
TAMANHO_TILE = 64  # Pixels por tile do mapa
LARGURA_MAPA = 20
ALTURA_MAPA = 15

# =============================================================================
# CONFIGURAÇÕES DO JOGADOR
# =============================================================================
VELOCIDADE_MOVIMENTO = 3.0
VELOCIDADE_ROTACAO = 0.05
RAIO_COLISAO = 0.3

# Vida e munição
VIDA_MAXIMA = 100
MUNICAO_MAXIMA = 200
MUNICAO_INICIAL = 100

# =============================================================================
# CONFIGURAÇÕES DOS INIMIGOS
# =============================================================================
VELOCIDADE_INIMIGO = 1.5
DISTANCIA_ATAQUE = 2.0
DANO_INIMIGO = 10
VIDA_INIMIGO = 50

# =============================================================================
# CONFIGURAÇÕES DA ARMA
# =============================================================================
DANO_ARMA = 25
CUSTO_TIRO = 1  # Munição por tiro
TAXA_DISPARO = 0.3  # Segundos entre disparos

# =============================================================================
# CORES
# =============================================================================
CORES = {
    'preto': (0, 0, 0),
    'branco': (255, 255, 255),
    'vermelho': (255, 0, 0),
    'verde': (0, 255, 0),
    'azul': (0, 0, 255),
    'amarelo': (255, 255, 0),
    'cinza': (128, 128, 128),
    'cinza_escuro': (64, 64, 64),
    'marrom': (139, 69, 19),
    'laranja': (255, 165, 0),
    'roxo': (128, 0, 128),
}

# =============================================================================
# TIPOS DE TILES DO MAPA
# =============================================================================
TILE_VAZIO = 0
TILE_PAREDE_TIJOLO = 1
TILE_PAREDE_MADEIRA = 2
TILE_PAREDE_METAL = 3
TILE_PORTA = 4
TILE_JANELA = 5

# =============================================================================
# FUNÇÕES UTILITÁRIAS
# =============================================================================

def normalizar_angulo(angulo):
    """Normaliza ângulo para ficar entre 0 e 2π."""
    return angulo % (2 * math.pi)

def distancia(x1, y1, x2, y2):
    """Calcula distância euclidiana entre dois pontos."""
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def distancia_pontos(p1, p2):
    """Calcula distância entre duas tuplas (x, y)."""
    return distancia(p1[0], p1[1], p2[0], p2[1])

def interpolar(valor_min, valor_max, t):
    """Interpolação linear."""
    return valor_min + (valor_max - valor_min) * t

def clamp(valor, minimo, maximo):
    """Limita valor entre mínimo e máximo."""
    return max(minimo, min(valor, maximo))

def graus_para_radianos(graus):
    """Converte graus em radianos."""
    return graus * math.pi / 180

def radianos_para_graus(radianos):
    """Converte radianos em graus."""
    return radianos * 180 / math.pi

def escurecer_cor(cor, fator):
    """
    Escurece uma cor RGB por um fator (0.0 a 1.0).
    0.0 = completamente escuro, 1.0 = cor original
    """
    return tuple(int(c * fator) for c in cor)

def linha_de_visao(x1, y1, x2, y2, mapa):
    """
    Verifica se há linha de visão entre dois pontos usando algoritmo de Bresenham.
    Retorna True se não há obstáculos.
    """
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    
    x = int(x1)
    y = int(y1)
    
    n = 1 + dx + dy
    x_inc = 1 if x2 > x1 else -1
    y_inc = 1 if y2 > y1 else -1
    erro = dx - dy
    dx *= 2
    dy *= 2
    
    for _ in range(int(n)):
        if x < 0 or y < 0 or y >= len(mapa) or x >= len(mapa[0]):
            return False
        
        if mapa[y][x] != TILE_VAZIO:
            return False
        
        if erro > 0:
            x += x_inc
            erro -= dy
        else:
            y += y_inc
            erro += dx
    
    return True

def rotacionar_ponto(x, y, angulo):
    """Rotaciona um ponto ao redor da origem."""
    cos_a = math.cos(angulo)
    sin_a = math.sin(angulo)
    
    novo_x = x * cos_a - y * sin_a
    novo_y = x * sin_a + y * cos_a
    
    return novo_x, novo_y

class Vetor2D:
    """Classe simples para vetores 2D."""
    
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
    
    def __add__(self, outro):
        return Vetor2D(self.x + outro.x, self.y + outro.y)
    
    def __sub__(self, outro):
        return Vetor2D(self.x - outro.x, self.y - outro.y)
    
    def __mul__(self, escalar):
        return Vetor2D(self.x * escalar, self.y * escalar)
    
    def magnitude(self):
        return math.sqrt(self.x**2 + self.y**2)
    
    def normalizar(self):
        mag = self.magnitude()
        if mag > 0:
            return Vetor2D(self.x / mag, self.y / mag)
        return Vetor2D(0, 0)
    
    def tupla(self):
        return (self.x, self.y)


if __name__ == "__main__":
    print("=== DOOM BAR 3D - Configurações ===")
    print(f"Resolução: {LARGURA_TELA}x{ALTURA_TELA}")
    print(f"FOV: {radianos_para_graus(FOV):.1f}°")
    print(f"Número de raios: {NUMERO_RAIOS}")
    print(f"Tamanho do mapa: {LARGURA_MAPA}x{ALTURA_MAPA}")
    print(f"FPS alvo: {FPS}")
