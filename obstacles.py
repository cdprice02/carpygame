import pygame as pg
import settings
import random


def randomObstacle():
    randInt = random.randrange(0, 1)
    if randInt == 0:
        return Tree(settings.dimensions)
    else:
        return Tree(settings.dimensions)


# obstacle for the player's progress
class Obstacle(pg.sprite.Sprite):
    def __init__(self, screenDimensions):
        super().__init__()

        # sets width based on screen width and height variably based on width
        screenWidth = screenDimensions[0]
        self.width = int(screenWidth / 10)
        self.height = self.width
        self.dimensions = (self.width, self.height)
        # sets obstacle's coords randomly above screen
        self.x = random.randrange(-self.width / 2, screenWidth - self.width / 2)
        self.y = random.randrange(-500, -self.height - 40)
        # sets initial speed randomly
        self.speed = [0, random.randrange(4, 6)]
        # defines if the obstacle has been scored by the scoring system
        self.scored = False
        self.initImageAndRect("images/noTexture.png")
        self.numColRects = 1
        self.initColRects(self.numColRects)

    # inits collisionRects of the object
    def initColRects(self, numColRects):
        self.collisionRects = [self.rect]

    # inits image and rect to correct scale and location
    def initImageAndRect(self, imagePath):
        self.image = pg.image.load(imagePath)
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        self.rect = self.rect.move((self.x, self.y))

    def update(self):
        self.rect.move(self.speed)
        for colRect in self.collisionRects:
            colRect.move(self.speed)


# a tree that serves as an obstacle
class Tree(Obstacle):
    def __init__(self, screenDimensions):
        super().__init__(screenDimensions)

        # sets height variably based on width
        heightVariation = random.randrange(int(-self.width / 10), int(self.width / 2))
        # updates dimensions, image, and rect
        self.height = self.width + heightVariation
        self.dimensions = (self.width, self.height)
        super().initImageAndRect("images/tree.png")
        self.numColRects = 7
        self.initColRects(self.numColRects)

    # inits the collisionRects of the tree
    def initColRects(self, numColRects):
        # inits trunkColRect and adds it to collisionRects array
        trunkColW = self.width / 3
        trunkColH = self.height / numColRects
        trunkColX = self.x + trunkColW
        trunkColY = self.y + self.height * (1 - 1 / numColRects)
        trunkColRect = pg.Rect(trunkColX, trunkColY, trunkColW, trunkColH)
        self.collisionRects = [trunkColRect]
        # inits rest of collisionRects with a triangular shape
        for i in range(1, numColRects):
            newWidth = self.width * (numColRects - i) / numColRects
            newHeight = self.height / numColRects
            newX = self.x + (self.width - newWidth) / 2
            newY = self.y + (numColRects - i - 1) * newHeight
            newRect = pg.Rect(newX, newY, newWidth, newHeight)
            self.collisionRects.append(newRect)

    def update(self):
        # moves the tree's rect and collisionRects and updates tree's coords
        self.rect = self.rect.move(self.speed)
        self.x = self.x + self.speed[0]
        self.y = self.y + self.speed[1]
        trunkColX = self.x + self.width / 3
        trunkColY = self.y + self.height * (1 - 1 / self.numColRects)
        trunkColW = self.width / 3
        trunkColH = self.height / self.numColRects
        trunkColRect = pg.Rect(trunkColX, trunkColY, trunkColW, trunkColH)
        self.collisionRects[0] = trunkColRect
        for i in range(1, self.numColRects):
            newWidth = self.collisionRects[i].width
            newHeight = self.collisionRects[i].height
            newX = self.x + (self.width - newWidth) / 2
            newY = newY = self.y + (self.numColRects - i - 1) * newHeight
            newRect = pg.Rect(newX, newY, newWidth, newHeight)
            self.collisionRects[i] = newRect
