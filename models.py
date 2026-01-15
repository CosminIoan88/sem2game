import math
import random

import pygame


class GameObject:
    def __init__(self):
        self.image = None
        self.rect = pygame.Rect(0, 0, 0, 0)

    def update(self):
        pass

    def draw(self, camera):
        if self.image:
            camera.draw(self)


class Character(GameObject):
    def __init__(self, x, y, platforms):
        super().__init__()
        self.platforms = platforms
        # Image
        # self.image = pygame.Surface((50, 50))
        # self.image.fill((0, 255, 0))

        # Load all images for animation
        self.images_right = []
        for i in range(8):
            img = pygame.image.load(
                f"Assets/rpg/Characters/Soldier/Soldier/Soldier-Walk.png"
            )
            img = img.subsurface(pygame.Rect(i * 100 + 40, 40, 16, 16))
            img = pygame.transform.scale(img, (50, 50))
            self.images_right.append(img)
        self.images_left = []
        for i in range(8):
            img = pygame.transform.flip(self.images_right[i], True, False)
            self.images_left.append(img)

        self.image = self.images_right[0]
        self.current_image = 0
        self.anim_count = 0

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.gravity = 0.3
        self.velocity = 0
        self.acceleration = 0.5
        self.direction = 0

        self.canJump = False

    def update(self):
        self.canJump = False
        self.velocity += self.gravity
        self.rect.x += self.direction
        self.rect.y += self.velocity

        for platform in self.platforms:
            if self.rect.colliderect(platform.rect):
                if (
                    self.rect.bottom < platform.rect.top + self.velocity + 1
                    and self.velocity > 0
                ):
                    self.rect.bottom = platform.rect.top
                    self.velocity = 0
                    self.canJump = True
                elif self.rect.top < platform.rect.bottom and self.velocity < 0:
                    self.rect.top = platform.rect.bottom
                    self.velocity = 0
                elif (
                    self.rect.right > platform.rect.left
                    and self.rect.right < platform.rect.centerx
                    and self.direction > 0
                ):
                    self.rect.right = platform.rect.left
                    self.direction = 0
                elif (
                    self.rect.left < platform.rect.right
                    and self.rect.left > platform.rect.centerx
                    and self.direction < 0
                ):
                    self.rect.left = platform.rect.right
                    self.direction = 0

        # Animation
        if self.direction > 0:
            self.anim_count += self.direction
            if self.anim_count >= 10:
                self.anim_count = 0
                self.current_image = (self.current_image + 1) % 8
            self.image = self.images_right[self.current_image]
        elif self.direction < 0:
            self.anim_count += -self.direction
            if self.anim_count >= 10:
                self.anim_count = 0
                self.current_image = (self.current_image + 1) % 8
            self.image = self.images_left[self.current_image]
        else:
            self.image = self.images_right[0]

    def jump(self):
        if self.canJump:
            self.velocity = -10

    def move_left(self):
        if self.direction > -5:
            self.direction -= self.acceleration

    def move_right(self):
        if self.direction < 5:
            self.direction += self.acceleration

    def stop(self):
        if self.direction < -0.5:
            self.direction += self.acceleration
        elif self.direction > 0.5:
            self.direction -= self.acceleration
        else:
            self.direction = 0


class Platform(GameObject):
    def __init__(self, x, y, width=1, height=1):
        super().__init__()
        self.image = pygame.Surface((width * 50, height * 50))
        # self.image.fill((255, 0, 0))
        #
        img = pygame.image.load("Assets/brick/sprites/world_tileset.png")
        img = img.subsurface(pygame.Rect(16, 0, 16, 16))
        img = pygame.transform.scale(img, (50, 50))
        for w in range(width):
            for h in range(height):
                self.image.blit(img, (w * 50, h * 50))

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
