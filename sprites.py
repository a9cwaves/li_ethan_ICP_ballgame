import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *

from random import randint

from os import path

vec = pg.math.Vector2

'''
For most of the sprites, I had to use rectangles and SRCALPHA instead of the spritesheet because piskel on my computer was very glitchy 
and for some reason could not draw on it properly, so I used the SRCALPHA I learned from ChatGPT and pg.rect with border radius, 
which makes the corners of the rectangles rounded out to draw out the sprites, if I have time later on and want to fix it and make it better,
I can add the new sprites on to my spritesheet and update them

For the rectangles and images I draw for the sprite, it is in the forms of self.image, (RGB), (x,y,width,height) based on the screen position
It draws from top to bottom so I had to find a way to order them properly, used a little help from Google AI overview to help fix the images to fit
I put SRCALPHA for the sprites as well because it makes the background transparent and only shows the sprite, which I thought was an easier way 

'''

def collide_hit_rect(one,two):
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir):
    #check for x collision
    if dir == 'x':
        #checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #checks to see if we're to the left of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                #reposition the player (sprite) to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            #chekcs to see if we're to the right of the wall
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                #reposition the player to the right of the wall
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        #checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #checks to see if we're above the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                #reposition player to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            #checks to see if we're below the wall
            if hits[0].rect.centery < sprite.hit_rect.centery:
                #reposition player to the bottom of the wall
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y
        

class Player(Sprite):
    def __init__(self, game, x, y): #initializes only once
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.coins = 0
        self.dir = "none"
        self.jumping = False
        #animation stuff
        self.last_update = 0
        self.current_frame = 0

    def get_keys(self):
        self.vel = vec(0,0)
        keys = pg.key.get_pressed() #boolean value returned if keyboard pressed
        if keys[pg.K_LEFT] or keys[pg.K_a]: #if these keys are pressed
            # self.acc.x = -PLAYER_SPEED
            self.vel.x = -PLAYER_SPEED
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            # self.acc.x = PLAYER_SPEED
            self.vel.x = PLAYER_SPEED
        if keys[pg.K_UP] or keys[pg.K_w]:
            # self.acc.y = -PLAYER_SPEED
            self.vel.y = -PLAYER_SPEED
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            # self.acc.y = PLAYER_SPEED
            self.vel.y = PLAYER_SPEED
        #check to see if player is moving diagonal
        if self.vel.length_squared() > 0:
            self.vel = self.vel.normalize() * PLAYER_SPEED
        # if keys[pg.K_SPACE]:
        #     self.jump()

    def jump(self):
        self.rect.y += 2 #move down slightly to check for walls below
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False) #collision check
        self.rect.y -= 2 #go back to original positoin
        if hits and not self.jumping: #only if on wall and not jumping
            # self.game.jump_sound.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP
    def is_jumping(self):
        if self.vel.y > 0: #if falling
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False #allow the player to jump again

    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 500: #if the difference of the current frame and last frame > than 500 ms
            self.last_update = now #make the last frame the current frame
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) #updates to next frame
            bottom = self.rect.bottom 
            self.image = self.idle_frames[self.current_frame] #updates on to image
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
    def load_images(self):
        #coordinates for the spritesheet, 2 ide frames
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)]
        # self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
        #                     self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)]
        
    def update(self):
        # self.is_jumping()
        # self.acc = vec(0,0) #gravity
        self.get_keys() #senses when keys are pressed
        keys = pg.key.get_pressed()

        # self.acc.x += self.vel.x * PLAYER_FRIC
        # self.acc.y += self.vel.y * PLAYER_FRIC
        # self.vel += self.acc

        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x

        if abs(self.vel.x) <0.1:
            self.vel.x=0
        if abs(self.vel.y) <0.1:
            self.vel.y=0

        # self.rect.center = self.pos
        # self.pos += self.vel + 0.5*self.acc #short kinematics equation in physics

        hits = pg.sprite.spritecollide(self,self.game.all_coins, True)
        if hits:
            for i in range(20): # number of particles that are created
                Particle(self.game, hits[0].pos.x, hits[0].pos.y) #generates particles once coin is hit
            self.coins  += 1
            self.game.pickup_snd.play() #plays sound
            self.game.score += 1
        stair = pg.sprite.spritecollideany(self, self.game.all_stairs)
        if stair and not self.game.transitioning: #only start transition once per stair contact
            if stair.target_level == 2: #check whether it goes down to lvl2
                if not self.game.board_on:
                    self.game.stair_message = "Activate the departure board first"
                elif stair.entrance_number != 2: #only entrance 2 will lead to the train platform
                    self.game.stair_message = "Use entrance 2"
                else: 
                    self.game.transitioning = True 
                    self.game.change_level(stair.target_level, stair) #load level2
            else:
                #let the player return from level 2 to level 1
                self.game.transitioning = True
                self.game.change_level(stair.target_level, stair)
        elif not stair:
            self.game.transitioning = False #allow another transition next time
            self.game.stair_message = "" #clear any stair message

        key_hits = pg.sprite.spritecollide(self, self.game.all_keys, True)
        if key_hits:
            for i in range(20): # number of particles that are created
                Particle(self.game,key_hits[0].rect.centerx,key_hits[0].rect.centery)            
            self.game.key_count += len(key_hits)
            self.game.pickup_snd.play()
        if keys[pg.K_e] and self.game.key_count > 0:
            nearby_area = self.rect.inflate(24, 24) #the area where the key can be used
            for door in self.game.all_doors:
                if nearby_area.colliderect(door.rect): #in the area
                    door.open_door() #kill
                    self.game.key_count -= 1
                    self.game.dooropen_snd.play()
                    break
        package_hits = pg.sprite.spritecollide(self, self.game.all_packages, True)
        if package_hits:
            self.game.has_package = True
            self.game.mc_snd.play()
        if not self.game.phone_collected:
                    phone_hits = pg.sprite.spritecollide(self, self.game.all_lost_phones, True)
                    if phone_hits:
                        self.game.phone_collected = True
                        self.game.mc_snd.play()
                        keys = pg.key.get_pressed()
        self.animate() #calls the function
        # self.pos += self.vel * self.game.dt # d = v * t
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x') # x axis collision test
        self.hit_rect.centery = self.pos.y 
        if collide_with_walls(self, self.game.all_walls, 'y'): # y axis collision test
            self.jumping = False #reset jumping status after landing
        self.rect.center = self.hit_rect.center
        
