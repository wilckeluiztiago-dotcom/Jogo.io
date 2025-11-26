"""
DOOM BAR 3D - Gerador Procedural de Texturas
Autor: Luiz Tiago Wilcke

Gera texturas para paredes, sprites de inimigos, arma, etc.
"""

import pygame
import numpy as np
from PIL import Image, ImageDraw
import random

from utils import *

# Cache de texturas geradas
_cache_texturas = {}

def obter_textura(nome, tamanho=(64, 64)):
    """Retorna textura do cache ou gera se não existir."""
    chave = f"{nome}_{tamanho[0]}x{tamanho[1]}"
    
    if chave not in _cache_texturas:
        _cache_texturas[chave] = _gerar_textura(nome, tamanho)
    
    return _cache_texturas[chave]

def _gerar_textura(nome, tamanho):
    """Gera textura baseado no nome."""
    if nome == "tijolo":
        return gerar_textura_tijolo(tamanho)
    elif nome == "madeira":
        return gerar_textura_madeira(tamanho)
    elif nome == "metal":
        return gerar_textura_metal(tamanho)
    elif nome == "porta":
        return gerar_textura_porta(tamanho)
    elif nome == "piso_madeira":
        return gerar_textura_piso_madeira(tamanho)
    elif nome == "teto":
        return gerar_textura_teto(tamanho)
    else:
        return gerar_textura_placeholder(tamanho)

