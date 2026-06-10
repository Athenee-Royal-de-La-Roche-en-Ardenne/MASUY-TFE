import pygame

class Shooter_projectile(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load('images/ball.png').convert_alpha()  # ajout de la transparence
        self.rect = self.image.get_rect()
        self.image.set_colorkey((255, 255, 255))
        self.position = [x, y]
        self.x = x
        self.y = y
        self.rect.topleft = self.position
        self.old_position = self.position.copy()
        self.velocity = 4
        self.damage = 80


    def update(self):
        # On déplace l'abscisse
        self.x -= self.velocity
        # On met à jour le rectangle de collision/affichage
        self.rect.x = self.x

