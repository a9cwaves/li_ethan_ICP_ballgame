#This file was created by Ethan Li
#Code inspired by game dev Chris Brafield who was inspired by Notch

import pygame as pg #makes typing pygame shorter (pg)
from os import path
from settings import * #imports everything form settings.py
from sprites import * #imports everything from sprites.py
from utils import *
import time

'''
Input (events): keyboard, mouse, right click, voice, 
power button, eye tracking, camera, gyroscoping, electrostatic, location, volume,
microphone - zelda game where you blow out a candle with the mic

Process: cursor position, position of player, score, enemy position, velocity,
aim in fps

Output: graphics - things are drawn, sound: jump, power up, footsteps, haptics,

GOALS: 
turn on all the electrical panels of the station, buy the tickets, find food/snack, 
find the lost phone and return to lost and found, turn on departure board to see which platform train uses,
collect the package in order to even enter the train, find the right entrance,
go down to the train, enter train before time runs out

RULES: Player fails if they do not enter train before timer runs out, cannot go out of map, must complete all missions before entering

FEEDBACK: a simple inventory that tracks the item player collects, sound played when player interacts with items
train coming in has a sound, train ambience

'''

class Game: #initialize class Game
    def __init__(self):
        pg.init() #initializing pygame
        pg.mixer.init() #initialize pygame sound
        self.screen = pg.display.set_mode((WIDTH, HEIGHT)) #setting the screen size from settings.py
        print("game initialized...")
        self.load_data("level1.txt") #starting level
        self.total_panels = 0
        for filename in ["level1.txt", "level2.txt"]:
            with open(path.join(self.game_dir, filename), "r") as map_file:
                self.total_panels += sum(line.count("E") for line in map_file)
        pg.display.set_caption(TITLE) #title of window
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score = 0
        self.score = 0
        self.level = 1 #starting at level1
        self.transitioning = False #whether if player is switching floors or not
        self.time_left = 120 #countdown duration
        self.game_over = False
        self.key_count = 0
        #electrical panel
        #memory of which have been turned on, used ChatGPT for help with this
        self.powered_panels = set()
        self.e_needs_release = False #prevents holding E from activating panels multiple times
        self.tickets = 0
        self.money = 100
        self.food_inventory = []
        self.phone_collected = False
        self.phone_returned = False
        self.has_package = False
        self.won = False
        self.ending = False
        self.ending_timer = 0
        self.guiding_line = True
        self.board_on = False
        self.stair_message = ""
        self.restart_requested = False
        self.leave_sound_played = False

    def load_data(self,map):
        print("load_data ran", flush=True) #debug
        self.game_dir = path.dirname(path.abspath(__file__)) #adjusted using ChatGPT because I could not debug the issue with my images disappearing       
        self.image_dir = path.join(self.game_dir,'images')
        print(path.join(self.image_dir, "sprite_sheet.png")) #test
        print(path.exists(path.join(self.image_dir, "sprite_sheet.png"))) #debugging test
        self.game_Save_file = path.join(self.game_dir, "highscore.txt") 
        #sound handling
        self.snd_dir = path.join(self.game_dir,'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "pickup.mp3"))
        self.dooropen_snd = pg.mixer.Sound(path.join(self.snd_dir, "dooropen.mp3"))
        self.panelswitch_snd = pg.mixer.Sound(path.join(self.snd_dir, "panel_switch.mp3"))
        self.farebeep_snd = pg.mixer.Sound(path.join(self.snd_dir, "farebeep.mp3"))
        self.ticketbeep_snd = pg.mixer.Sound(path.join(self.snd_dir, "ticketbeep.mp3"))
        self.vendingmachine_snd = pg.mixer.Sound(path.join(self.snd_dir, "vendingmachine.mp3"))
        self.mc_snd = pg.mixer.Sound(path.join(self.snd_dir, "mcsound.mp3"))
        self.place_snd = pg.mixer.Sound(path.join(self.snd_dir, "place.mp3"))
        self.train_arrival_snd = pg.mixer.Sound(path.join(self.snd_dir, "train_arrival.mp3"))
        self.train_leave_snd = pg.mixer.Sound(path.join(self.snd_dir, "train_leave.mp3"))

        self.map = Map(path.join(self.game_dir, map))

        try:
            with open(self.game_Save_file, 'x', encoding="utf-8") as file: #creates new save fle
                file.write("hello world")
            print("file created successfully") #test
        except FileExistsError: #if it already exists, prevents error from stopping program
            print("File already exists")

        with open(self.game_Save_file, 'r') as file: #opens save file to read
            try:
                self.high_score = int(file.read()) #type casting, converts file content to integer
            except:
                # self.high_score = 0
                print("high score not read")

    def new(self):
        self.map = Map(f"level{self.level}.txt") #will be both 1 and 2
        self.camera = Camera(self.map.width, self.map.height)
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group() #includes walls + benches
        self.all_stairs = pg.sprite.Group()
        self.all_stairs1 = pg.sprite.Group()
        self.all_stairs2 = pg.sprite.Group()
        self.all_sprites = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_powerups = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_keys = pg.sprite.Group()
        self.all_doors = pg.sprite.Group()
        self.all_panels = pg.sprite.Group()
        self.all_fare_gates = pg.sprite.Group()
        self.all_ticket_machines = pg.sprite.Group()
        self.all_vending_machines = pg.sprite.Group()
        self.all_lost_phones = pg.sprite.Group()
        self.all_lost_found = pg.sprite.Group()
        self.all_trains = pg.sprite.Group()
        self.all_packages = pg.sprite.Group()
        self.all_departure_boards = pg.sprite.Group()
        self.all_guide_dots = pg.sprite.Group()
        self.snack_menu_open = False
        self.snack_bought = ""

        for row, tiles in enumerate(self.map.data): #look into level 1 text
            for col, tile, in enumerate(tiles): #check each of the tiles
                if tile == ('1'): # wall variable
                    Wall(self,col,row) #instantiate at that point
                if tile == 'M': #mob
                    Mob(self,col,row)
                if tile == 'C': #coin
                    Coin(self,col,row)
                if tile == '3': #stairs
                    Stair1(self,col,row)
                if tile == '5':
                    Stair2(self,col,row)
                if tile == 'd':
                    LBench(self,col,row)
                if tile == 'b':
                    RBench(self,col,row)
                # if tile == '0':
                #     Stair0(self,col,row)
                # if tile == '9':
                #     Stair9(self,col,row)
                if tile == 'K':
                    Key(self,col,row)
                if tile == "D":
                    Door(self, col, row)
                if tile == "E":
                    ElectricPanel(self, col, row)
                if tile == "2":
                    FareGate(self, col, row)
                if tile == "T":
                    TicketMachine(self, col, row)
                if tile == "V":
                    VendingMachine(self, col, row)
                if tile == "L":
                    LostPhone(self, col, row)
                if tile == "F":
                    LostAndFound(self, col, row)
                if tile == "4":
                    Track(self, col, row)
                if tile == "Q":
                    Package(self, col, row)
                if tile == "A":
                    DepartureBoard(self, col, row)
                if tile == "I":
                    EntranceSign(self, col, row, 1)
                if tile == "J":
                    EntranceSign(self, col, row, 2)
                if tile == "U":
                    EntranceSign(self, col, row, 3)
                if tile == "W":
                    EntranceSign(self, col, row, 4)
                if tile == "g":
                    GuideDot(self, col, row)
                #map each stair marker to its entrance number
                stair_numbers = {"q": 1,"r": 2,"s": 3,"t": 4}
                if tile in stair_numbers:
                    entrance_number = stair_numbers[tile]
                    #use the right stair sprite for the current level
                    if self.level == 1:
                        Stair0(self, col, row, entrance_number)
                    else:
                        Stair9(self, col, row, entrance_number)
        for row, tiles in enumerate(self.map.data): #same thing but for player
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self,col,row)
        if self.level == 2:
            Train(self)

    def run(self):
        self.playing = True
        while self.playing: #always be True until exits game
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            self.update() #updates sprite
            self.draw() #draws background color

    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT: #quits
                if self.score > self.high_score: #makes sure it doesn't reset to a lower high score
                    with open(path.join(self.game_dir, self.game_Save_file), 'w') as f: #creates the new file, writes in it
                        f.write(str(self.score)) #writes score file
                if self.playing:
                    self.playing = False
                self.running = False
            #E key handler
            if event.type == pg.KEYUP and event.key == pg.K_e: #allow E to be used again after released
                self.e_needs_release = False
            if event.type == pg.KEYDOWN and event.key == pg.K_e:
                if not self.e_needs_release: #the order of what is pressed first if they are nearby
                    self.e_needs_release = True
                    if not self.open_vending_menu():
                        if not self.enter_train_nearby():
                            if not self.activate_nearby_board():
                                if not self.buy_ticket_nearby():
                                    self.activate_nearby_panel()
            if event.type == pg.MOUSEBUTTONDOWN and self.snack_menu_open: #checks any clicks when the menu is open
                for snack, (button, price) in self.get_snack_buttons().items(): #check each snack button
                    if button.collidepoint(event.pos): #if the click landed on the button
                        self.buy_snack(snack, price)
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE: #check for esc key
                self.snack_menu_open = False #close menu
            if event.type == pg.KEYDOWN and event.key == pg.K_q:
                self.return_phone_nearby()
            if event.type == pg.KEYDOWN and event.key == pg.K_r:
                self.restart_requested = True
                self.playing = False
    def start_station_sound(self):
        pg.mixer.music.load(path.join(self.snd_dir, "station_ambience.mp3"))
        pg.mixer.music.play()
    def reset_game(self): #reset everything
        self.level = 1
        self.time_left = 120
        self.game_over = False
        self.won = False
        self.ending = False
        self.ending_timer = 0
        self.transitioning = False
        self.key_count = 0
        self.tickets = 0
        self.money = 100
        self.powered_panels = set()
        self.phone_collected = False
        self.phone_returned = False
        self.food_inventory = []
        self.has_package = False
        self.board_on = False
        self.e_needs_release = False
    def draw_text(self,text,size,color,x,y):
        font_name = pg.font.match_font('arial') #assigns arial font to font_name
        font = pg.font.Font(font_name, size) #sets the font with size and type from line above
        text_surface = font.render(text, True, color) #calculates the text
        text_rect = text_surface.get_rect() 
        text_rect.midtop = (x,y) #position on screen
        self.screen.blit(text_surface, text_rect)

    def update(self):
        # self.all_sprites.update()
        self.camera.update(self.player) #make it stay centered on the player
        if self.ending:
            self.ending_timer += self.dt
            train = next(iter(self.all_trains), None)
            if train:
                if self.ending_timer < 1:
                    #move player toward the center of the train for one second
                    target_x = train.rect.centerx
                    target_y = train.rect.centery
                    self.player.pos.x += (target_x - self.player.pos.x) * self.dt * 4
                    self.player.pos.y += (target_y - self.player.pos.y) * self.dt * 4
                else:
                    if not self.leave_sound_played:
                        self.train_leave_snd.play()
                        self.leave_sound_played = True
                    #after going in, move player and train away at the same time
                    self.player.pos.y += 100 * self.dt
                    train.rect.y += 100 * self.dt
                #meep the player's collision and rectangles at its new position
                self.player.hit_rect.center = self.player.pos
                self.player.rect.center = self.player.hit_rect.center
            if self.ending_timer >= 6:
                self.won = True
                self.game_over = True
                self.ending = False
                pg.mixer.music.stop()
            self.camera.update(self.player)
            return
        if self.game_over:
            return #stops the method from running because its over

        self.time_left -= self.dt #subtracts time
        if self.time_left <= 0:
            self.time_left = 0 #won't display (-) #
            self.game_over = True
            pg.mixer.music.stop()
            return #stops sprites from moving again

        #update sprites and camera
        self.all_sprites.update()
        self.update_gate_swipes()
        self.camera.update(self.player)

