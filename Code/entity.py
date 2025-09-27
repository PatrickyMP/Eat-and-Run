import os
import sys
import pygame


def resource_path(relative_path):

    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Entity:
    def __init__(self, x, y, imagem_path):
        self.surf = pygame.image.load(resource_path(imagem_path)).convert_alpha()
        self.rect = self.surf.get_rect(topleft =(x,y))