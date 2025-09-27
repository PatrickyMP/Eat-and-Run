import pygame
from Code.entity import Entity
from Code.const import LARGURA_TELA, ALTURA_TELA, TAMANHO_CELULA, VELOCIDADE_JOGADOR

class Player(Entity):
    def __init__(self, grid_x, grid_y):
        caminho_imagem_player = 'asset/PacMan.png'
        pixel_x_centro = (grid_x * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)
        pixel_y_centro = (grid_y * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)
        
        super().__init__(0, 0, caminho_imagem_player)
        
        novo_tamanho = (30, 30)
        self.surf = pygame.transform.scale(self.surf, novo_tamanho)
        
        self.imagem_original = self.surf.copy() 
        self.rect = self.surf.get_rect(center=(pixel_x_centro, pixel_y_centro))

        self.direcao_x = 0
        self.direcao_y = 0
        self.proxima_direcao_x = 0
        self.proxima_direcao_y = 0

    def definir_proxima_direcao(self, dx, dy):
        self.proxima_direcao_x = dx
        self.proxima_direcao_y = dy

    def update(self, mapa, lista_bolinhas):
        centro_antigo = self.rect.center
        if self.direcao_x == 1:
            self.surf = self.imagem_original
        elif self.direcao_x == -1:
            self.surf = pygame.transform.flip(self.imagem_original, True, False)
        elif self.direcao_y == -1:
            self.surf = pygame.transform.rotate(self.imagem_original, 90)
        elif self.direcao_y == 1:
            self.surf = pygame.transform.rotate(self.imagem_original, -90)
        self.rect = self.surf.get_rect(center=centro_antigo)
        
        self.rect.x += self.direcao_x * VELOCIDADE_JOGADOR
        self.rect.y += self.direcao_y * VELOCIDADE_JOGADOR

        if self.rect.right < 0:
            self.rect.left = LARGURA_TELA
        elif self.rect.left > LARGURA_TELA:
            self.rect.right = 0

        tolerancia = VELOCIDADE_JOGADOR
        grid_x_atual = int(self.rect.centerx / TAMANHO_CELULA)
        grid_y_atual = int(self.rect.centery / TAMANHO_CELULA)
        pixel_x_centro_celula = (grid_x_atual * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)
        pixel_y_centro_celula = (grid_y_atual * TAMANHO_CELULA) + (TAMANHO_CELULA // 2)

        if abs(self.rect.centerx - pixel_x_centro_celula) < tolerancia and \
           abs(self.rect.centery - pixel_y_centro_celula) < tolerancia:

            proxima_grid_x_desejada = grid_x_atual + self.proxima_direcao_x
            proxima_grid_y_desejada = grid_y_atual + self.proxima_direcao_y
            
            if 0 <= proxima_grid_y_desejada < len(mapa) and 0 <= proxima_grid_x_desejada < len(mapa[0]):
                if mapa[proxima_grid_y_desejada][proxima_grid_x_desejada] != 1:
                    self.direcao_x = self.proxima_direcao_x
                    self.direcao_y = self.proxima_direcao_y
            
            proxima_grid_x_atual_movimento = grid_x_atual + self.direcao_x
            proxima_grid_y_atual_movimento = grid_y_atual + self.direcao_y

            if 0 <= proxima_grid_y_atual_movimento < len(mapa) and 0 <= proxima_grid_x_atual_movimento < len(mapa[0]):
                if mapa[proxima_grid_y_atual_movimento][proxima_grid_x_atual_movimento] == 1:
                    self.direcao_x = 0
                    self.direcao_y = 0

        indice_colisao = self.rect.collidelist(lista_bolinhas)
        if indice_colisao != -1:
            lista_bolinhas.pop(indice_colisao)
            return True
            
        return False