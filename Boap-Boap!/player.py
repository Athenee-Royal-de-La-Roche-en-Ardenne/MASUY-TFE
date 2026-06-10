import pygame
from projectile import Projectile

class Player(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()
        self.sprite_sheet = pygame.image.load('images/player.png')
        self.image = self.get_image(0, 0)
        self.image.set_colorkey([0, 0, 0])
        self.rect = self.image.get_rect()
        self.position = [x, y]
        self.images = {
            'right': self.get_image(2, 28),
            'left': self.get_image(161, 108),
            'still': self.get_image(0, 0),
        }
        #gallerie d'animation pour la droite
        self.images_right ={
            1: self.get_image(2, 28),
            2: self.get_image(34, 28),
            3: self.get_image(66, 28),
            4: self.get_image(98, 28),
            5: self.get_image(130, 28),
            6: self.get_image(162, 28),
        }

        #gallerie d'animation pour la gauche
        self.images_left = {
            6: self.get_image(2, 108),
            5: self.get_image(34, 108),
            4: self.get_image(66, 108),
            3: self.get_image(98, 108),
            2: self.get_image(130, 108),
            1: self.get_image(162, 108),
        }


        self.is_walking = False
        self.animation_frame = 1 #animation en cas de marche
        self.animation_timer = 8 #nb de frames avant changement d'animation
        self.current_time = 1 #compte à rebourds

        self.old_position = self.position.copy()
        self.max_healt = 200
        self.healt=100#max_healt
        self.velocity = 3
        self.vertical_velocity = 0
        self.gravity = 0.65
        self.jump_force = -9 #détermination de la gravité, de la vitesse et du saut
        self.immune = False
        self.immune_frames = 60
        self.sol = False
        self.projectile = None
        self.direction = 'right'
        self.hooked = False
        self.hitbox = pygame.Rect(0, 0, 17, 25)

        # Vitesse vers point d'impact
        self.hook_speed = 12
        # Position cible du grapin (None si pas accroché)
        self.hook_target = None
        self.reset_healt()

    def apply_gravity(self):
        if not self.hooked:
            self.vertical_velocity += self.gravity
            self.position[1] += self.vertical_velocity


    def jump(self):
        if self.sol:
            self.vertical_velocity = self.jump_force
            self.sol = False

    def save_location(self):
        self.old_position = self.position.copy()

    def change_animation(self):
        # 1. Si le joueur ne marche pas (état inactif)
        if not self.is_walking or self.hooked:
            if self.direction == 'right':
                self.image = self.images['right']
            elif self.direction == 'left':
                self.image = self.images['left']

            # On réinitialise l'animation pour qu'elle reparte du début au prochain mouvement
            self.animation_frame = 1
            self.current_time = 0

        # 2. Si le joueur marche
        else:
            # On incrémente le compteur de temps
            self.current_time += 1

            # Si le timer dépasse la limite, on passe à l'image suivante
            if self.current_time >= self.animation_timer:
                self.current_time = 0
                self.animation_frame += 1

                # Si on dépasse la frame 6, on boucle et on revient à la 1
                if self.animation_frame > 6:
                    self.animation_frame = 1

            # On applique la bonne image selon la direction
            if self.direction == 'right':
                self.image = self.images_right[self.animation_frame]
            elif self.direction == 'left':
                self.image = self.images_left[self.animation_frame]

        # On applique la transparence sur la nouvelle image
        self.image.set_colorkey([0, 0, 0])

    def move_r(self):
        self.position[0] += self.velocity
        self.direction = 'right'

    def move_l(self):
        self.position[0] -= self.velocity
        self.direction = 'left'

    def move_towards_hook(self):
        #déplacement progressif vers l'impact du projectile
        if self.hook_target is None:
            return #verification qu'il y a une cible touché par le grapin
        target_x, target_y  = self.hook_target
        dx = target_x - self.position[0] #distance en x de la cible
        dy = target_y - self.position[1] #distance en y de la cible
        distance = (dx ** 2 + dy ** 2) ** 0.5
        #théorème de pythagore pour calculer l'hypothénus qui vaut la distance la plus courte entre le personnage et la cible
        if distance <= self.hook_speed: #vérification de l'arrivé à destination
            self.position[0] = target_x
            self.position[1] = target_y
        else:
            #déplacement vers la position
            self.position[0] += (dx / distance) * self.hook_speed
            #dx / distance donne une valeur entre 1 et -1 pour savoir à quelle point il faut allez vers le x
            self.position[1] += (dy / distance) * self.hook_speed
            #dy / distance donne une valeur entre 1 et -1 pour savoir à quelle point il faut allez vers le y



    def update(self):
        self.rect.topleft = self.position
        self.change_animation()
        self.rect.midbottom = self.rect.midbottom
        self.hitbox.midbottom = self.rect.midbottom
        if self.position[1]>1200: #mort si on tombe
            self.healt =0

    def move_back_y(self):
        self.position[1] = self.old_position[1]
        self.rect.y = self.old_position[1]

    def move_back_x(self):
        self.position[0] = self.old_position[0]
        self.rect.x = self.old_position[0]



    def get_image(self, x, y):
        image = pygame.Surface([18, 25])
        image.blit(self.sprite_sheet, (0, 0), (x, y, 18, 25))
        return image



    def lauch_projectile(self):
        if self.projectile is not None:
            self.projectile.kill()
        self.projectile = Projectile(self, self.direction)
        self.hooked = False
        self.hook_target = None
        return self.projectile


    def update_health_bar(self, surface):
        pygame.draw.rect(surface, (122, 12, 36), [40 , 15 , self.max_healt*1.5, 15])
        pygame.draw.rect(surface, (30, 247, 160), [ 40,  15, self.healt*1.5, 15])

    def healt_player(self):
        futur_healt= self.healt + 50
        if futur_healt > self.max_healt:
            self.healt = self.max_healt
        else:
            self.healt = futur_healt

    def max_healt_cheker(self):
        if self.healt == self.max_healt:
            return True
        else:
            return False

    def reset_healt(self):
        self.healt= self.max_healt

    def applied_damage(self, damage):
        if self.immune== False:
            self.healt -= damage
