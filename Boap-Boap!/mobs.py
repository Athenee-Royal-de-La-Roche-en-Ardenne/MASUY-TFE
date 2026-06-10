import pygame
from mobs_projectile import Shooter_projectile

class Pixil(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.sprite_sheet = pygame.image.load('images/pixiline.png')

        self.image = self.get_image(0, 0)
        self.image.set_colorkey([0, 0, 0])
        self.rect = self.image.get_rect()

        self.position = [x, y]

        self.images = {
            1: self.get_image(0, 0),
            2: self.get_image(0, 32),
            3: self.get_image(0, 64),
            4: self.get_image(0, 96),
            5: self.get_image(0, 128),
            6: self.get_image(0, 160),

        }
        self.frame_count = 0
        self.animation_change_counter = 8
        self.frame = 1

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.damage = 100
        self.hitbox = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height)

        self.direction = 'down'
        self.sens='vertical'

        self.velocity = 3
        #définition des bornes de mouvement des pixils
        self.max_left_pos = self.position[0]-200
        self.max_right_pos = self.position[0]+200
        self.max_top_pos = self.position[1]-200
        self.max_bottom_pos = self.position[1]+200

        #enregistrement d'une ancienne position pour éviter un problème au démarrage
        self.old_position = [self.rect.x, self.rect.y]

    def get_image(self, x, y):
        image = pygame.Surface([32, 32])
        image.blit(self.sprite_sheet, (0, 0), (x, y, 32, 32))
        image.set_colorkey([0, 0, 0])
        return image

    def update(self):
        self.save_location() #enregistrement de l'endroit pour le potentiel move_back
        if self.frame_count < self.animation_change_counter:
            self.frame_count += 1
        else:
            self.frame_count = 0
            if self.frame==6:
                self.change_animation(self.frame)
                self.frame = 1
            else:
                self.change_animation(self.frame)
                self.frame += 1

        if self.direction =='down':
            if self.max_bottom_pos > self.rect.y:
                self.rect.y += self.velocity
            else:
                self.change_direction()
        elif self.direction =='up':
            if self.max_top_pos < self.rect.y:
                self.rect.y -= self.velocity
            else:
                self.change_direction()




    def change_animation(self, nb):
        if nb in self.images:
            self.image = self.images[nb]

    def change_direction(self):
        if self.direction == 'up':
            self.direction = 'down'
        else:
            self.direction = 'up'


    def save_location(self): #enregistrement de la position en faisant une copie du rect, utile pour le move back
        self.old_position = self.rect.copy()

    def move_back(self): #leger retour en arrière pour ne pas rester bloquer dans une collision
        self.position = self.old_position
        self.rect.x = self.old_position[0]

class Shooter(pygame.sprite.Sprite):
        def __init__(self, x, y):
            super().__init__()
            self.sprite_sheet = pygame.image.load('images/canon.png')
            self.image = self.get_image(358, 1)
            self.image.set_colorkey([255, 255, 255])
            self.images = {
                'left': self.get_image(0, 32),
                'right': self.get_image(0, 64)
            }
            self.rect = self.image.get_rect()
            self.position = [x, y]
            self.x=x
            self.y=y
            self.rect.topleft = self.position

            self.frame_timer=160
            self.frame = 0

            self.animation_frame=0
            self.delay_animation=7

        def lauch_projectile(self):
            new_projectile = Shooter_projectile(self.x-25, self.y+12)
            return new_projectile


        def get_image(self, x, y):
            image = pygame.Surface([32, 26])
            image.blit(self.sprite_sheet, (0, 0), (x, y, 32, 32) )
            return image



        def change_animation(self):
            #prise de la bonne image sur la sprite sheet avec les bonnes dimentions en fonction du moment de l'animation
            if self.animation_frame==0:

                image = pygame.Surface([32, 26])
                image.blit(self.sprite_sheet, (0, 0), (358, 1, 32, 26))

            elif self.animation_frame==1:
                image = pygame.Surface([32, 26])
                image.blit(self.sprite_sheet, (0, 0), (361, 33, 32, 26))

            elif self.animation_frame==2:
                image = pygame.Surface([32, 26])
                image.blit(self.sprite_sheet, (0, 0), (328, 33, 32, 26))

            image.set_colorkey([255, 255, 255])
            self.image = image


        def update(self):
            self.change_animation()
