import os
import sys
import pygame

def resource_path(relative_path):
    try:

        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

from Code.const import (LARGURA_TELA, ALTURA_TELA, FPS, MAPA, TAMANHO_CELULA, 
                        BRANCO, BRANCO_BOLINHA, PONTOS_POR_BOLINHA, AMARELO,
                        CORES_FANTASMAS, TEMPO_PARA_FURIA, DURACAO_MODO_FURIA)
from Code.player import Player 
from Code.enemy import Enemy

class Game:
    def __init__(self):
        pygame.mixer.init()
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption("Eat and Run")
        self.relogio = pygame.time.Clock()
        self.mapa = MAPA
        self.fonte = pygame.font.Font(None, 36)

        try:
            fundo_original = pygame.image.load(resource_path('asset/fundo.jpg')).convert()
            self.textura_fundo = pygame.transform.scale(fundo_original, (LARGURA_TELA, ALTURA_TELA))
            parede_original = pygame.image.load(resource_path('asset/parede.jpg')).convert()
            self.textura_parede = pygame.transform.scale(parede_original, (TAMANHO_CELULA, TAMANHO_CELULA))
        except pygame.error as e:
            print(f"Erro ao carregar texturas: {e}")
            sys.exit()

        self.som_comer = pygame.mixer.Sound(resource_path('asset/eat.mp3'))
        self.som_comer.set_volume(0.5)
        self.som_dano = pygame.mixer.Sound(resource_path('asset/Damage.mp3'))
        self.som_dano.set_volume(0.6)

        self.game_state = "MENU"
        
    def _iniciar_nova_partida(self):
        self.score = 0
        self.lista_bolinhas = []
        self._criar_bolinhas()
        self.player = Player(9, 16)
        
        self.lista_inimigos = []
        for i, cor in enumerate(CORES_FANTASMAS):
            novo_fantasma = Enemy(8 + i, 9, cor)
            self.lista_inimigos.append(novo_fantasma)

        self.tempo_inicio_jogo = pygame.time.get_ticks()
        self.tempo_inicio_furia = 0
        self.modo_furia_ativo = False
        
        pygame.mixer.music.load(resource_path('asset/musica_normal.mp3'))
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.4)
        
        self.game_state = "JOGANDO"

    def _criar_bolinhas(self):
        for num_linha, linha in enumerate(self.mapa):
            for num_coluna, celula in enumerate(linha):
                if celula == 2:
                    pos_x = (num_coluna * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)
                    pos_y = (num_linha * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)
                    bolinha_rect = pygame.Rect(pos_x - 4, pos_y - 4, 8, 8)
                    self.lista_bolinhas.append(bolinha_rect)

    def desenhar_elementos(self):
        for num_linha, linha in enumerate(self.mapa):
            for num_coluna, celula in enumerate(linha):
                if celula == 1:
                    pos_x = num_coluna * TAMANHO_CELULA
                    pos_y = num_linha * TAMANHO_CELULA
                    self.tela.blit(self.textura_parede, (pos_x, pos_y))
        
        for bolinha in self.lista_bolinhas:
            pygame.draw.circle(self.tela, BRANCO_BOLINHA, bolinha.center, 4)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.game_state in ["MENU", "GAME_OVER", "VITORIA"]:
                        if event.key == pygame.K_RETURN:
                            self._iniciar_nova_partida()

                    elif self.game_state == "JOGANDO":
                        if event.key == pygame.K_UP: self.player.definir_proxima_direcao(0, -1)
                        elif event.key == pygame.K_DOWN: self.player.definir_proxima_direcao(0, 1)
                        elif event.key == pygame.K_LEFT: self.player.definir_proxima_direcao(-1, 0)
                        elif event.key == pygame.K_RIGHT: self.player.definir_proxima_direcao(1, 0)

            self.tela.blit(self.textura_fundo, (0, 0))

            if self.game_state == "MENU":
                texto_titulo = self.fonte.render("Eat and Run", True, AMARELO)
                pos_titulo = texto_titulo.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 - 50))
                self.tela.blit(texto_titulo, pos_titulo)

                texto_instrucao = self.fonte.render("Pressione ENTER para começar", True, BRANCO)
                pos_instrucao = texto_instrucao.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 + 50))
                self.tela.blit(texto_instrucao, pos_instrucao)

            elif self.game_state == "JOGANDO":
                agora = pygame.time.get_ticks()
                if not self.modo_furia_ativo and agora - self.tempo_inicio_jogo > TEMPO_PARA_FURIA:
                    self.modo_furia_ativo = True
                    self.tempo_inicio_furia = agora
                    for inimigo in self.lista_inimigos: inimigo.ativar_furia()
                    pygame.mixer.music.load(resource_path('asset/musica_furia.mp3'))
                    pygame.mixer.music.play(-1)
                
                if self.modo_furia_ativo and agora - self.tempo_inicio_furia > DURACAO_MODO_FURIA:
                    self.modo_furia_ativo = False
                    self.tempo_inicio_jogo = agora
                    for inimigo in self.lista_inimigos: inimigo.desativar_furia()
                    pygame.mixer.music.load(resource_path('asset/musica_normal.mp3'))
                    pygame.mixer.music.play(-1)

                comeu_bolinha = self.player.update(self.mapa, self.lista_bolinhas)
                if comeu_bolinha:
                    self.score += PONTOS_POR_BOLINHA
                    self.som_comer.play()
                    if not self.lista_bolinhas:
                        self.game_state = "VITORIA"
                        pygame.mixer.music.stop()

                for inimigo in self.lista_inimigos:
                    inimigo.update(self.mapa, self.player.rect)
                    if self.player.rect.colliderect(inimigo.rect):
                        self.game_state = "GAME_OVER"
                        pygame.mixer.music.stop()
                        self.som_dano.play()
                        break

                self.desenhar_elementos()
                for inimigo in self.lista_inimigos: inimigo.draw(self.tela)
                self.tela.blit(self.player.surf, self.player.rect)
                texto_score = self.fonte.render(f"Score: {self.score}", True, BRANCO)
                self.tela.blit(texto_score, (10, 10))
            
            elif self.game_state == "GAME_OVER":
                texto_fim = self.fonte.render("GAME OVER", True, (255, 0, 0))
                pos_fim = texto_fim.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 - 50))
                self.tela.blit(texto_fim, pos_fim)
                texto_instrucao = self.fonte.render("Pressione ENTER para reiniciar", True, BRANCO)
                pos_instrucao = texto_instrucao.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 + 50))
                self.tela.blit(texto_instrucao, pos_instrucao)

            elif self.game_state == "VITORIA":
                texto_vitoria = self.fonte.render("VOCÊ VENCEU!", True, AMARELO)
                pos_vitoria = texto_vitoria.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 - 50))
                self.tela.blit(texto_vitoria, pos_vitoria)
                texto_instrucao = self.fonte.render("Pressione ENTER para jogar novamente", True, BRANCO)
                pos_instrucao = texto_instrucao.get_rect(center=(LARGURA_TELA / 2, ALTURA_TELA / 2 + 50))
                self.tela.blit(texto_instrucao, pos_instrucao)

            pygame.display.flip()
            self.relogio.tick(FPS)