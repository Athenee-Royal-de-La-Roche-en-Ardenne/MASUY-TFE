import pygame

class Consommable(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load('images/coins.png')
        self.position = [x, y]
        self.image.set_colorkey([255, 255, 255])
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.active =True