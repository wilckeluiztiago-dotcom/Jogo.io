"""
DOOM BAR 3D - Mapa do Bar
Autor: Luiz Tiago Wilcke

Define o layout completo da fase do bar
"""

from utils import *

# Layout do bar (0 = vazio, 1-5 = diferentes tipos de paredes)
# E = posição de spawn de inimigo
# P = posição inicial do jogador

MAPA_BAR = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,2,2,2,2,2,2,2,2,2,2,2,2,0,0,0,0,1],  # Balcão do bar
    [1,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,2,2,2,2,2,2,2,2,2,2,2,2,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,3,0,0,0,3,0,0,0,3,0,0,0,0,0,1],  # Mesas
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,4,1,1,1,0,0,0,1,1,1,4,1,1,1,1,1],  # Parede com portas
    [1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1],  # Banheiros
    [1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

# Posições de spawn de inimigos (x, y)
SPAWNS_INIMIGOS = [
    (16, 3),   # Atrás do balcão
    (5, 8),    # Perto de uma mesa
    (14, 8),   # Outra mesa
    (3, 12),   # Banheiro esquerdo
    (16, 12),  # Banheiro direito
    (9, 9),    # Centro do salão
    (7, 5),    # Perto do balcão
    (12, 5),   # Outro lado do balcão
]

# Posição inicial do jogador (x, y, ângulo)
POSICAO_INICIAL_JOGADOR = (10, 13, math.pi / 2)  # Centro, perto da parede sul, olhando para cima

# Posições de itens (tipo, x, y)
POSICOES_ITENS = [
    ('vida', 17, 2),
    ('municao', 2, 2),
    ('vida', 9, 10),
    ('municao', 5, 13),
    ('municao', 14, 13),
]

class Mapa:
    """Gerencia o mapa do jogo."""
    
    def __init__(self, dados_mapa=None):
        """Inicializa o mapa."""
        if dados_mapa is None:
            dados_mapa = MAPA_BAR
        
        self.dados = dados_mapa
        self.largura = len(dados_mapa[0])
        self.altura = len(dados_mapa)
        
        # Mapear tipos de tile para texturas
        self.mapa_texturas = {
            TILE_VAZIO: None,
            TILE_PAREDE_TIJOLO: "tijolo",
            TILE_PAREDE_MADEIRA: "madeira",
            TILE_PAREDE_METAL: "metal",
            TILE_PORTA: "porta",
            TILE_JANELA: "metal",  # Usar metal para janelas por enquanto
        }
    
    def obter_tile(self, x, y):
        """Retorna o tipo de tile na posição (x, y)."""
        # Verificar limites
        if x < 0 or y < 0 or y >= self.altura or x >= self.largura:
            return TILE_PAREDE_TIJOLO  # Parede fora dos limites
        
        return self.dados[int(y)][int(x)]
    
    def e_parede(self, x, y):
        """Verifica se a posição contém uma parede."""
        tile = self.obter_tile(x, y)
        return tile != TILE_VAZIO
    
    def obter_nome_textura(self, tipo_tile):
        """Retorna o nome da textura para um tipo de tile."""
        return self.mapa_texturas.get(tipo_tile, "tijolo")
    
    def e_valido(self, x, y):
        """Verifica se a posição está dentro dos limites do mapa."""
        return 0 <= x < self.largura and 0 <= y < self.altura
    
    def obter_spawn_jogador(self):
        """Retorna a posição e ângulo inicial do jogador."""
        return POSICAO_INICIAL_JOGADOR
    
    def obter_spawns_inimigos(self):
        """Retorna lista de posições de spawn de inimigos."""
        return SPAWNS_INIMIGOS.copy()
    
    def obter_posicoes_itens(self):
        """Retorna lista de posições de itens."""
        return POSICOES_ITENS.copy()
    
    def desenhar_minimap(self, surface, escala=10, pos_jogador=None):
        """
        Desenha um minimapa 2D do mapa.
        
        Args:
            surface: Superfície pygame para desenhar
            escala: Pixels por tile
            pos_jogador: Tupla (x, y, angulo) da posição do jogador
        """
        import pygame
        
        # Cores para diferentes tipos de tiles
        cores_tiles = {
            TILE_VAZIO: (50, 50, 50),
            TILE_PAREDE_TIJOLO: (139, 69, 19),
            TILE_PAREDE_MADEIRA: (139, 90, 43),
            TILE_PAREDE_METAL: (100, 100, 110),
            TILE_PORTA: (80, 50, 20),
        }

        
        # Desenhar tiles
        for y in range(self.altura):
            for x in range(self.largura):
                tile = self.obter_tile(x, y)
                cor = cores_tiles.get(tile, (255, 0, 255))  # Magenta para desconhecido
                
                pygame.draw.rect(surface, cor,
                               (x * escala, y * escala, escala, escala))
        
        # Desenhar grid
        for x in range(self.largura + 1):
            pygame.draw.line(surface, (100, 100, 100),
                           (x * escala, 0),
                           (x * escala, self.altura * escala))
        
        for y in range(self.altura + 1):
            pygame.draw.line(surface, (100, 100, 100),
                           (0, y * escala),
                           (self.largura * escala, y * escala))
        
        # Desenhar jogador
        if pos_jogador:
            jog_x, jog_y, jog_ang = pos_jogador
            
            # Posição em pixels
            px = jog_x * escala
            py = jog_y * escala
            
            # Desenhar círculo do jogador
            pygame.draw.circle(surface, (0, 255, 0), (int(px), int(py)), escala // 3)
            
            # Desenhar direção
            dir_x = px + math.cos(jog_ang) * escala
            dir_y = py + math.sin(jog_ang) * escala
            pygame.draw.line(surface, (255, 255, 0),
                           (px, py), (dir_x, dir_y), 2)


if __name__ == "__main__":
    # Teste do mapa
    import pygame
    
    pygame.init()
    tela = pygame.display.set_mode((400, 300))
    pygame.display.set_caption("Mapa do Bar")
    
    mapa = Mapa()
    pos_jogador = mapa.obter_spawn_jogador()
    
    rodando = True
    angulo = pos_jogador[2]
    
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT:
                    angulo -= 0.1
                elif evento.key == pygame.K_RIGHT:
                    angulo += 0.1
        
        tela.fill((0, 0, 0))
        
        # Criar superfície para minimapa
        minimap_surface = pygame.Surface((mapa.largura * 20, mapa.altura * 20))
        mapa.desenhar_minimap(minimap_surface, escala=20,
                             pos_jogador=(pos_jogador[0], pos_jogador[1], angulo))
        
        tela.blit(minimap_surface, (0, 0))
        
        pygame.display.flip()
    
    pygame.quit()