class ElectricPanel(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_panels
        Sprite.__init__(self, self.groups)
        self.game = game
        self.power_id = (game.level, x, y)
        #if player returns to level keep the status the same
        self.powered = self.power_id in game.powered_panels
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        self.draw_panel()
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * TILESIZE, y * TILESIZE)
    def draw_panel(self):
        # Clear the old image before drawing the panel again.
        self.image.fill((0, 0, 0, 0))
        pg.draw.rect(self.image, (55, 60, 68), (5, 4, 22, 24))
        pg.draw.rect(self.image, (160, 170, 180), (5, 4, 22, 24), 2)
        #red - off, green - on
        if self.powered:
            light_color = (40, 220, 90)
        else:
            light_color = (230, 60, 45)
        pg.draw.circle(self.image, light_color, (16, 10), 3)
    def turn_on(self):
        self.powered = True
        self.draw_panel() #as green light

class FareGate(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls, game.all_fare_gates #also acts as a wall
        Sprite.__init__(self, self.groups)
        self.game = game
        self.opened = False
        self.open_time = 0
        self.swipe_time = 0
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        self.draw_gate()
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * TILESIZE, y * TILESIZE)
    def draw_gate(self):
        self.image.fill((0, 0, 0, 0))
        pg.draw.rect(self.image, (65, 70, 78), (2, 3, 8, 26))
        pg.draw.rect(self.image, (175, 180, 185), (3, 4, 6, 24), 1)
        pg.draw.rect(self.image, (50, 55, 62), (22, 8, 8, 16))
        pg.draw.circle(self.image, (70, 230, 100) if self.opened else (240, 55, 45), (6, 8), 2)
        if self.opened: #different frames when status is different
            pg.draw.line(self.image, (70, 230, 100), (10, 16), (23, 8), 4)
        else:
            pg.draw.line(self.image, (220, 220, 210), (10, 16), (23, 16), 4)
    def open_gate(self):
        self.opened = True
        self.open_time = 0
        self.game.all_walls.remove(self)
        self.draw_gate()
    def close_gate(self):
        self.opened = False
        self.game.all_walls.add(self)
        self.draw_gate()
        
