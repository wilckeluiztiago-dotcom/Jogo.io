"""
DEMONIOS VS HUMANOS - Main Game Loop
Autor: Luiz Tiago Wilcke
Data: 2025-11-26

Jogo FPS 3D estilo Doom com raycasting
"""

import pygame
import sys
import time

from utils import *
from mapa_fase1 import Mapa
from jogador import Jogador
from motor_raycasting import MotorRaycasting
from inimigo import Inimigo
from arma import GerenciadorArmas
from hud import HUD
from particulas import SistemaParticulas
from texturas import gerar_sprite_item_vida, gerar_sprite_item_municao
from projetil import Projetil

class Item:
    """Classe simples para itens coletáveis."""
    def __init__(self, x, y, tipo):
        self.x = x
        self.y = y
        self.tipo = tipo  # 'vida' ou 'municao'
        self.coletado = False
        
        if tipo == 'vida':
            self.sprite = gerar_sprite_item_vida()
        else:
            self.sprite = gerar_sprite_item_municao()

class JogoDemoniosVsHumanos:
    """Classe principal do jogo."""
    
    def __init__(self):
        """Inicializa o jogo."""
        # Pygame
        pygame.init()
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        
        # Tela
        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption(TITULO_JOGO)
        
        #Clock
        self.clock = pygame.time.Clock()
        
        # Inicializar jogo
        self.inicializar_jogo()
    
    def inicializar_jogo(self):
        """Inicializa/reinicia o jogo."""
        # Mapa
        self.mapa = Mapa()
        
        # Jogador
        pos_inicial = self.mapa.obter_spawn_jogador()
        self.jogador = Jogador(pos_inicial[0], pos_inicial[1], pos_inicial[2], self.mapa)
        
        # Motor de renderização
        self.motor = MotorRaycasting(self.tela, self.mapa)
        
        # Inimigos
        self.inimigos = []
        for x, y, tipo in self.mapa.obter_spawns_inimigos():
            inimigo = Inimigo(x, y, tipo)
            self.inimigos.append(inimigo)
        
        self.total_inimigos = len(self.inimigos)
        
        # Itens
        self.itens = []
        for tipo, x, y in self.mapa.obter_posicoes_itens():
            item = Item(x, y, tipo)
            self.itens.append(item)
        
        # Armas
        self.gerenciador_armas = GerenciadorArmas()
        self.jogador.arma_atual = self.gerenciador_armas.obter_arma_atual()
        
        # Sistemas
        self.particulas = SistemaParticulas()
        self.projeteis = []
        self.hud = HUD(self.tela)
        
        # Estado
        self.rodando = True
        self.pausado = False
    
    def processar_eventos(self):
        """Processa eventos de entrada."""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.rodando = False
                elif evento.key == pygame.K_r:
                    # Reiniciar jogo (se morreu)
                    if not self.jogador.vivo:
                        self.inicializar_jogo()
                elif evento.key == pygame.K_SPACE:
                    # Atirar
                    self._atirar()
                elif evento.key == pygame.K_1:
                    self.gerenciador_armas.selecionar_arma(0)
                    self.jogador.arma_atual = self.gerenciador_armas.obter_arma_atual()
                elif evento.key == pygame.K_2:
                    self.gerenciador_armas.selecionar_arma(1)
                    self.jogador.arma_atual = self.gerenciador_armas.obter_arma_atual()
            
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:  # Botão esquerdo
                    self._atirar()
                elif evento.button == 3: # Botão direito (trocar arma)
                    self.gerenciador_armas.trocar_arma()
                    self.jogador.arma_atual = self.gerenciador_armas.obter_arma_atual()
    
    def _atirar(self):
        """Processa um tiro."""
        tempo_atual = time.time()
        arma = self.gerenciador_armas.obter_arma_atual()
        
        if arma.atirar(tempo_atual):
            # Lógica específica por tipo de arma
            if arma.nome == "Laser Plasma":
                # Criar projétil
                projetil = arma.criar_projetil(self.jogador)
                self.projeteis.append(projetil)
                # Efeito visual na arma
                self.particulas.adicionar_impacto_laser(self.jogador.x + math.cos(self.jogador.angulo)*0.5, 
                                                      self.jogador.y + math.sin(self.jogador.angulo)*0.5)
            else:
                # Hitscan (mordida)
                inimigo_atingido = arma.verificar_acerto(
                    self.jogador, self.inimigos, self.mapa
                )
                
                if inimigo_atingido:
                    inimigo_atingido.receber_dano(arma.dano)
                    self.particulas.adicionar_sangue(inimigo_atingido.x, inimigo_atingido.y)
    
    def atualizar(self, delta_time):
        """Atualiza lógica do jogo."""
        
        # Processar inputs de movimento e rotação
        teclas = pygame.key.get_pressed()
        
        # Rotação com setas (permitido morto)
        if teclas[pygame.K_LEFT]:
            self.jogador.rotacionar(-VELOCIDADE_ROTACAO)
        if teclas[pygame.K_RIGHT]:
            self.jogador.rotacionar(VELOCIDADE_ROTACAO)
        
        # Rotação com mouse (permitido morto)
        mouse_dx, _ = pygame.mouse.get_rel()
        if mouse_dx != 0:
            self.jogador.rotacionar(mouse_dx * 0.002)
            
        if not self.jogador.vivo:
            return  # Não atualizar movimento/tiro se morreu
        
        if teclas[pygame.K_w]:
            self.jogador.mover('frente', delta_time)
        if teclas[pygame.K_s]:
            self.jogador.mover('tras', delta_time)
        if teclas[pygame.K_a]:
            self.jogador.mover('esquerda', delta_time)
        if teclas[pygame.K_d]:
            self.jogador.mover('direita', delta_time)
        
        # Atualizar inimigos
        tempo_atual = time.time()
        for inimigo in self.inimigos:
            if inimigo.vivo:
                acao = inimigo.atualizar(self.jogador, tempo_atual, delta_time, self.mapa)
                if acao == "atacar":
                    # Inimigo atacou!
                    if inimigo.tipo == "imp" or inimigo.tipo == "cacodemon":
                        # Criar projétil inimigo (bola de fogo)
                        # Por simplicidade, usando mesmo sistema de projétil mas mirando no jogador
                        dx = self.jogador.x - inimigo.x
                        dy = self.jogador.y - inimigo.y
                        ang = math.atan2(dy, dx)
                        proj = Projetil(inimigo.x, inimigo.y, ang, 8.0, inimigo.dano, "fogo")
                        # Hack: projétil inimigo precisa de lógica para acertar jogador
                        # Por enquanto, projéteis só acertam inimigos/paredes na classe base
                        # Futuro: expandir classe Projetil para ter 'origem' ou 'alvo'
                        pass
                    else:
                        # Dano direto se perto
                        dist = distancia(inimigo.x, inimigo.y, self.jogador.x, self.jogador.y)
                        if dist < 2.0:
                            self.jogador.receber_dano(inimigo.dano)
                            self.particulas.adicionar_sangue(self.jogador.x, self.jogador.y)
        
        # Atualizar arma
        self.gerenciador_armas.obter_arma_atual().atualizar(delta_time)
        
        # Atualizar projéteis
        for p in self.projeteis[:]:
            colisao = p.atualizar(delta_time, self.mapa, self.inimigos, self.jogador)
            if colisao:
                tipo, x, y = colisao
                if tipo == "parede":
                    self.particulas.adicionar_impacto_laser(x, y)
                elif tipo == "inimigo":
                    self.particulas.adicionar_sangue(x, y)
                self.projeteis.remove(p)
            elif not p.ativo:
                self.projeteis.remove(p)
        
        # Atualizar partículas
        self.particulas.atualizar(delta_time)
        
        # Verificar coleta de itens
        for item in self.itens:
            if not item.coletado:
                dist = distancia(self.jogador.x, self.jogador.y, item.x, item.y)
                if dist < 0.5:  # Raio de coleta
                    item.coletado = True
                    
                    if item.tipo == 'vida':
                        self.jogador.curar(50)
                    elif item.tipo == 'municao':
                        self.jogador.adicionar_municao(50)
    
    def renderizar(self):
        """Renderiza o jogo."""
        # Renderizar mundo 3D
        sprites_visiveis = []
        
        # Adicionar inimigos vivos
        for inimigo in self.inimigos:
            if inimigo.vivo:
                sprites_visiveis.append(inimigo)
        
        # Adicionar itens
        for item in self.itens:
            if not item.coletado:
                sprites_visiveis.append(item)
                
        # Adicionar projéteis
        for p in self.projeteis:
            sprites_visiveis.append(p)
        
        # Renderizar mundo (paredes + sprites)
        self.motor.renderizar(self.jogador, sprites_visiveis)
        
        # Renderizar partículas (pós-processamento 3D)
        self.particulas.renderizar(self.tela, self.motor, self.jogador)
        
        # Renderizar arma
        self.gerenciador_armas.obter_arma_atual().renderizar(self.tela)
        
        # Renderizar HUD
        inimigos_mortos = sum(1 for i in self.inimigos if not i.vivo)
        self.hud.renderizar(self.jogador, inimigos_mortos, self.total_inimigos, self.mapa)
        
        # Atualizar tela
        pygame.display.flip()
    
    def rodar(self):
        """Loop principal do jogo."""
        ultimo_tempo = time.time()
        
        print("=" * 70)
        print(f"{TITULO_JOGO} - Iniciando...")
        print("=" * 70)
        print("\nCONTROLES:")
        print("  WASD - Movimento")
        print("  Setas ou Mouse - Olhar")
        print("  Espaço ou Clique - Atirar")
        print("  1, 2 ou Clique Direito - Trocar Arma")
        print("  ESC - Sair")
        print("  R - Reiniciar (se morreu)")
        print("\nOBJETIVO: Elimine todos os demônios!")
        print("=" * 70)
        
        while self.rodando:
            # Calcular delta time
            tempo_atual = time.time()
            delta_time = tempo_atual - ultimo_tempo
            ultimo_tempo = tempo_atual
            
            # Processar eventos
            self.processar_eventos()
            
            # Atualizar
            self.atualizar(delta_time)
            
            # Renderizar
            self.renderizar()
            
            # Limitar FPS
            self.clock.tick(FPS)
            
            # Mostrar FPS no título
            fps_atual = int(self.clock.get_fps())
            pygame.display.set_caption(f"{TITULO_JOGO} - FPS: {fps_atual}")
        
        # Encerrar
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        pygame.quit()
        
        print("\nObrigado por jogar!")


if __name__ == "__main__":
    try:
        jogo = JogoDemoniosVsHumanos()
        jogo.rodar()
    except KeyboardInterrupt:
        print("\n\nJogo interrompido pelo usuário.")
        pygame.quit()
        sys.exit(0)
    except Exception as e:
        print(f"\nERRO: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)
