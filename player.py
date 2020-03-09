import pygame as pg
import settings


# a player that the user is able to control
class Player(pg.sprite.Sprite):
    def __init__(self, screenDimensions):
        super().__init__()

        # defines dimensions based on screen dimensions
        screenWidth = screenDimensions[0]
        screenHeight = screenDimensions[1]
        self.width = int(screenWidth / 10)
        self.height = self.width
        self.dimensions = (self.width, self.height)
        # inits image and rect of the player
        self.image = pg.image.load("images/players/car.png")
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        # origin at center on x and 80% on y
        originX = screenWidth * 0.5 + self.width / 2
        originY = screenHeight * 0.8 - self.height / 2
        self.x = originX - self.width / 2
        self.y = originY - self.height / 2
        self.rectOrigin = (originX, originY)
        self.rect.center = self.rectOrigin
        # inits collisionRect with correct dimensions
        colOriginX = self.rect.x + self.width * 3 / 16
        colOriginY = self.rect.y + self.height / 16
        colWidth = self.width * 5 / 8
        colHeight = self.height * 15 / 16
        colRect = pg.Rect(colOriginX, colOriginY, colWidth, colHeight)
        self.collisionRect = colRect
        # initial speed of zero
        self.speed = [0, 0]
        # initially not crashed
        self.crashed = False

    # checks if the player has collided with the edge and if so updates speed
    def checkCollisionWithEdge(self, screenDimensions):
        screenWidth = screenDimensions[0]
        # player colliding with left side of screen
        if self.speed[0] < 0 and self.collisionRect.left < 0:
                self.speed[0] = 0
        # player colliding with right side of screen
        elif self.speed[0] > 0 and self.collisionRect.right > screenWidth:
                self.speed[0] = 0

    # handles the player's events
    def handleEvents(self, event):
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_LEFT:
                # player now going left
                self.speed[0] = -250
            elif event.key == pg.K_RIGHT:
                # player now going right
                self.speed[0] = 250
        elif event.type == pg.KEYUP:
            if event.key == pg.K_LEFT or event.key == pg.K_RIGHT:
                # player stopped
                self.speed[0] = 0

    def update(self, dt):
        self.checkCollisionWithEdge(settings.dimensions)
        # moves the player's rect and collisionRect
        self.x = self.x + self.speed[0] * dt
        self.y = self.y + self.speed[1] * dt
        self.rect = self.rect.move(self.speed[0] * dt, self.speed[1] * dt)
        self.collisionRect = self.collisionRect.move(self.speed[0] * dt, self.speed[1] * dt)
