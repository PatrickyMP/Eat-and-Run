import pygame
import random
import math
from Code.const import LARGURA_TELA, TAMANHO_CELULA, VELOCIDADE_FANTASMA_NORMAL, VELOCIDADE_FANTASMA_FURIA, \
                       BRANCO, PRETO, COR_FANTASMA_FURIA

class Enemy:
    def __init__(self, grid_x, grid_y, cor_normal):
        self.rect = pygame.Rect(grid_x * TAMANHO_CELULA, grid_y * TAMANHO_CELULA, 
                                TAMANHO_CELULA, TAMANHO_CELULA)
        self.direcao_x = random.choice([-1, 1])
        self.direcao_y = 0
        self.velocidade = VELOCIDADE_FANTASMA_NORMAL

        self.cor_normal = cor_normal
        self.cor_furia = COR_FANTASMA_FURIA
        self.cor_atual = self.cor_normal
        self.ia = 'aleatorio'

    def ativar_furia(self):
        self.ia = 'perseguidor'
        self.velocidade = VELOCIDADE_FANTASMA_FURIA
        self.cor_atual = self.cor_furia
        
    def desativar_furia(self):
        self.ia = 'aleatorio'
        self.velocidade = VELOCIDADE_FANTASMA_NORMAL
        self.cor_atual = self.cor_normal

    def update(self, mapa, player_rect):
        for i in range(int(self.velocidade)):
            
            if self.rect.x % TAMANHO_CELULA == 0 and self.rect.y % TAMANHO_CELULA == 0:
                grid_x = self.rect.x // TAMANHO_CELULA
                grid_y = self.rect.y // TAMANHO_CELULA

                direcoes_possiveis = []
                if grid_x + 1 < len(mapa[0]) and mapa[grid_y][grid_x + 1] != 1: direcoes_possiveis.append((1, 0))
                if grid_x - 1 >= 0 and mapa[grid_y][grid_x - 1] != 1: direcoes_possiveis.append((-1, 0))
                if grid_y + 1 < len(mapa) and mapa[grid_y + 1][grid_x] != 1: direcoes_possiveis.append((0, 1))
                if grid_y - 1 >= 0 and mapa[grid_y - 1][grid_x] != 1: direcoes_possiveis.append((0, -1))
                
                if self.ia == 'aleatorio':
                    direcao_oposta = (self.direcao_x * -1, self.direcao_y * -1)
                    if len(direcoes_possiveis) > 1 and direcao_oposta in direcoes_possiveis:
                        direcoes_possiveis.remove(direcao_oposta)
                    if direcoes_possiveis:
                        self.direcao_x, self.direcao_y = random.choice(direcoes_possiveis)

                elif self.ia == 'perseguidor':
                    if random.randint(1, 10) > 8:
                        if direcoes_possiveis:
                            self.direcao_x, self.direcao_y = random.choice(direcoes_possiveis)
                    else:
                        melhor_dir, menor_dist = None, float('inf')
                        player_grid_x = player_rect.centerx / TAMANHO_CELULA
                        player_grid_y = player_rect.centery / TAMANHO_CELULA
                        for dx, dy in direcoes_possiveis:
                            dist = math.sqrt((grid_x + dx - player_grid_x)**2 + (grid_y + dy - player_grid_y)**2)
                            if dist < menor_dist:
                                menor_dist, melhor_dir = dist, (dx, dy)
                        if melhor_dir:
                            self.direcao_x, self.direcao_y = melhor_dir

            self.rect.x += self.direcao_x
            self.rect.y += self.direcao_y

            if self.rect.right < 0:
                self.rect.left = LARGURA_TELA
            elif self.rect.left > LARGURA_TELA:
                self.rect.right = 0

    def draw(self, tela):
        pos_central = self.rect.center
        raio = TAMANHO_CELULA // 2 - 2
        
        pygame.draw.circle(tela, self.cor_atual, pos_central, raio)
        corpo_rect = pygame.Rect(pos_central[0] - raio, pos_central[1], raio * 2, raio)
        pygame.draw.rect(tela, self.cor_atual, corpo_rect)

        olho_raio, pupila_raio, offset_olho_x = 4, 2, 6
        pygame.draw.circle(tela, BRANCO, (pos_central[0] - offset_olho_x, pos_central[1]), olho_raio)
        pygame.draw.circle(tela, PRETO, (pos_central[0] - offset_olho_x + self.direcao_x * 1, pos_central[1] + self.direcao_y * 1), pupila_raio)
        pygame.draw.circle(tela, BRANCO, (pos_central[0] + offset_olho_x, pos_central[1]), olho_raio)
        pygame.draw.circle(tela, PRETO, (pos_central[0] + offset_olho_x + self.direcao_x * 1, pos_central[1] + self.direcao_y * 1), pupila_raio)