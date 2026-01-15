import pygame
import os
import math
import random

pygame.font.init()
pygame.mixer.init()


class Config:
    """Configuration constants for the game."""
    WIDTH, HEIGHT = 900, 500
    WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Fight")

    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)
    YELLOW = (255, 255, 0)

    BORDER = pygame.Rect(WIDTH // 2 - 5, 0, 10, HEIGHT)

    BULLET_HIT_SOUND = pygame.mixer.Sound(os.path.join('Assets', 'explosion.wav'))
    BULLET_FIRE_SOUND = pygame.mixer.Sound(os.path.join('Assets', 'laser.wav'))

    HEALTH_FONT = pygame.font.SysFont('arial', 40)
    WINNER_FONT = pygame.font.SysFont('arial', 100)

    FPS = 60
    VEL = 5
    BULLET_VEL = 7
    MAX_BULLETS = 3
    SPACESHIP_WIDTH = 80
    SPACESHIP_HEIGHT = 60

    METEOR_WIDTH, METEOR_HEIGHT = 50, 50
    METEOR_VEL = 2

    YELLOW_HIT = pygame.USEREVENT + 1
    RED_HIT = pygame.USEREVENT + 2

    YELLOW_SPACESHIP_IMAGE = pygame.image.load(os.path.join('Assets', 'spaceship_yellow.png'))
    RED_SPACESHIP_IMAGE = pygame.image.load(os.path.join('Assets', 'spaceship_red.png'))
    METEOR_IMAGE = pygame.image.load(os.path.join('Assets', 'meteor.png'))
    SPACE_IMAGE = pygame.image.load(os.path.join('Assets', 'space.png'))

    SPACE = pygame.transform.scale(SPACE_IMAGE, (WIDTH, HEIGHT))


class Spaceship:
    """Represents a player's spaceship."""

    def __init__(self, x, y, width, height, image, rotation, health=10):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.image = image
        self.rotation = rotation
        self.health = health
        self.rect = pygame.Rect(x, y, height, width)  # Flipped for rotation
        self.bullets = []
        self.spaceship_image = pygame.transform.rotate(
            pygame.transform.scale(self.image, (self.width, self.height)), self.rotation
        )

    def draw(self, window):
        """Draws the spaceship on the window."""
        window.blit(self.spaceship_image, (self.rect.x, self.rect.y))
        for bullet in self.bullets:
            color = Config.YELLOW if self.rotation == 90 else Config.RED
            pygame.draw.rect(window, color, bullet)

    def move(self, keys_pressed, left_keys, right_keys, up_key, down_key, boundary):
        """Moves the spaceship based on key presses."""
        if keys_pressed[left_keys] and self.rect.x - Config.VEL > boundary.x:
            self.rect.x -= Config.VEL
        if keys_pressed[right_keys] and self.rect.x + Config.VEL + self.rect.width < boundary.x + boundary.width:
            self.rect.x += Config.VEL
        if keys_pressed[up_key] and self.rect.y - Config.VEL > 0:
            self.rect.y -= Config.VEL
        if keys_pressed[down_key] and self.rect.y + Config.VEL + self.rect.height < Config.HEIGHT:
            self.rect.y += Config.VEL

    def shoot(self):
        """Creates a bullet and adds it to the list."""
        if len(self.bullets) < Config.MAX_BULLETS:
            if self.rotation == 90:  # Yellow spaceship
                bullet = pygame.Rect(self.rect.x + self.rect.width, self.rect.y + self.rect.height // 2 - 2, 10, 5)
            else:  # Red spaceship
                bullet = pygame.Rect(self.rect.x, self.rect.y + self.rect.height // 2 - 2, 10, 5)
            self.bullets.append(bullet)
            Config.BULLET_FIRE_SOUND.play()

    def handle_bullets(self, opponent, meteors):
        """Moves bullets and handles collisions."""
        for bullet in self.bullets:
            if self.rotation == 90:  # Yellow's bullets
                bullet.x += Config.BULLET_VEL
                if opponent.rect.colliderect(bullet):
                    pygame.event.post(pygame.event.Event(Config.RED_HIT))
                    self.bullets.remove(bullet)
                elif bullet.x > Config.WIDTH:
                    self.bullets.remove(bullet)
            else:  # Red's bullets
                bullet.x -= Config.BULLET_VEL
                if opponent.rect.colliderect(bullet):
                    pygame.event.post(pygame.event.Event(Config.YELLOW_HIT))
                    self.bullets.remove(bullet)
                elif bullet.x < 0:
                    self.bullets.remove(bullet)

            for meteor in meteors:
                if meteor.rect.colliderect(bullet):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)


class Meteor:
    """Represents a meteor."""

    def __init__(self):
        self.rect = pygame.Rect(
            random.randint(Config.BORDER.x + Config.BORDER.width, Config.WIDTH - Config.METEOR_WIDTH),
            random.randint(0, Config.HEIGHT - Config.METEOR_HEIGHT),
            Config.METEOR_WIDTH, Config.METEOR_HEIGHT
        )
        self.image = pygame.transform.scale(Config.METEOR_IMAGE, (Config.METEOR_WIDTH, Config.METEOR_HEIGHT))
        angle = random.uniform(0, 2 * math.pi)
        self.x_vel = math.cos(angle) * Config.METEOR_VEL
        self.y_vel = math.sin(angle) * Config.METEOR_VEL

    def draw(self, window):
        """Draws the meteor."""
        window.blit(self.image, (self.rect.x, self.rect.y))

    def move(self):
        """Moves the meteor and handles bouncing off walls."""
        self.rect.x += self.x_vel
        self.rect.y += self.y_vel

        if self.rect.left < 0 or self.rect.right > Config.WIDTH:
            self.x_vel *= -1
        if self.rect.top < 0 or self.rect.bottom > Config.HEIGHT:
            self.y_vel *= -1


class Game:
    """Manages the main game loop and state."""

    def __init__(self):
        self.clock = pygame.time.Clock()
        self.yellow_spaceship = Spaceship(100, 300, Config.SPACESHIP_WIDTH, Config.SPACESHIP_HEIGHT,
                                          Config.YELLOW_SPACESHIP_IMAGE, 90)
        self.red_spaceship = Spaceship(700, 300, Config.SPACESHIP_WIDTH, Config.SPACESHIP_HEIGHT,
                                       Config.RED_SPACESHIP_IMAGE, 270)
        self.meteors = [Meteor() for _ in range(3)]

    def _handle_input(self):
        """Handles player input for movement and shooting."""
        keys_pressed = pygame.key.get_pressed()
        self.yellow_spaceship.move(keys_pressed, pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s,
                                   pygame.Rect(0, 0, Config.BORDER.x, Config.HEIGHT))
        self.red_spaceship.move(keys_pressed, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                                pygame.Rect(Config.BORDER.x + Config.BORDER.width, 0,
                                            Config.WIDTH - (Config.BORDER.x + Config.BORDER.width), Config.HEIGHT))

    def _handle_collisions(self):
        """Handles collisions between game objects."""
        self.yellow_spaceship.handle_bullets(self.red_spaceship, self.meteors)
        self.red_spaceship.handle_bullets(self.yellow_spaceship, self.meteors)

        for meteor in self.meteors:
            if self.yellow_spaceship.rect.colliderect(meteor.rect):
                pygame.event.post(pygame.event.Event(Config.YELLOW_HIT))
                meteor.rect.x = random.randint(Config.BORDER.x + Config.BORDER.width, Config.WIDTH - Config.METEOR_WIDTH)
                meteor.rect.y = random.randint(0, Config.HEIGHT - Config.METEOR_HEIGHT)
            if self.red_spaceship.rect.colliderect(meteor.rect):
                pygame.event.post(pygame.event.Event(Config.RED_HIT))
                meteor.rect.x = random.randint(0, Config.BORDER.x - Config.METEOR_WIDTH)
                meteor.rect.y = random.randint(0, Config.HEIGHT - Config.METEOR_HEIGHT)

    def _draw_window(self):
        """Draws all game elements to the window."""
        Config.WINDOW.blit(Config.SPACE, (0, 0))
        pygame.draw.rect(Config.WINDOW, Config.BLACK, Config.BORDER)

        red_health_text = Config.HEALTH_FONT.render("Health: " + str(self.red_spaceship.health), True, Config.WHITE)
        yellow_health_text = Config.HEALTH_FONT.render("Health: " + str(self.yellow_spaceship.health), True,
                                                       Config.WHITE)
        Config.WINDOW.blit(red_health_text, (Config.WIDTH - red_health_text.get_width() - 10, 10))
        Config.WINDOW.blit(yellow_health_text, (10, 10))

        self.yellow_spaceship.draw(Config.WINDOW)
        self.red_spaceship.draw(Config.WINDOW)

        for meteor in self.meteors:
            meteor.draw(Config.WINDOW)

        pygame.display.update()

    def _draw_winner(self, text):
        """Displays the winner text."""
        draw_text = Config.WINNER_FONT.render(text, True, Config.WHITE)
        Config.WINDOW.blit(draw_text, (
        Config.WIDTH / 2 - draw_text.get_width() / 2, Config.HEIGHT / 2 - draw_text.get_height() / 2))
        pygame.display.update()
        pygame.time.delay(5000)

    def run(self):
        """The main game loop."""
        running = True
        while running:
            self.clock.tick(Config.FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LCTRL:
                        self.yellow_spaceship.shoot()
                    if event.key == pygame.K_RCTRL:
                        self.red_spaceship.shoot()

                if event.type == Config.RED_HIT:
                    self.red_spaceship.health -= 1
                    Config.BULLET_HIT_SOUND.play()
                if event.type == Config.YELLOW_HIT:
                    self.yellow_spaceship.health -= 1
                    Config.BULLET_HIT_SOUND.play()

            winner_text = ""
            if self.red_spaceship.health <= 0:
                winner_text = "Yellow Wins!"
            if self.yellow_spaceship.health <= 0:
                winner_text = "Red Wins!"

            if winner_text:
                self._draw_winner(winner_text)
                break

            self._handle_input()
            self._handle_collisions()
            for meteor in self.meteors:
                meteor.move()
            self._draw_window()

        main()


def main():
    """Main function to run the game."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()