def gerar_textura_tijolo(tamanho=(64, 64)):
    """Gera textura de parede de tijolo."""
    img = Image.new('RGB', tamanho, color=(139, 69, 19))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    tijolo_altura = altura // 8
    tijolo_largura = largura // 4
    
    # Desenhar tijolos
    for linha in range(0, altura, tijolo_altura):
        offset = (tijolo_largura // 2) if (linha // tijolo_altura) % 2 == 1 else 0
        
        for col in range(-tijolo_largura, largura + tijolo_largura, tijolo_largura):
            x = col + offset
            
            # Variação de cor
            variacao = random.randint(-20, 20)
            cor_tijolo = tuple(clamp(c + variacao, 0, 255) for c in (160, 82, 45))
            
            # Desenhar tijolo
            draw.rectangle([x, linha, x + tijolo_largura - 2, linha + tijolo_altura - 2],
                          fill=cor_tijolo, outline=(100, 50, 25))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_madeira(tamanho=(64, 64)):
    """Gera textura de madeira."""
    img = Image.new('RGB', tamanho, color=(101, 67, 33))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    
    # Linhas verticais simulando tábuas
    for x in range(0, largura, largura // 5):
        variacao = random.randint(-15, 15)
        cor_prancha = tuple(clamp(c + variacao, 0, 255) for c in (139, 90, 43))
        
        draw.rectangle([x, 0, x + largura // 5 - 2, altura], fill=cor_prancha)
        
        # Nervuras da madeira
        for y in range(0, altura, 8):
            if random.random() > 0.7:
                cor_nervura = tuple(clamp(c - 30, 0, 255) for c in cor_prancha)
                draw.line([(x, y), (x + largura // 5 - 2, y)], fill=cor_nervura, width=1)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_metal(tamanho=(64, 64)):
    """Gera textura metálica."""
    img = Image.new('RGB', tamanho, color=(100, 100, 110))
    pixels = img.load()
    
    largura, altura = tamanho
    
    # Ruído para aparência metálica
    for y in range(altura):
        for x in range(largura):
            ruido = random.randint(-20, 20)
            valor = clamp(100 + ruido, 50, 150)
            pixels[x, y] = (valor, valor, valor + 10)
    
    draw = ImageDraw.Draw(img)
    
    # Rebites
    for i in range(8):
        x = random.randint(5, largura - 5)
        y = random.randint(5, altura - 5)
        draw.ellipse([x-2, y-2, x+2, y+2], fill=(80, 80, 80), outline=(60, 60, 60))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_porta(tamanho=(64, 64)):
    """Gera textura de porta de madeira."""
    img = Image.new('RGB', tamanho, color=(101, 67, 33))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    
    # Fundo de madeira escura
    draw.rectangle([0, 0, largura, altura], fill=(80, 50, 20))
    
    # Painéis da porta
    margem = largura // 8
    painel_largura = largura - 2 * margem
    painel_altura = altura // 3 - margem
    
    for i in range(2):
        y = margem + i * (altura // 2)
        draw.rectangle([margem, y, margem + painel_largura, y + painel_altura],
                      fill=(120, 80, 40), outline=(60, 40, 20), width=2)
    
    # Maçaneta
    centro_y = altura // 2
    draw.ellipse([largura - 15, centro_y - 3, largura - 8, centro_y + 3],
                fill=(200, 180, 50), outline=(150, 130, 30))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_piso_madeira(tamanho=(64, 64)):
    """Gera textura de piso de madeira."""
    img = Image.new('RGB', tamanho, color=(101, 67, 33))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    prancha_altura = altura // 8
    
    # Tábuas horizontais
    for y in range(0, altura, prancha_altura):
        variacao = random.randint(-10, 10)
        cor = tuple(clamp(c + variacao, 0, 255) for c in (120, 80, 40))
        
        draw.rectangle([0, y, largura, y + prancha_altura - 1], fill=cor, outline=(80, 50, 20))
        
        # Nervuras
        for i in range(3):
            y_nervura = y + random.randint(0, prancha_altura - 1)
            cor_nervura = tuple(clamp(c - 20, 0, 255) for c in cor)
            draw.line([(0, y_nervura), (largura, y_nervura)], fill=cor_nervura)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_teto(tamanho=(64, 64)):
    """Gera textura de teto."""
    img = Image.new('RGB', tamanho, color=(60, 60, 70))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    
    # Grid de placas de teto
    espacamento = largura // 4
    for x in range(0, largura, espacamento):
        draw.line([(x, 0), (x, altura)], fill=(40, 40, 50))
    
    for y in range(0, altura, espacamento):
        draw.line([(0, y), (largura, y)], fill=(40, 40, 50))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_placeholder(tamanho=(64, 64)):
    """Gera textura de placeholder (xadrez roxo/preto)."""
    img = Image.new('RGB', tamanho)
    pixels = img.load()
    
    largura, altura = tamanho
    tamanho_quadrado = 8
    
    for y in range(altura):
        for x in range(largura):
            if ((x // tamanho_quadrado) + (y // tamanho_quadrado)) % 2 == 0:
                pixels[x, y] = (255, 0, 255)  # Magenta
            else:
                pixels[x, y] = (0, 0, 0)  # Preto
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_inimigo(tamanho=(64, 64)):
    """Gera sprite pixelado de inimigo demoníaco."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    centro_x = largura // 2
    
    # Corpo (vermelho escuro)
    draw.ellipse([centro_x - 20, altura - 45, centro_x + 20, altura - 5],
                fill=(120, 20, 20), outline=(80, 10, 10))
    
    # Cabeça (vermelha)
    draw.ellipse([centro_x - 15, 5, centro_x + 15, 35],
                fill=(200, 30, 30), outline=(150, 20, 20))
    
    # Olhos (amarelos brilhantes)
    draw.ellipse([centro_x - 10, 15, centro_x - 5, 22], fill=(255, 255, 0))
    draw.ellipse([centro_x + 5, 15, centro_x + 10, 22], fill=(255, 255, 0))
    
    # Pupilas
    draw.ellipse([centro_x - 8, 17, centro_x - 6, 20], fill=(0, 0, 0))
    draw.ellipse([centro_x + 7, 17, centro_x + 9, 20], fill=(0, 0, 0))
    
    # Chifres
    pontos_chifre_esq = [(centro_x - 12, 8), (centro_x - 18, 2), (centro_x - 15, 10)]
    pontos_chifre_dir = [(centro_x + 12, 8), (centro_x + 18, 2), (centro_x + 15, 10)]
    draw.polygon(pontos_chifre_esq, fill=(100, 100, 100))
    draw.polygon(pontos_chifre_dir, fill=(100, 100, 100))
    
    # Boca (sorriso maligno)
    draw.arc([centro_x - 8, 25, centro_x + 8, 32], 0, 180, fill=(0, 0, 0), width=2)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_arma_demonio(tamanho=(256, 256)):
    """Gera sprite da arma (cabeça de demônio)."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    centro_x = largura // 2
    centro_y = altura // 2
    
    # Cabeça grande de demônio (vermelho escuro)
    draw.ellipse([centro_x - 80, centro_y - 60, centro_x + 80, centro_y + 80],
                fill=(150, 30, 30), outline=(100, 20, 20), width=4)
    
    # Olhos grandes e malignos (amarelo/laranja)
    draw.ellipse([centro_x - 50, centro_y - 20, centro_x - 20, centro_y + 10],
                fill=(255, 200, 0), outline=(200, 150, 0), width=2)
    draw.ellipse([centro_x + 20, centro_y - 20, centro_x + 50, centro_y + 10],
                fill=(255, 200, 0), outline=(200, 150, 0), width=2)
    
    # Pupilas vermelhas
    draw.ellipse([centro_x - 40, centro_y - 10, centro_x - 30, centro_y + 5],
                fill=(255, 0, 0))
    draw.ellipse([centro_x + 30, centro_y - 10, centro_x + 40, centro_y + 5],
                fill=(255, 0, 0))
    
    # Chifres grandes
    pontos_chifre_esq = [(centro_x - 70, centro_y - 50), (centro_x - 100, centro_y - 100),
                         (centro_x - 60, centro_y - 40)]
    pontos_chifre_dir = [(centro_x + 70, centro_y - 50), (centro_x + 100, centro_y - 100),
                         (centro_x + 60, centro_y - 40)]
    draw.polygon(pontos_chifre_esq, fill=(80, 80, 80), outline=(50, 50, 50), width=2)
    draw.polygon(pontos_chifre_dir, fill=(80, 80, 80), outline=(50, 50, 50), width=2)
    
    # Boca aberta com dentes
    draw.arc([centro_x - 40, centro_y + 15, centro_x + 40, centro_y + 60],
            0, 180, fill=(0, 0, 0), width=6)
    
    # Dentes
    for i in range(-3, 4):
        x = centro_x + i * 12
        pontos_dente = [(x, centro_y + 35), (x - 4, centro_y + 45), (x + 4, centro_y + 45)]
        draw.polygon(pontos_dente, fill=(255, 255, 255))
    
    # Narinas
    draw.ellipse([centro_x - 20, centro_y + 5, centro_x - 10, centro_y + 15], fill=(0, 0, 0))
    draw.ellipse([centro_x + 10, centro_y + 5, centro_x + 20, centro_y + 15], fill=(0, 0, 0))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_item_vida(tamanho=(32, 32)):
    """Gera sprite de item de vida (cruz vermelha)."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    centro_x = largura // 2
    centro_y = altura // 2
    espessura = 8
    
    # Cruz vermelha
    draw.rectangle([centro_x - espessura//2, 5, centro_x + espessura//2, altura - 5],
                  fill=(255, 0, 0), outline=(200, 0, 0), width=2)
    draw.rectangle([5, centro_y - espessura//2, largura - 5, centro_y + espessura//2],
                  fill=(255, 0, 0), outline=(200, 0, 0), width=2)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_item_municao(tamanho=(32, 32)):
    """Gera sprite de item de munição (caixa amarela)."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    
    # Caixa amarela/dourada
    draw.rectangle([5, 8, largura - 5, altura - 8],
                  fill=(255, 200, 0), outline=(200, 150, 0), width=2)
    
    # Detalhe (linhas pretas)
    draw.line([(10, altura // 2), (largura - 10, altura // 2)], fill=(0, 0, 0), width=2)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)


if __name__ == "__main__":
    # Testar geração de texturas
    pygame.init()
    tela = pygame.display.set_mode((400, 400))
    pygame.display.set_caption("Teste de Texturas")
    
    texturas = [
        obter_textura("tijolo"),
        obter_textura("madeira"),
        obter_textura("metal"),
        obter_textura("porta"),
    ]
    
    rodando = True
    idx = 0
    
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    idx = (idx + 1) % len(texturas)
        
        tela.fill((0, 0, 0))
        # Escalar textura para visualização
        tex_escalada = pygame.transform.scale(texturas[idx], (400, 400))
        tela.blit(tex_escalada, (0, 0))
        
        pygame.display.flip()
    
    pygame.quit()

def gerar_textura_pedra_uac(tamanho=(64, 64)):
    """Gera textura de parede cinza estilo UAC."""
    img = Image.new('RGB', tamanho, color=(100, 100, 100))
    draw = ImageDraw.Draw(img)
    largura, altura = tamanho
    
    # Placas de metal
    draw.rectangle([2, 2, largura-2, altura-2], outline=(150, 150, 150))
    draw.line([(largura/2, 2), (largura/2, altura-2)], fill=(80, 80, 80))
    
    # Detalhes tecnológicos
    draw.rectangle([10, 10, 20, 20], fill=(50, 50, 50))
    draw.rectangle([largura-20, 10, largura-10, 20], fill=(50, 50, 50))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_textura_metal_enferrujado(tamanho=(64, 64)):
    """Gera textura de metal velho."""
    img = Image.new('RGB', tamanho, color=(80, 70, 60))
    draw = ImageDraw.Draw(img)
    largura, altura = tamanho
    
    # Manchas de ferrugem
    for _ in range(20):
        x = random.randint(0, largura)
        y = random.randint(0, altura)
        r = random.randint(2, 8)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(100, 50, 30))
        
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_arma_laser(tamanho=(256, 256)):
    """Gera sprite da arma laser futurista."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    largura, altura = tamanho
    cx, cy = largura // 2, altura // 2
    
    # Corpo da arma (cinza/azul)
    draw.rectangle([cx-40, cy, cx+40, cy+100], fill=(50, 50, 70), outline=(100, 100, 120))
    
    # Cano (brilhante)
    draw.rectangle([cx-15, cy-40, cx+15, cy], fill=(80, 80, 100))
    
    # Núcleo de energia (azul neon)
    draw.ellipse([cx-10, cy+20, cx+10, cy+60], fill=(0, 255, 255))
    
    # Detalhes
    draw.line([(cx-40, cy+10), (cx+40, cy+10)], fill=(0, 0, 0), width=2)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_imp(tamanho=(64, 64)):
    """Gera sprite de Imp (marrom/espinhos)."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    largura, altura = tamanho
    cx = largura // 2
    
    # Corpo
    draw.ellipse([cx-20, 20, cx+20, altura-5], fill=(100, 70, 50))
    
    # Espinhos
    draw.polygon([(cx-25, 30), (cx-35, 20), (cx-20, 40)], fill=(200, 200, 200))
    draw.polygon([(cx+25, 30), (cx+35, 20), (cx+20, 40)], fill=(200, 200, 200))
    
    # Olhos vermelhos
    draw.ellipse([cx-10, 30, cx-5, 35], fill=(255, 0, 0))
    draw.ellipse([cx+5, 30, cx+10, 35], fill=(255, 0, 0))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_sprite_cacodemon(tamanho=(64, 64)):
    """Gera sprite de Cacodemon (bola vermelha flutuante)."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    largura, altura = tamanho
    cx = largura // 2
    
    # Corpo esférico
    draw.ellipse([cx-25, 10, cx+25, 60], fill=(200, 50, 50), outline=(100, 0, 0))
    
    # Olho único verde
    draw.ellipse([cx-10, 25, cx+10, 45], fill=(0, 255, 0), outline=(0, 100, 0))
    draw.ellipse([cx-3, 32, cx+3, 38], fill=(0, 0, 0))
    
    # Boca
    draw.arc([cx-20, 40, cx+20, 55], 0, 180, fill=(0, 0, 0), width=3)
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

def gerar_projetil_laser(tamanho=(16, 16)):
    """Gera sprite de projétil laser."""
    img = Image.new('RGBA', tamanho, color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Bola de plasma azul
    draw.ellipse([2, 2, 14, 14], fill=(0, 255, 255))
    draw.ellipse([5, 5, 11, 11], fill=(255, 255, 255))
    
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)
