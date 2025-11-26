"""
DEMONIOS VS HUMANOS - HUD (Interface)
Autor: Luiz Tiago Wilcke

Heads-Up Display com vida, munição, minimapa, etc.
"""

import pygame
from utils import *

class HUD:
    """Interface do jogador (HUD)."""
    
    def __init__(self, tela):
        """
        Inicializa o HUD.
        
        Args:
            tela: Superfície pygame
        """
        self.tela = tela
        self.largura = tela.get_width()
        self.altura = tela.get_height()
        
        # Fontes
        self.fonte_grande = pygame.font.Font(None, 48)
        self.fonte_media = pygame.font.Font(None, 32)
        self.fonte_pequena = pygame.font.Font(None, 24)
    
    def renderizar(self, jogador, inimigos_mortos, total_inimigos, mapa=None):
        """
        Renderiza o HUD completo.
        
        Args:
            jogador: Objeto Jogador
            inimigos_mortos: Número de inimigos eliminados
            total_inimigos: Total de inimigos no mapa
            mapa: Objeto Mapa (opcional, para minimapa)
        """
        # Barra de vida
        self._desenhar_barra_vida(jogador.vida)
        
        # Contador de munição
        self._desenhar_municao(jogador.municao)
        
        # Contador de inimigos
        self._desenhar_contador_inimigos(inimigos_mortos, total_inimigos)
        
        # Arma atual
        if hasattr(jogador, 'arma_atual'):
            self._desenhar_arma_atual(jogador.arma_atual)
        
        # Minimapa (se tiver mapa)
        if mapa:
            self._desenhar_minimapa(mapa, jogador)
        
        # Mensagens de status
        if not jogador.vivo:
            self._desenhar_mensagem_morte()
        elif inimigos_mortos >= total_inimigos:
            self._desenhar_mensagem_vitoria()
    
    def _desenhar_barra_vida(self, vida):
        """Desenha barra de vida."""
        # Configurações
        largura_barra = 200
        altura_barra = 30
        margem = 20
        
        # Posição (canto inferior esquerdo)
        pos_x = margem
        pos_y = self.altura - altura_barra - margem
        
        # Fundo da barra
        pygame.draw.rect(self.tela, CORES['cinza_escuro'],
                        (pos_x, pos_y, largura_barra, altura_barra))
        
        # Barra de vida (proporcional)
        proporcao_vida = vida / VIDA_MAXIMA
        largura_vida = int(largura_barra * proporcao_vida)
        
        # Cor baseada na vida
        if proporcao_vida > 0.6:
            cor_vida = CORES['verde']
        elif proporcao_vida > 0.3:
            cor_vida = CORES['amarelo']
        else:
            cor_vida = CORES['vermelho']
        
        pygame.draw.rect(self.tela, cor_vida,
                        (pos_x, pos_y, largura_vida, altura_barra))
        
        # Borda
        pygame.draw.rect(self.tela, CORES['branco'],
                        (pos_x, pos_y, largura_barra, altura_barra), 3)
        
        # Texto
        texto = self.fonte_pequena.render(f"VIDA: {int(vida)}", True, CORES['branco'])
        texto_rect = texto.get_rect(center=(pos_x + largura_barra // 2, pos_y + altura_barra // 2))
        self.tela.blit(texto, texto_rect)
    
    def _desenhar_municao(self, municao):
        """Desenha contador de munição."""
        # Posição (canto inferior direito)
        margem = 20
        pos_y = self.altura - 50 - margem
        
        # Texto
        texto = self.fonte_media.render(f"MUNIÇÃO: {municao}", True, CORES['branco'])
        texto_rect = texto.get_rect()
        texto_rect.right = self.largura - margem
        texto_rect.top = pos_y
        
        # Sombra
        sombra = self.fonte_media.render(f"MUNIÇÃO: {municao}", True, CORES['preto'])
        sombra_rect = texto_rect.copy()
        sombra_rect.x += 2
        sombra_rect.y += 2
        
        self.tela.blit(sombra, sombra_rect)
        self.tela.blit(texto, texto_rect)
    
    def _desenhar_contador_inimigos(self, mortos, total):
        """Desenha contador de inimigos eliminados."""
        # Posição (canto superior direito)
        margem = 20
        
        texto = self.fonte_pequena.render(f"INIMIGOS: {mortos}/{total}", True, CORES['amarelo'])
        texto_rect = texto.get_rect()
        texto_rect.right = self.largura - margem
        texto_rect.top = margem
        
        self.tela.blit(texto, texto_rect)
        
    def _desenhar_arma_atual(self, arma):
        """Desenha nome da arma atual."""
        margem = 20
        pos_y = self.altura - 80 - margem
        
        texto = self.fonte_pequena.render(f"ARMA: {arma.nome.upper()}", True, CORES['azul'])
        texto_rect = texto.get_rect()
        texto_rect.right = self.largura - margem
        texto_rect.top = pos_y
        
        # Sombra
        sombra = self.fonte_pequena.render(f"ARMA: {arma.nome.upper()}", True, CORES['preto'])
        sombra_rect = texto_rect.copy()
        sombra_rect.x += 2
        sombra_rect.y += 2
        
        self.tela.blit(sombra, sombra_rect)
        self.tela.blit(texto, texto_rect)
    
    def _desenhar_minimapa(self, mapa, jogador):
        """Desenha minimapa no canto superior esquerdo."""
        escala = 8
        margem = 10
        
        # Criar superfície para minimapa
        minimap_largura = mapa.largura * escala
        minimap_altura = mapa.altura * escala
        minimap_surface = pygame.Surface((minimap_largura, minimap_altura))
        minimap_surface.set_alpha(180)  # Semi-transparente
        
        # Desenhar mapa
        mapa.desenhar_minimap(minimap_surface, escala=escala,
                             pos_jogador=jogador.obter_posicao())
        
        # Desenhar na tela
        self.tela.blit(minimap_surface, (margem, margem))
        
        # Borda
        pygame.draw.rect(self.tela, CORES['branco'],
                        (margem, margem, minimap_largura, minimap_altura), 2)
    
    def _desenhar_mensagem_morte(self):
        """Desenha mensagem de game over."""
        # Fundo escuro
        overlay = pygame.Surface((self.largura, self.altura))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        self.tela.blit(overlay, (0, 0))
        
        # Texto principal
        texto = self.fonte_grande.render("VOCÊ MORREU", True, CORES['vermelho'])
        texto_rect = texto.get_rect(center=(self.largura // 2, self.altura // 2 - 40))
        self.tela.blit(texto, texto_rect)
        
        # Texto secundário
        texto2 = self.fonte_media.render("Pressione ESC para sair ou R para reiniciar", True, CORES['branco'])
        texto2_rect = texto2.get_rect(center=(self.largura // 2, self.altura // 2 + 20))
        self.tela.blit(texto2, texto2_rect)
    
    def _desenhar_mensagem_vitoria(self):
        """Desenha mensagem de vitória."""
        # Fundo escuro
        overlay = pygame.Surface((self.largura, self.altura))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(150)
        self.tela.blit(overlay, (0, 0))
        
        # Texto principal
        texto = self.fonte_grande.render("VITÓRIA!", True, CORES['amarelo'])
        texto_rect = texto.get_rect(center=(self.largura // 2, self.altura // 2 - 40))
        self.tela.blit(texto, texto_rect)
        
        # Texto secundário
        texto2 = self.fonte_media.render("Todos os inimigos eliminados!", True, CORES['verde'])
        texto2_rect = texto2.get_rect(center=(self.largura // 2, self.altura // 2 + 20))
        self.tela.blit(texto2, texto2_rect)
        
        texto3 = self.fonte_pequena.render("Pressione ESC para sair", True, CORES['branco'])
        texto3_rect = texto3.get_rect(center=(self.largura // 2, self.altura // 2 + 60))
        self.tela.blit(texto3, texto3_rect)
