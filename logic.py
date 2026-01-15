import os
import random

import pygame

from camera import Camera
from models import Character, Platform


class Game:
    def __init__(self, screen_width=900, screen_height=500):
        pygame.init()

        pygame.font.init()

        self.width = screen_width
        self.height = screen_height

        self.window = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("Space fight")
        self.fps = 60

        self.camera = Camera(self.width * 2, self.height, self.window)

        self.state = "menu"

        # Initializari pentru joc
        self.all_objects = []
        self.platforms = []
        self.player = None

        self.game_started = False

    def add_platform(self, x, y, width=1, height=1):
        platform = Platform(x, y, width, height)
        self.platforms.append(platform)
        self.all_objects.append(platform)

    def add_character(self, x, y, platforms):
        character = Character(x, y, platforms)
        self.all_objects.append(character)
        return character

    def prepare_game(self):
        self.all_objects = []
        self.platforms = []
        self.add_platform(0, self.height - 50, self.width * 2 // 50, 1)
        self.add_platform(self.width // 2, self.height - 200, 3, 1)
        self.player = self.add_character(100, 100, self.platforms)
        self.camera.follow_entity(self.player)
        self.game_started = True

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if self.player:
            if keys[pygame.K_RIGHT]:
                self.player.move_right()
            elif keys[pygame.K_LEFT]:
                self.player.move_left()
            else:
                self.player.stop()
            if keys[pygame.K_SPACE]:
                self.player.jump()

    def run_game(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = "menu"

        self.handle_input()
        # update all objects
        for obj in self.all_objects:
            obj.update()

        # Clear screen
        self.window.fill((0, 0, 0))
        self.camera.update()

        # draw all objects
        for obj in self.all_objects:
            obj.draw(self.camera)

        # update screen and limit fps
        pygame.display.update()
        self.clock.tick(self.fps)

    def run_menu(self):
        menu_font = pygame.font.SysFont("arial", 50)
        menu_items = ["Start New Game", "Quit"]
        if self.game_started:
            menu_items.insert(0, "Continue Game")

        active_item = 0
        is_running = True
        while is_running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    is_running = False
                    self.quit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        active_item = (active_item - 1) % len(menu_items)
                    elif event.key == pygame.K_DOWN:
                        active_item = (active_item + 1) % len(menu_items)
                    elif event.key == pygame.K_RETURN:
                        if menu_items[active_item] == "Start New Game":
                            self.prepare_game()
                            self.state = "running"
                            is_running = False
                        elif menu_items[active_item] == "Quit":
                            is_running = False
                            self.quit()
                        elif menu_items[active_item] == "Continue Game":
                            self.state = "running"
                            is_running = False

            # self.window.blit(self.bg_image, (0, 0))
            self.window.fill((0, 0, 0))
            for index, item in enumerate(menu_items):
                txt = item
                if index == active_item:
                    txt = f"> {item} <"
                menu_text = menu_font.render(txt, True, (255, 255, 255))
                self.window.blit(
                    menu_text,
                    (
                        self.width // 2 - menu_text.get_width() // 2,
                        150 + index * 100,
                    ),
                )
            pygame.display.update()
            self.clock.tick(60)

    def run(self):
        isRunning = True
        while isRunning:
            if self.state == "running":
                self.run_game()
            elif self.state == "paused":
                # Pause logic here
                pass
            elif self.state == "game_over":
                # Game over logic here
                pass
            elif self.state == "menu":
                self.run_menu()
            elif self.state == "quit":
                isRunning = False

    def quit(self):
        self.state = "quit"
