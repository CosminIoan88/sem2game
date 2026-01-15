import pygame


class Camera:
    def __init__(self, width, height, drawSurface):
        self.width = width
        self.height = height
        self.x = 0
        self.y = 0
        self.drawSurface = drawSurface
        self.follow = None

    def update(self, newPos=None):
        if newPos:
            self.x = newPos[0]
            self.y = newPos[1]
        elif self.follow:
            frect = self.follow.rect
            if frect.left < self.x + self.drawSurface.get_width() // 4 and self.x > 0:
                self.x = frect.left - self.drawSurface.get_width() // 4
                if self.x < 0:
                    self.x = 0
            if (
                frect.right > self.x + self.drawSurface.get_width() // 4 * 3
                and self.x < self.width - self.drawSurface.get_width()
            ):
                self.x = frect.right - self.drawSurface.get_width() // 4 * 3
                if self.x > self.width - self.drawSurface.get_width():
                    self.x = self.width - self.drawSurface.get_width()
            if frect.top < self.y + self.drawSurface.get_height() // 4 and self.y > 0:
                self.y = frect.top - self.drawSurface.get_height() // 4
                if self.y < 0:
                    self.y = 0
            if (
                frect.bottom > self.y + self.drawSurface.get_height() // 4 * 3
                and self.y < self.height - self.drawSurface.get_height()
            ):
                self.y = frect.bottom - self.drawSurface.get_height() // 4 * 3
                if self.y > self.height - self.drawSurface.get_height():
                    self.y = self.height - self.drawSurface.get_height()

        print(f"Updated camera position ({self.x}, {self.y})")

    def draw(self, entity):
        self.drawSurface.blit(entity.image, self.apply(entity.rect))

    def follow_entity(self, entity):
        self.follow = entity
        self.update()

    def move_right(self, speed):
        self.x += speed

    def move_left(self, speed):
        self.x -= speed

    def move_up(self, speed):
        self.y -= speed

    def move_down(self, speed):
        self.y += speed

    def apply(self, entity):
        return pygame.Rect(
            entity.x - self.x, entity.y - self.y, entity.width, entity.height
        )
