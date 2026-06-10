import pygame

class Projectile(pygame.sprite.Sprite):
    def __init__(self, player, direction):
        super().__init__()
        self.player = player
        self.sprite_sheet = pygame.image.load('images/projectiles.png')
        self.images ={
            'left': self.get_image(0,6),
            'right': self.get_image(0,0)
        }
        self.image = self.images[direction]
        self.image.set_colorkey([0, 0, 0])
        self.rect = self.image.get_rect()
        self.collision_position = pygame.Rect(0, 0, self.rect.width * 0.5, 10)

        self.rect.x = player.rect.x + (15 if direction == 'right' else -10)
        self.rect.y = player.rect.y + 10

        self.velo_project = 9 if direction == 'right' else -9
        self.direction = direction


    def update (self):
        self.rect.x += self.velo_project
        if self.rect.x > self.player.rect.x + 180 or self.rect.x < self.player.rect.x - 180:
            self.kill()

    def change_animation(self, name):
        self.image = self.images[name]
        self.image.set_colorkey([0, 0, 0])


    def get_image(self, x, y):
        image = pygame.Surface([24, 6])
        image.blit(self.sprite_sheet, (0,0), (x, y, 24, 6))
        return image