#I used ChatGPT for the lines of nearby_area, I asked it how to check if the hitbox of the player is in range to the object
#I learned about the inflate tool, which expands the hitbox of the player while keeping it anchored at the original center
#this way, whenever the enlargened hitbox touches the object, it will show the prompt I want

    def activate_nearby_panel(self):
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
        for panel in self.all_panels: #in current level
            #activate first unpowered panel within range
            if not panel.powered and nearby_area.colliderect(panel.rect):
                panel.turn_on()
                self.panelswitch_snd.play()
                #save ID panel so it stays after changing
                self.powered_panels.add(panel.power_id)
                return
    def buy_ticket_nearby(self):
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2) #interaction range for player
        for machine in self.all_ticket_machines:
            if nearby_area.colliderect(machine.rect): #if close enough
                if self.money >= 5:
                    self.money -= 5
                    self.tickets += 1
                    self.ticketbeep_snd.play()
                    return True #tell the handler that the ticket was bought
        return False #no machine was in range, so no ticket was bought
    def update_gate_swipes(self):
        keys = pg.key.get_pressed()
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
        for gate in self.all_fare_gates:
            if gate.opened: 
                gate.open_time += self.dt #add frames time to timer
                if gate.open_time >= 2: # if its been open for more than 2 sec
                    gate.close_gate()
                continue #skip if its open
            if nearby_area.colliderect(gate.rect) and keys[pg.K_e] and self.tickets > 0: #requirements
                gate.swipe_time += self.dt#add the time since the previous frame to the swipe progress
                if gate.swipe_time >= 1:
                    gate.open_gate()
                    self.farebeep_snd.play()
                    self.tickets -= 1
                    gate.swipe_time = 0 #reset
            else: #restart swipe if E is released, player walks away, or has no ticket
                gate.swipe_time = 0
    def open_vending_menu(self):
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2) #expand hitbox
        for machine in self.all_vending_machines:
            if nearby_area.colliderect(machine.rect): 
                self.snack_menu_open = True #open the menu
                return True
        return False #not in range
    def get_snack_buttons(self):
        return {"Doritos": (pg.Rect(WIDTH // 2 - 180, HEIGHT // 2 - 20, 110, 50), 4),"Red Bull": (pg.Rect(WIDTH // 2 - 55, HEIGHT // 2 - 20, 110, 50), 6),
                "Skittles": (pg.Rect(WIDTH // 2 + 70, HEIGHT // 2 - 20, 110, 50), 3)}  #x,y,width,height,price
    def buy_snack(self, snack, price):
        if self.money >= price:
            self.money -= price
            self.vendingmachine_snd.play()
            pg.time.wait(2200)
            self.food_inventory.append(snack) #add snack to inventory
        self.snack_menu_open = False
    def return_phone_nearby(self):
        if not self.phone_collected or self.phone_returned:
            return #stop completely if player hasn't picked up or alr returned it
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
        for counter in self.all_lost_found: #
            if nearby_area.colliderect(counter.rect):
                self.phone_returned = True
                self.place_snd.play()
                return #stop checking for nearby counters  
    def enter_train_nearby(self):
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
        for train in self.all_trains:
            if train.arrived and nearby_area.colliderect(train.rect):
                if self.objectives_complete():
                    self.ending = True
                    self.ending_timer = 0
                    self.leave_sound_played = False
                return True
        return False
    def activate_nearby_board(self):
        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
        for board in self.all_departure_boards:
            if nearby_area.colliderect(board.rect):
                if not self.board_on:
                    board.turn_on()
                    self.panelswitch_snd.play()
                return True
        return False
    def show_home_screen(self): #used very little help from ChatGPT for the base of this code
        play_color = (155, 190, 160)
        how_color = (170, 155, 195) 
        state = "home"  #current menu page
        play_button = pg.Rect(WIDTH // 2 - 130, 210, 260, 58)
        how_button = pg.Rect(WIDTH // 2 - 130, 285, 260, 58)
        toggle_button = pg.Rect(WIDTH // 2 + 55, 370, 90, 40)
        back_button = pg.Rect(WIDTH // 2 - 100, 430, 200, 50)
        while self.running and state != "play":
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                #check for clicks on menu buttons
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    if state == "home":
                        if play_button.collidepoint(event.pos):
                            state = "play"
                        elif how_button.collidepoint(event.pos):
                            state = "instructions"
                        elif toggle_button.collidepoint(event.pos):
                            self.guiding_line = not self.guiding_line
                    elif state == "instructions" and back_button.collidepoint(event.pos):
                        state = "home"
            #draw the menu background and set up fonts
            self.screen.fill((32, 24, 45))
            title_font = pg.font.SysFont("bahnschrift", 72, bold=True)
            button_font = pg.font.SysFont("bahnschrift", 36)
            small_font = pg.font.SysFont("bahnschrift", 28)
            if state == "home":
                title = title_font.render("One Minute to Metro", True, WHITE)
                self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 115)))
                #draw the play button
                pg.draw.rect(self.screen, play_color, play_button)
                play_text = button_font.render("Play", True, WHITE)
                self.screen.blit(play_text, play_text.get_rect(center=play_button.center))
                #draw the how to play button
                pg.draw.rect(self.screen, how_color, how_button,)
                how_text = button_font.render("How to Play", True, WHITE)
                self.screen.blit(how_text, how_text.get_rect(center=how_button.center))
                #draw the guiding line label and toggle
                guide_text = small_font.render("Guiding Line", True, WHITE)
                self.screen.blit(guide_text, (WIDTH // 2 - 145, 376))
                #change the toggle color and knob position based on its setting
                toggle_color = (45, 170, 100) if self.guiding_line else (100, 100, 110)
                pg.draw.rect(self.screen, toggle_color, toggle_button, border_radius=20)
                knob_x = toggle_button.right - 20 if self.guiding_line else toggle_button.left + 20
                pg.draw.circle(self.screen, WHITE, (knob_x, toggle_button.centery), 15)
                guide_note_font = pg.font.SysFont("bahnschrift", 22)
                guide_note = guide_note_font.render("Guiding path skips electrical panels and shows other objectives",True,WHITE)
                self.screen.blit(guide_note, guide_note.get_rect(center=(WIDTH // 2, 435)))
            else:
                #draw the instructions page
                title = title_font.render("How to Play", True, WHITE)
                self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))
                instructions = [
                    "Move with WASD or the arrow keys",
                    "Press E to use nearby objects and gates",
                    "Complete all quests displayed in top right to board the train",
                    "Reach the train before the timer runs out",
                    "Press R to restart game",
                    "PAY ATTENTION TO YOUR MONEY AND KEYS"
                ]
                #draw each instruction on its own line
                for i, line in enumerate(instructions):
                    text = small_font.render(line, True, WHITE)
                    self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 190 + i * 42)))
                #draw the back button
                pg.draw.rect(self.screen, (60, 95, 145), back_button, border_radius=10)
                back_text = button_font.render("Back", True, WHITE)
                self.screen.blit(back_text, back_text.get_rect(center=back_button.center))
            if state == "play":
                break
            pg.display.flip() #show the completed menu frame
            self.clock.tick(FPS) #limit how fast the menu redraws
    def show_countdown(self):
        font = pg.font.Font(None, 150)
        for number in ["3", "2", "1"]:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                    return
            self.draw() #draw the map and sprites underneath
            darkness = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            darkness.fill((40, 40, 40, 170)) #transparent dark gray overlay
            self.screen.blit(darkness, (0, 0))
            text = font.render(number, True, WHITE)
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            pg.display.flip()
            pg.time.wait(1000)
    def objectives_complete(self): #objective check
        panels_done = len(self.powered_panels) >= self.total_panels
        phone_done = self.phone_returned
        snack_done = len(self.food_inventory) > 0
        package_done = self.has_package
        return panels_done and phone_done and snack_done and package_done #will return True once all is completed
    def draw(self):
        #order matters: first things are on the bottom because they are the first to be drawn
        #the last lines in this method are drawn on top or last
        self.screen.fill(BGCOLOR) #background color
        for sprite in self.all_sprites: 
            #adjust position of sprite the pos in the game world using the camera offset


#I used ChatGPT to help me apply not only the images for the sprite with side scroller effect
#but also the other sprites like the train, etc
#Blit is short for block transfer, and it is a method that copies the pixels from one image onto another
#and it effectively draws an image onto the screen or background, similar to the original 
#AI helped me debug it because the sprites would not show up, and it wanted me to use blit


            self.screen.blit(sprite.image, self.camera.apply(sprite)) #draws each sprite in the screen based on camera (first parameter is image, second is position)
        #adding darkness to the screen with light around the player
        darkness = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA) #layer over the screen

#I used ChatGPT for this
#I learned that normally, if I use pg.Surface, it will only take the RGB values, making it solid
#SRCALPHA makes it so that it can take a fourth value, alpha, which allows the color to become opaque and transparent
#which is what I wanted for the darkness and light, and I will use this for a few sprites and the rest of darkness code

        darkness.fill((0, 0, 0, 200)) #fills layer with transparent black color

        player_screen = self.camera.apply(self.player) #(x,y) of players top left pos
        #calculates the center of the player on the screen
        light_center = (player_screen[0] + self.player.rect.width // 2, player_screen[1] + self.player.rect.height // 2,)
        pg.draw.circle(darkness, (0, 0, 0, 0), light_center, 80) #visible area/transparent circle on center of player

        if self.stair_message:
            message = pg.font.Font(None, 28).render(self.stair_message, True, WHITE)
            message_rect = message.get_rect(center=(WIDTH // 2, HEIGHT - 100))
            background = message_rect.inflate(24, 14)
            pg.draw.rect(self.screen, (25, 25, 30), background)
            pg.draw.rect(self.screen, WHITE, background, 2)
            self.screen.blit(message, message_rect)
        if self.snack_menu_open:
            menu = pg.Rect(WIDTH // 2 - 210, HEIGHT // 2 - 100, 420, 200) #the menu box
            pg.draw.rect(self.screen, (35, 40, 50), menu) #fill box with color
            pg.draw.rect(self.screen, WHITE, menu, 3) #white border
            #title for the popup
            title = pg.font.Font(None, 32).render("Choose a snack", True, WHITE)
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
            for snack, (button, price) in self.get_snack_buttons().items(): #draw each snack button
                pg.draw.rect(self.screen, (80, 100, 120), button)
                pg.draw.rect(self.screen, WHITE, button, 2)
                label = pg.font.Font(None, 22).render(f"{snack} ${price}", True, WHITE) #text for snack and its price
                self.screen.blit(label, label.get_rect(center=button.center)) #center label on the button
            #instructions for the user on how to buy it
            hint = pg.font.Font(None, 20).render("Click a snack | Esc to close", True, WHITE)
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 65)))

        for panel in self.all_panels:
            if panel.powered:
                panel_screen = self.camera.apply(panel) #convert the world pos to screen pos so we can use
                panel_center = (panel_screen[0] + TILESIZE // 2, panel_screen[1] + TILESIZE // 2) #find center of the panel on screen
                pg.draw.circle(darkness, (0, 0, 0, 0), panel_center, 550) #transparente circle to show lit area
        
        self.screen.blit(darkness, (0, 0)) #apply darkness

        if self.guiding_line:
            for dot in self.all_guide_dots:
                self.screen.blit(dot.image, self.camera.apply(dot)) #uses the same thing as the player sprite, odes it for all of them

        nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2) #expand player's rect to find nearby panels
        for door in self.all_doors:
            if nearby_area.colliderect(door.rect):
                door_screen = self.camera.apply(door)
                if self.key_count > 0:
                    message = "Press E to open door"
                else:
                    message = "You need a key"
                prompt = pg.font.Font(None, 20).render(message, True, WHITE)

#popup:
#I used Google AI overview (Gemini) on how I can create a prompt
#midbottom is where the rectangle will be anchored at, at the bottom center edge at a specific coordinate (what comes up after)
#The two parameters makes it so that the prompt will be displayed right above the door but with a four pixel gap
#it uses [0] and [1] because that is the x,y coordinate, and I will use this for all the other popups

                prompt_rect = prompt.get_rect(midbottom=(door_screen[0] + TILESIZE // 2, door_screen[1] - 4))
                background = prompt_rect.inflate(12, 8)
                pg.draw.rect(self.screen, (25, 25, 30), background)
                self.screen.blit(prompt, prompt_rect)
        for machine in self.all_ticket_machines:
            if nearby_area.colliderect(machine.rect):
                machine_screen = self.camera.apply(machine) #world pos -> screen pos
                prompt = pg.font.Font(None, 20).render("Press E to buy ticket", True, WHITE)
                prompt_rect = prompt.get_rect(midbottom=(machine_screen[0] + TILESIZE // 2, machine_screen[1] - 4)) #position of popup above machine
                background = prompt_rect.inflate(12, 8) #dark background
                pg.draw.rect(self.screen, (25, 25, 30), background)
                self.screen.blit(prompt, prompt_rect) #draw prompt

        for gate in self.all_fare_gates:
            if not gate.opened and nearby_area.colliderect(gate.rect):
                gate_screen = self.camera.apply(gate)
                if self.tickets > 0:
                    message = "Hold E to swipe ticket"
                else:
                    message = "Buy a ticket first"
                prompt = pg.font.Font(None, 20).render(message, True, WHITE) #create popup
                prompt_rect = prompt.get_rect(midbottom=(gate_screen[0] + TILESIZE // 2, gate_screen[1] - 4)) #position popup
                background = prompt_rect.inflate(12, 8) 
                pg.draw.rect(self.screen, (25, 25, 30), background)
                self.screen.blit(prompt, prompt_rect) #draw prompt on to screen

        for panel in self.all_panels:
            if not panel.powered and nearby_area.colliderect(panel.rect):
                panel_screen = self.camera.apply(panel)
                prompt = pg.font.Font(None, 20).render("Press E to activate electricity", True, WHITE) #prompt text for instructions
                prompt_rect = prompt.get_rect(midbottom=(panel_screen[0] + TILESIZE // 2, panel_screen[1] - 4))
                background = prompt_rect.inflate(12, 8) #behind the prompt so its easier to read
                pg.draw.rect(self.screen, (25, 25, 30), background)
                self.screen.blit(prompt, prompt_rect) #draw prompt
        if not self.snack_menu_open:
            for machine in self.all_vending_machines: #same popup as the others
                if nearby_area.colliderect(machine.rect):
                    machine_screen = self.camera.apply(machine)
                    prompt = pg.font.Font(None, 20).render("Press E to buy a snack", True, WHITE)
                    prompt_rect = prompt.get_rect(midbottom=(machine_screen[0] + TILESIZE // 2, machine_screen[1] - 4))
                    background = prompt_rect.inflate(12, 8)
                    pg.draw.rect(self.screen, (25, 25, 30), background)
                    self.screen.blit(prompt, prompt_rect)

        if not self.phone_returned:
            nearby_area = self.player.rect.inflate(TILESIZE * 2, TILESIZE * 2)
            for counter in self.all_lost_found:
                if nearby_area.colliderect(counter.rect):
                    counter_screen = self.camera.apply(counter)
                    if self.phone_collected:
                        message = "Press Q to return phone"
                    else:
                        message = "Find the phone first"
                    prompt = pg.font.Font(None, 20).render(message, True, WHITE)
                    prompt_rect = prompt.get_rect(midbottom=(counter_screen[0] + TILESIZE // 2, counter_screen[1] - 4))
                    background = prompt_rect.inflate(12, 8)
                    pg.draw.rect(self.screen, (25, 25, 30), background)
                    self.screen.blit(prompt, prompt_rect)
        for train in self.all_trains:
            if train.arrived:
                nearby_area = self.player.rect.inflate(TILESIZE * 3, TILESIZE * 3)
                if train.arrived and nearby_area.colliderect(train.rect):
                    train_screen = self.camera.apply(train)
                    if self.has_package:
                        message = "Press E to board the train"
                    else:
                        message = "Complete all quests to board"
                    prompt = pg.font.Font(None, 20).render(message, True, WHITE)
                    prompt_rect = prompt.get_rect(midbottom=(train_screen[0] + train.rect.width // 2, train_screen[1] + TILESIZE * 12 - 4))
                    background = prompt_rect.inflate(12, 8)
                    pg.draw.rect(self.screen, (25, 25, 30), background)
                    self.screen.blit(prompt, prompt_rect)
        for board in self.all_departure_boards:
            if nearby_area.colliderect(board.rect):
                board_screen = self.camera.apply(board)
                if self.board_on:
                    message = "Next train: Metro Center - Platform 2"
                else:
                    message = "Press E to activate departure board"
                prompt = pg.font.Font(None, 20).render(message, True, WHITE)
                prompt_rect = prompt.get_rect(midbottom=(board_screen[0] + board.rect.width // 2, board_screen[1] - 4))
                background = prompt_rect.inflate(12, 8)
                pg.draw.rect(self.screen, (25, 25, 30), background)
                self.screen.blit(prompt, prompt_rect)

        # self.draw_text(f"Frames per second: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/2, HEIGHT/4 - 100)
        self.draw_text(f"Money: ${self.money}", 30, (255, 220, 70), 90, HEIGHT - 45)
        self.draw_text(f"Tickets: {self.tickets}", 24, WHITE, WIDTH - 70, HEIGHT - 70)
        self.draw_text(f"Keys: {self.key_count}", 24, WHITE, WIDTH - 70, HEIGHT - 40)
        self.draw_text(f"Time: {int(self.time_left)}", 30, WHITE, WIDTH // 2, 10)

#I used a little bit ChatGPT to help find a way to display the inventory with the added snacks
#The first part takes all the items (the snacks) from the self.food_inventory and displays them as a list with a comma between
#The if else checks wheter or not if there is actually anything in there, if there is it will say True and join it, if not then say None
#I learned about the use of "join", which is string method that takes a list and glues them together into one  string 
#and places whatever string that is called on in between each item

        food_text = ", ".join(self.food_inventory) if self.food_inventory else "None" #join snack names with comma, if it's empty -> None
        self.draw_text(f"Food: {food_text}", 20, WHITE, WIDTH // 2, HEIGHT - 40)

        objectives = [
            ("Activate all panels", len(self.powered_panels) >= self.total_panels),
            ("Find and collect the phone", self.phone_collected),
            ("Return phone to lost and found", self.phone_returned),
            ("Get a snack", len(self.food_inventory) > 0),
            ("Pick up the package", self.has_package),
            ("Activate departure board", self.board_on)
        ]

        #draw the black objective panel in the top-right corner
        panel_rect = pg.Rect(WIDTH - 300, 10, 290, 181)
        pg.draw.rect(self.screen, BLACK, panel_rect)
        pg.draw.rect(self.screen, WHITE, panel_rect, 2)
        font = pg.font.Font(None, 24)
        title = font.render("OBJECTIVES", True, WHITE)
        self.screen.blit(title, (panel_rect.x + 10, panel_rect.y + 8))
        #draw each objective, using green when it is complete
        for i, (objective, completed) in enumerate(objectives):
            color = GREEN if completed else WHITE
            text = font.render(objective, True, color)
            self.screen.blit(text, (panel_rect.x + 10, panel_rect.y + 35 + i * 23))

        if self.game_over:
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 170)) #gray transparent background
            self.screen.blit(overlay, (0, 0))
            if self.won:
                self.draw_text("YOU CAUGHT THE TRAIN!", 48, WHITE, WIDTH // 2, HEIGHT // 2)
            else:
                self.draw_text("THE TRAIN HAS DEPARTED", 48, WHITE, WIDTH // 2, HEIGHT // 2)
        
        # self.draw_text(f"Coins: " + str(self.player.coins), 24, WHITE, WIDTH/2, HEIGHT/7 + 10)
        # self.draw_text(f"Score: " + str(self.score), 24, WHITE, WIDTH/2, HEIGHT/4 + 40)
        # self.draw_text(f"High Score: " + str(self.high_score), 24, WHITE, WIDTH/2, HEIGHT/12)
        pg.display.flip()


#I used ChatGPT to solve the issue with placing the player in a different spot then the starting position
#it still is very glitchy and doesn't work properly most of the time
#it save previous level number, switches to the new level that player wwants to go to, and calls self.new to instantiate new map
#then searches the new map for the stairs that connects back to previous level with the same entrance_number that I created
#tests four spots around the stairs (above, below, left,right) by using a temporary copy of the player's hitbox
#Lastly, it moves the player to the very first spot that doesn't collide with a wall, and activates self.transitioning to True

    def change_level(self, level, old_stair): 
        old_level = self.level  #remember which level the player is leaving
        #find this stair's position among stairs that lead to the destination level
        source_stairs = [stair for stair in self.all_stairs if stair.target_level == level]
        stair_index = source_stairs.index(old_stair)
        #use the stair in the same position on the destination level
        self.level = level
        self.new()  #load the destination level;  initially places the player at P
        #find a destination stair that leads back to the level we just left
        matching_stairs = [stair for stair in self.all_stairs if stair.target_level == old_level and stair.entrance_number == old_stair.entrance_number]
        if matching_stairs:
            #choose the matching stair closest to the stair the player used
            destination_stair = matching_stairs[0]
            #place the player one tile above that stair
            #check the tiles beside the stair, starting above it
            spawn_positions = [
                (destination_stair.rect.centerx, destination_stair.rect.top - TILESIZE // 2),
                (destination_stair.rect.centerx, destination_stair.rect.bottom + TILESIZE // 2),
                (destination_stair.rect.left - TILESIZE // 2, destination_stair.rect.centery),
                (destination_stair.rect.right + TILESIZE // 2, destination_stair.rect.centery)
            ]
            for spawn_x, spawn_y in spawn_positions:
                test_rect = self.player.hit_rect.copy() #copy players hitbox
                test_rect.center = (spawn_x, spawn_y) #move copy to possible spawn spot
                #use the first position that doesn't overlap a wall
                if not any(test_rect.colliderect(wall.rect) for wall in self.all_walls):
                    self.player.pos.x = spawn_x
                    self.player.pos.y = spawn_y
                    self.player.hit_rect.center = self.player.pos
                    self.player.rect.center = self.player.hit_rect.center
                    break
        self.transitioning = True

if __name__ == "__main__":
    g = Game()
    g.show_home_screen()

while g.running: #keeps window opening forever
    if g.restart_requested:
        g.restart_requested = False
        g.reset_game()
    g.new()
    g.show_countdown()
    if g.running:
        g.start_station_sound()
        g.run()