class TicketMachine(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_ticket_machines
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.rect(self.image, (55, 65, 75), (5, 2, 22, 29))
        pg.draw.rect(self.image, (180, 210, 220), (8, 5, 16, 9))
        pg.draw.rect(self.image, (25, 35, 40), (8, 17, 16, 3))
        pg.draw.rect(self.image, (230, 190, 70), (12, 23, 8, 5))
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * TILESIZE, y * TILESIZE)
class VendingMachine(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_vending_machines
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.rect(self.image, (45, 55, 70), (4, 2, 24, 29))
        pg.draw.rect(self.image, (100, 190, 220), (7, 5, 18, 12))
        pg.draw.rect(self.image, (25, 30, 40), (7, 19, 18, 8))
        pg.draw.rect(self.image, (220, 40, 40), (12, 22, 8, 4))
        font = pg.font.Font(None, 18)
        letter = font.render("V", True, WHITE)
        self.image.blit(letter, letter.get_rect(center=(16, 11)))
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class LostPhone(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_lost_phones
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)

        pg.draw.rect(self.image, (35, 45, 65), (10, 4, 12, 24), border_radius=3)
        pg.draw.rect(self.image, (100, 200, 230), (12, 7, 8, 15))
        pg.draw.circle(self.image, WHITE, (16, 25), 1)
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class LostAndFound(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_lost_found
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.rect(self.image, (105, 65, 40), (2, 10, 28, 20))
        pg.draw.rect(self.image, (180, 135, 75), (2, 8, 28, 5))
        pg.draw.rect(self.image, WHITE, (8, 14, 16, 8))
        font = pg.font.Font(None, 12)
        label = font.render("LOST", True, (30, 30, 30))
        self.image.blit(label, label.get_rect(center=(16, 18)))
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class Train(Sprite): #I used ChatGPT to help design the trains
    def __init__(self, game):
        self.groups = game.all_sprites, game.all_trains
        Sprite.__init__(self, self.groups)
        self.game = game
        car_height = TILESIZE * 6
        car_count = 4
        train_height = car_height * car_count
        self.image = pg.Surface((TILESIZE * 4, train_height), pg.SRCALPHA)
        for car in range(car_count):
            car_y = car * car_height
            #rounded body of this cart, which is what border_radius does
            pg.draw.rect(self.image, (55, 125, 175), (4, car_y + 4, TILESIZE * 4 - 8, car_height - 8), border_radius=12)
            #thin yellow stripe along both sides
            pg.draw.rect(self.image, (235, 190, 55), (7, car_y + 12, 4, car_height - 24))
            pg.draw.rect(self.image, (235, 190, 55), (TILESIZE * 4 - 11, car_y + 12, 4, car_height - 24))
            #narrow windows along the sides
            pg.draw.rect(self.image, (25, 45, 60), (15, car_y + 25, 12, car_height - 50), border_radius=5)
            pg.draw.rect(self.image, (25, 45, 60), (TILESIZE * 4 - 27, car_y + 25, 12, car_height - 50), border_radius=5)
            #doors
            pg.draw.rect(self.image, (175, 205, 215), (48, car_y + 65, 32, 55), border_radius=4)
            pg.draw.line(self.image, (45, 65, 75), (64, car_y + 65), (64, car_y + 120), 2)
            #connector between carts
            if car < car_count - 1:
                pg.draw.rect(self.image, (25, 30, 35), (8, car_y + car_height - 4, TILESIZE * 4 - 16, 8))
        #headlights on the front cart
        pg.draw.circle(self.image, (255, 240, 150), (35, train_height - 14), 5)
        pg.draw.circle(self.image, (255, 240, 150), (93, train_height - 14), 5)
        self.rect = self.image.get_rect()
        self.rect.centerx = 26 * TILESIZE
        self.rect.y = -self.rect.height
        self.target_y = self.game.map.height // 2 - self.rect.height // 2
        self.arrived = False
        self.sound_played = False

    def update(self):
        if not self.arrived: #move train until reaches platform
            if not self.sound_played:
                self.game.train_arrival_snd.play()
                self.sound_played = True
            self.rect.y += 100 * self.game.dt #move down 
            if self.rect.y >= self.target_y: #ending point
                self.rect.y = self.target_y #stop
                self.arrived = True #allow player to eneter
class Track(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill((45, 45, 50))
        pg.draw.line(self.image, (0, 0, 0), (8, 0), (8, TILESIZE), 3)
        pg.draw.line(self.image, (0, 0, 0), (24, 0), (24, TILESIZE), 3)
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class DepartureBoard(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_departure_boards
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE * 6, TILESIZE * 3), pg.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
        self.draw_board()
    def draw_board(self):
        self.image.fill((0, 0, 0, 0))
        #board frame and display
        pg.draw.rect(self.image, (45, 45, 50), (1, 2, TILESIZE * 6 - 2, TILESIZE * 3 - 4))
        pg.draw.rect(self.image, (15, 20, 25), (7, 8, TILESIZE * 6 - 14, TILESIZE * 3 - 16))
        font = pg.font.Font(None,30)
        if self.game.board_on:
            text = font.render("PLATFORM 2", True, (255, 220, 80))
        else:
            text = font.render("BOARD OFF", True, (180, 70, 60))
        self.image.blit(text, text.get_rect(center=self.image.get_rect().center))
    def turn_on(self):
        self.game.board_on = True
        self.draw_board()
class EntranceSign(Sprite):
    def __init__(self, game, x, y, number):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.rect(self.image, (35, 35, 40), (2, 2, 28, 28), border_radius=4)
        text = pg.font.Font(None, 28).render(str(number), True, WHITE)
        self.image.blit(text, text.get_rect(center=(16, 16)))
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class Package(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_packages
        Sprite.__init__(self, self.groups)
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.rect(self.image, (155, 95, 45), (4, 7, 24, 20), border_radius=3)
        pg.draw.rect(self.image, (230, 60, 55), (14, 7, 5, 20))
        pg.draw.rect(self.image, (230, 60, 55), (4, 15, 24, 4))
        pg.draw.rect(self.image, (240, 235, 210), (19, 9, 7, 6))
        pg.draw.line(self.image, (70, 45, 30), (6, 28), (26, 28), 2)
        self.rect = self.image.get_rect(topleft=(x * TILESIZE, y * TILESIZE))
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,TILESIZE*2,TILESIZE,TILESIZE)
        self.rect = self.image.get_rect()
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

class Stair1(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_stairs1
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(TILESIZE,TILESIZE*3,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
class Stair2(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_stairs2
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(0,TILESIZE*4,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
class GuideDot(Sprite):
    def __init__(self, game, col, row):
        self.groups = game.all_guide_dots
        Sprite.__init__(self, self.groups)
        #make a transparent image with a small green circle
        self.image = pg.Surface((16, 16), pg.SRCALPHA)
        pg.draw.circle(self.image, (60, 255, 100), (8, 8), 6)
        #center the dot in its 32-by-32 map tile
        self.rect = self.image.get_rect(center=(col * TILESIZE + TILESIZE // 2, row * TILESIZE + TILESIZE // 2))

class Stair0(Sprite): #the one on level 1 that goes to level 2
    def __init__(self, game, x, y, entrance_number):
            self.groups = game.all_sprites, game.all_stairs
            Sprite.__init__(self, self.groups)
            self.game = game
            self.entrance_number = entrance_number
            self.target_level = 2 #the level that once touched player will go to
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(0,TILESIZE*4,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
class Stair9(Sprite): #the one on level 2 that goes to level 1
    def __init__(self, game, x, y, entrance_number):
            self.groups = game.all_sprites, game.all_stairs
            Sprite.__init__(self, self.groups)
            self.game = game
            self.entrance_number = entrance_number
            self.target_level = 1
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(0,TILESIZE*4,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y

class LBench(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_walls
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(0,TILESIZE*5,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
class RBench(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_walls
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(TILESIZE,TILESIZE*4,TILESIZE,TILESIZE)
            self.rect = self.image.get_rect()
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
class Key(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_keys
        Sprite.__init__(self, self.groups)
        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        gold = (255, 215, 0)

        pg.draw.circle(self.image, gold, (10, 12), 6, 3)
        pg.draw.line(self.image, gold, (14, 16), (24, 26), 3)
        pg.draw.line(self.image, gold, (20, 22), (23, 19), 3)
        pg.draw.line(self.image, gold, (23, 25), (26, 22), 3)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x * TILESIZE, y * TILESIZE)

class Door(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls, game.all_doors
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, 10))
        self.image.fill((120, 70, 25))
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * TILESIZE,y * TILESIZE + (TILESIZE - 10) // 2)

    def open_door(self): #when it is opened, it will remove itself
        self.game.all_walls.remove(self)
        self.kill()
class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180),randint(-180,180)) #gives random velocity in x and y direction
        self.pos = vec(x,y) #starting position
        self.speed = randint(1,3) #random speed
        self.countdown = Timer() #creates the timer object so we can use it
        self.countdown.event_time = floor(pg.time.get_ticks()/1000) #countdown starts as soon as it is created
        # print(self.rect.x)
        # print(self.rect.y)
        # print(str(len(self.game.all_particles)))
        
    def update(self):
        # self.countdown.ticking() #once generated, starts ticking

        self.pos += self.vel * self.speed * self.game.dt #updates the position, mutiples to calculate the movement
        # countdowns for two seconds, then makes them disappears
        if self.countdown.get_delta() > 2: 
            self.kill()
        #updates particle position on screen
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y


class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png")) #connects the image to spritesheet
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.dir = "none"
        self.rect.x = self.x
        self.rect.y = self.y
        self.hit_rect = MOB_HIT_RECT
        #animation stuff
        self.last_update = 0
        self.current_frame = 0

    
    #copied animation from player
    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if now - self.last_update > 500: #if the difference of the current frame and last frame > than 500 ms
                self.last_update = now #make the last frame the current frame
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames) #updates to next frame
                bottom = self.rect.bottom 
                self.image = self.idle_frames[self.current_frame] #updates on to image
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
    def load_images(self):
        #2 ide frames for mob
        self.idle_frames = [self.spritesheet.get_image(0,TILESIZE,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,TILESIZE,TILESIZE, TILESIZE)]
        # self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
        #                     self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)]

    #uses autocomplete by creating a hcase method using pos vectors and obj as a parameter
    def chase(self, obj):
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0

    def update(self):
        self.animate()
        self.chase(self.game.player)
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt #updates position by mutiplying time and velocity
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x') # x axis collision test
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y') # y axis collision test
        self.rect.center = self.hit_rect.center

class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(TILESIZE,TILESIZE*2,TILESIZE,TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        # self.x = x*TILESIZE
        # self.y = y*TILESIZE
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
    def update(self):
        pass

class PowerUp(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_powerups
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.image_dir, "sprite_sheet.png"))
            self.image = pg.Surface((TILESIZE, TILESIZE))
            self.image = self.spritesheet.get_image(0,TILESIZE*3,TILESIZE,TILESIZE)
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            # self.x = x*TILESIZE
            # self.y = y*TILESIZE
            self.pos = vec(x*TILESIZE,y*TILESIZE)
            self.rect.x = self.pos.x
            self.rect.y = self.pos.y
    def update(self):
        pass