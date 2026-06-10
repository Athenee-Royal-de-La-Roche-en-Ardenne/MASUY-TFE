import pygame
import pytmx
import pyscroll
from player import Player
from math import ceil
from consommables import Consommable
from mobs import Pixil
from mobs import Shooter
from projectile import Projectile


class Game:

    def __init__(self):
        self.screen = pygame.display.set_mode((1000, 700))
        pygame.display.set_caption("Boap-Boap!")
        # ajout des images pour le background du début et du bouton
        self.background = pygame.image.load("images/background.jpg")
        self.GO_background= pygame.image.load("images/GO-background.jpg")
        self.win_background = pygame.image.load("images/win_background.jpg")
        self.play_button = pygame.image.load("images/play-button.png")
        #chargement des images du background de départ
        self.game_over_button = pygame.image.load("images/GO.png")
        self.quit_button = pygame.image.load("images/quit.png")
        #image game over
        self.play_button_rect = self.play_button.get_rect()
        self.play_button_rect.x = ceil(self.screen.get_width() / 2 - self.play_button_rect.width / 2)
        self.play_button_rect.y = ceil(self.screen.get_height() / 2 - self.play_button_rect.height / 2) #initialisation du rectangle de clic du play

        self.game_over_button_rect = self.game_over_button.get_rect()
        self.game_over_button_rect.x = ceil(self.screen.get_width() / 2 - self.game_over_button_rect.width / 2 -200)
        self.game_over_button_rect.y = ceil(self.screen.get_height() / 2 - self.game_over_button_rect.height / 2 +100) #initialisation du rectangle de clic du game over

        self.quit_button_rect = self.quit_button.get_rect()
        self.quit_button_rect.x = ceil(self.screen.get_width() / 2 - self.quit_button_rect.width / 2 +200)
        self.quit_button_rect.y = ceil(self.screen.get_height() / 2 - self.quit_button_rect.height / 2 + 100)

        # utilisation de ceil pour arrondir au supérieur car valeur float

        self.font = pygame.font.SysFont("tahoma", 20) #appel de la police
        self.font_end = pygame.font.SysFont("Inconsolata", 40) #appel de la police

        self.playing = False #initialisation des valeurs (le jeu ne joue pas et n'est pas perdu)
        self.game_over = False #variable qui servira à afficher le game over
        self.win=False #variable qui servira à afficher l'écran de victoire
        self.score_final=0
        self.reset()

    def reset(self):
        # chargement des données de la carte
        tmx_data = pytmx.util_pygame.load_pygame('map.tmx')
        map_data = pyscroll.data.TiledMapData(tmx_data)
        map_layer = pyscroll.orthographic.BufferedRenderer(map_data, self.screen.get_size())
        map_layer.zoom = 2.2


        # ajout du joueur et définition de son positionnement sur la carte
        self.group = pyscroll.PyscrollGroup(map_layer=map_layer, default_layer=3)
        self.temps_restant = 250  # compte à rebour
        self.frame = 0  # pour apprait savoir conter le temps
        self.temps_text = self.font.render(f"Temps restant :  {self.temps_restant}", 1, (255, 255, 255))

        # positionnement du player en fonction des données de la carte
        player_position = tmx_data.get_object_by_name('player')
        self.player = Player(player_position.x, player_position.y)
        self.group.add(self.player)

        # création du groupe de consommables
        self.all_consommables = pygame.sprite.Group()
        #création du groupe comprenant tous les pixils
        self.all_pixils = pygame.sprite.Group()
        #création du groupe avec tous les shooters
        self.all_shooters = pygame.sprite.Group()
        #groupe des projectiles des shooters
        self.all_shoo_project = pygame.sprite.Group()

        # création d'une liste comprenant tous les objects du type collisions
        self.walls = []
        self.finnish = []
        for object in tmx_data.objects:
            if object.type == 'collisions':
                self.walls.append(pygame.Rect(object.x, object.y, object.width, object.height))
            elif object.type == 'consommables':
                new_coin = Consommable(object.x, object.y)
                self.all_consommables.add(new_coin)
                self.group.add(new_coin, layer=5)
            elif object.type == 'pixi':
                new_pixi = Pixil(object.x, object.y)
                self.all_pixils.add(new_pixi)
                self.group.add(new_pixi, layer=4)
            elif object.type =='shooter':
                new_shooter = Shooter(object.x, object.y)
                self.all_shooters.add(new_shooter)
                self.group.add(new_shooter, layer=4)
            elif object.type =='fin':
                self.finnish.append(pygame.Rect(object.x, object.y, object.width, object.height))

        # création des variables pour le grapin
        self.relacher = False

    # enregistrement des inputs et appel des fonctions correspondantes
    def input(self):
        pressed = pygame.key.get_pressed()

        # On définit par défaut que le joueur ne marche pas
        self.player.is_walking = False

        if pressed[pygame.K_LEFT] or pressed[pygame.K_q]:
            self.player.move_l()
            self.player.is_walking = True

        if pressed[pygame.K_RIGHT] or pressed[pygame.K_d]:
            self.player.move_r()
            self.player.is_walking = True

        if pressed[pygame.K_SPACE] or pressed[pygame.K_UP]:
            self.player.jump()




    def update(self):
        projectile = self.player.projectile
        self.all_pixils.update()
        self.all_shooters.update()
        self.all_shoo_project.update()
        for mobs in self.all_pixils: #détection des collisions pour les pixils, si oui changement de direction
            mobs.save_location()
            if mobs.rect.collidelist(self.walls) > -1:
                mobs.change_animation(mobs.direction)
                mobs.change_direction()
                mobs.move_back() #pour ne pas être bloqué dans un mur
            if self.player.hitbox.colliderect(mobs.rect):
                self.player.applied_damage(mobs.damage)
                self.player.immune = True
        for project in self.all_shoo_project:
            if project.rect.collidelist(self.walls) > -1:
                project.kill()
            if self.player.hitbox.colliderect(project.rect):
                self.player.applied_damage(project.damage)
                self.player.immune = True
                project.kill()




        # bloquage des déplacements si on est grappiné puis déplacement vers le grapin
        if self.player.hooked and self.player.hook_target is not None:
            self.player.save_location()
            self.player.move_towards_hook()
            self.player.update()

            # verification des collisions du joueur, si oui plus de grapin
            if self.player.hitbox.collidelist(self.walls) > -1:
                self.player.hooked = False
                projectile.kill()
                self.player.position = self.player.old_position.copy()
                self.player.update()

            # Relâcher avec E
            if pygame.key.get_pressed()[pygame.K_e]:
                projectile.kill()
                self.player.projectile = None
                self.player.hooked = False
                self.player.hook_target = None

            # Mettre à jour le projectile (pour le garder visible)

        else:
            # mouvement X
            self.player.save_location()
            self.input()
            self.player.update()

            if self.player.hitbox.collidelist(self.walls) > -1:
                self.player.move_back_x()
                self.player.hitbox.midbottom = self.player.rect.midbottom
            if self.player.hitbox.collidelist(self.finnish) >-1:
                self.playing= False
                self.win=True
                self.score_final = 250 - self.temps_restant
                self.reset()

            # mouvement Y
            self.player.save_location()
            self.player.apply_gravity()
            self.player.update()

            self.player.sol = False

            if self.player.hitbox.collidelist(self.walls) > -1:
                if self.player.vertical_velocity > 0:
                    self.player.sol = True
                self.player.move_back_y()
                self.player.vertical_velocity = 0
                self.player.hitbox.midbottom = self.player.rect.midbottom


            if projectile is not None:
                if not projectile.alive():
                    self.player.projectile = None
                else:
                    projectile.update()

                    # Le projectile touche un mur : déclencher l'attraction
                    if projectile.rect.collidelist(self.walls) > -1:
                        projectile.velo_project = 0

                        # Calculer la position cible selon la direction
                        if projectile.direction == 'right':
                            target_x = projectile.rect.left - 24
                        else:
                            target_x = projectile.rect.right - 6
                        target_y = projectile.rect.top - 10

                        self.player.hook_target = [target_x, target_y]
                        self.player.hooked = True
                        self.player.vertical_velocity = 0

        if self.relacher and self.player.projectile:
            self.player.projectile.kill()
            self.player.projectile = None
            self.player.hooked = False
            self.player.hook_target = None
            self.relacher = False

        # dokill est une variable qui décide si on supprime le sprite en cas de vrai
        coins_touched = pygame.sprite.spritecollide(self.player, self.all_consommables, True)
        if coins_touched:
            if not self.player.max_healt_cheker():
                for coin in coins_touched:
                    self.player.healt_player()
            else:
                pass

    def run(self):
        clock = pygame.time.Clock()
        running = True

        while running:
            # GESTION DES EVENEMENTS
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # activation de playing
                if not self.playing:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        # verification que le click est bien sur le rect du bouton
                        if self.game_over or self.win: #verification de si on est dans un cas de restart ou de mort
                            if self.game_over_button_rect.collidepoint(event.pos):
                                self.game_over = False
                                self.win = False
                                self.reset()
                                self.playing = True
                            elif self.quit_button_rect.collidepoint(event.pos):
                                running = False
                        else:
                            if self.play_button_rect.collidepoint(event.pos):
                                self.playing = True

                # jeu normal en playing
                else:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_a:
                            # lancement du projectile par l'appel des fonctions
                            projectile = self.player.lauch_projectile()
                            self.group.add(projectile)
                            self.player.hooked = False


            if self.playing:
                self.update()
                for shooter in self.all_shooters:


                    if shooter.frame<shooter.frame_timer: #timeur pour l'envoi des projectiles des mobs
                        shooter.frame += 1
                    else:
                        shooter.frame = 0
                        proj = shooter.lauch_projectile()  # On récupère le projectile
                        self.group.add(proj)
                        self.all_shoo_project.add(proj)
                    shooter.update()


                if self.player.immune:
                    self.player.immune_frames -=1
                    if self.player.immune_frames == 0:
                        self.player.immune = False
                else:
                    self.player.immune_frames = 60
                # Gestion du temps
                if self.temps_restant > 0:
                    if self.frame < 40:  # gestion du temps, 40FPS donc chaque 40 frames - 1 seconde
                        self.frame += 1
                    else:
                        self.frame = 0
                        self.temps_restant -= 1
                        self.temps_text = self.font.render(f"Temps restant :  {self.temps_restant}", 1, (255, 255, 255))
                else:  # Game over si temps écoulé
                    self.playing = False
                    self.game_over = True
                    self.reset()

                if self.player.healt <= 0:
                    self.playing = False
                    self.game_over = True
                    self.reset()


                # affichage en playing
                self.screen.fill((0, 0, 0))
                self.group.center(self.player.rect)
                self.group.draw(self.screen)


                self.player.update_health_bar(self.screen)
                self.screen.blit(self.temps_text, (40, 40))

            else:
                # Affichage du menu
                if self.game_over:
                    self.screen.blit(self.GO_background, (0, 0))
                    self.screen.blit(self.game_over_button, self.game_over_button_rect)
                    self.screen.blit(self.quit_button, self.quit_button_rect)
                elif self.win:
                    temps_utilise_text = self.font_end.render(f"Temps utilisé :  {self.score_final}", 1, (0, 0, 0))

                    self.screen.blit(self.win_background, (0, 0))

                    self.screen.blit(self.game_over_button, self.game_over_button_rect)
                    self.screen.blit(self.quit_button, self.quit_button_rect)
                    self.screen.blit(temps_utilise_text, (ceil(self.screen.get_width() / 2) -120, ceil(self.screen.get_height() / 2 -30)))

                else:
                    self.screen.blit(self.background, (0, 0))
                    self.screen.blit(self.play_button, self.play_button_rect)

            # rafraichissement
            pygame.display.flip()
            clock.tick(40)

        pygame.quit()