import pygame as pg
import time
import random
import cProfile as profile


class Text(pg.sprite.Sprite):

    def __init__(self, text, font, color, align, x, y):

        super().__init__()

        self.color = color
        self.align = align.lower()
        self.x = x
        self.y = y
        self.font = font
        self.setText(text)
        self.updateImageAndRect()

    def textObjects(self):
        textSurface = self.font.render(self.text, True, self.color)
        return textSurface, textSurface.get_rect()

    def setText(self, text):
        self.text = text
        tS, tR = self.textObjects()
        self.textSurface = tS
        self.textRect = tR
        self.updateImageAndRect()

    def updateImageAndRect(self):
        self.image = self.textSurface
        self.rect = self.textRect
        if self.align == "c" or self.align == "center":
            self.textRect.center = ((self.x, self.y))
        elif self.align == "r" or self.align == "right":
            self.textRect.topright = ((self.x, self.y))
        else:
            self.textRect.topleft = ((self.x, self.y))


class Button(pg.sprite.Sprite):

    def __init__(self, x, y, w, h, text, font, color, hC, tC, tHC, callback):

        super().__init__()

        self.x = x
        self.y = y
        self.width = w
        self.height = h
        self.rect = pg.Rect(self.x, self.y, self.width, self.height)
        self.font = font
        self.text = text
        self.color = color
        self.hColor = hC
        self.tColor = tC
        self.tHColor = tHC
        cenX = self.x + self.width / 2
        cenY = self.y + self.height / 2
        self.tBox = Text(self.text, self.font, self.tColor, "c", cenX, cenY)
        self.hTBox = Text(self.text, self.font, self.tHColor, "c", cenX, cenY)
        self.callback = callback
        self.buttonDown = False
        self.hoverImage = pg.Surface((self.width, self.height))
        self.hoverImage.fill(self.hColor)
        hTX = self.hTBox.textRect.x - self.x
        hTY = self.hTBox.textRect.y - self.y
        self.hoverImage.blit(self.hTBox.textSurface, (hTX, hTY))
        self.baseImage = pg.Surface((self.width, self.height))
        self.baseImage.fill(self.color)
        bTX = self.tBox.textRect.x - self.x
        bTY = self.tBox.textRect.y - self.y
        self.baseImage.blit(self.tBox.textSurface, (bTX, bTY))

        self.image = self.baseImage

    def contains(self, mouse):
        if(self.x < mouse[0] < self.x + self.width):
            if(self.y < mouse[1] < self.y + self.height):
                return True
        return False

    def handleEvents(self, event):
        if(event.type == pg.MOUSEBUTTONDOWN):
            mouse = pg.mouse.get_pos()
            if(self.contains(mouse)):
                self.buttonDown = True
        elif(event.type == pg.MOUSEBUTTONUP):
            mouse = pg.mouse.get_pos()
            if(self.contains(mouse) and self.buttonDown):
                self.callback()
            self.buttonDown = False

    def update(self):
        mouse = pg.mouse.get_pos()
        if(self.contains(mouse)):
            self.image = self.hoverImage
        else:
            self.image = self.baseImage


class Car(pg.sprite.Sprite):

    def __init__(self, screenDimensions):

        super().__init__()

        screenWidth = screenDimensions[0]
        screenHeight = screenDimensions[1]
        self.width = int(screenWidth / 10)
        self.height = self.width
        self.dimensions = (self.width, self.height)
        self.image = pg.image.load("car.png")
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        originX = screenWidth * 0.5 + self.width / 2
        originY = screenHeight * 0.8 - self.height / 2
        self.rectOrigin = (originX, originY)
        self.rect = self.rect.move(self.rectOrigin)
        colOriginX = self.rect.x + self.width * 3 / 16
        colOriginY = self.rect.y + self.height / 16
        colWidth = self.width * 5 / 8
        colHeight = self.height * 15 / 16
        colRect = pg.Rect(colOriginX, colOriginY, colWidth, colHeight)
        self.collisionRect = colRect
        self.speed = [0, 0]
        self.crashed = False

    def handleEvents(self, event):

        if event.type == pg.KEYDOWN:
            if event.key == pg.K_LEFT:
                self.speed[0] = -8
            elif event.key == pg.K_RIGHT:
                self.speed[0] = 8
        elif event.type == pg.KEYUP:
            if event.key == pg.K_LEFT or event.key == pg.K_RIGHT:
                self.speed[0] = 0

    def update(self, screenDimensions):

        self.checkCollision(screenDimensions)
        self.rect = self.rect.move(self.speed)
        self.collisionRect = self.collisionRect.move(self.speed)

    def render(self, surface):

        surface.blit(self.image, self.rect)

    def checkCollision(self, screenDimensions):

        screenWidth = screenDimensions[0]
        if self.speed[0] < 0 and self.collisionRect.left < 0:
                self.speed[0] = 0
        elif self.speed[0] > 0 and self.collisionRect.right > screenWidth:
                self.speed[0] = 0


class Tree(pg.sprite.Sprite):

    def __init__(self, screenDimensions):

        super().__init__()

        screenWidth = screenDimensions[0]
        screenHeight = screenDimensions[1]
        self.width = (int)(screenWidth / 10)
        heightVariation = random.randrange(int(-self.width / 10), int(self.width / 2))
        self.height = self.width + heightVariation
        self.dimensions = (self.width, self.height)
        self.x = random.randrange(0, screenWidth - self.width)
        self.y = random.randrange(-400, -self.height - 20)
        self.speed = [0, random.randrange(4, 6)]
        self.scored = False
        self.image = pg.image.load("tree.png")
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        self.rect = self.rect.move((self.x, self.y))
        self.numColRects = 5
        trunkColX = self.x + self.width / 3
        trunkColY = self.y + self.height * (1 - 1 / self.numColRects)
        trunkColW = self.width / 3
        trunkColH = self.height / self.numColRects
        trunkColRect = pg.Rect(trunkColX, trunkColY, trunkColW, trunkColH)
        self.collisionRects = [trunkColRect]
        for i in range(1, self.numColRects):
            newWidth = self.width * (self.numColRects - i) / self.numColRects
            newHeight = self.height / self.numColRects
            newX = self.x + (self.width - newWidth) / 2
            newY = self.y + (self.numColRects - i - 1) * newHeight
            newRect = pg.Rect(newX, newY, newWidth, newHeight)
            self.collisionRects.append(newRect)

    def update(self):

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

    def render(self, surface):

        surface.blit(self.image, self.rect)


class Menu():

    def __init__(self, screenDimensions, previousScore, highScore):

        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.backgroundColor = (255, 255, 255)
        self.fonts = []
        self.fonts.append(pg.font.Font("freesansbold.ttf", 80))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 50))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 40))
        self.previousScore = previousScore
        self.highScore = highScore
        self.clock = pg.time.Clock()
        self.quit = False
        self.quitA = False
        self.entities = pg.sprite.Group()
        playButton = Button(100, 450, 175, 75, "Play", self.fonts[2], BLACK,
                            GRAY, WHITE, BLACK, self.quitMenu)
        quitButton = Button(525, 450, 175, 75, "Quit", self.fonts[2], BLACK,
                            GRAY, WHITE, BLACK, self.quitAll)
        self.buttons = [playButton, quitButton]
        self.entites = pg.sprite.Group()
        for button in self.buttons:
            self.entities.add(button)

    def handleEvents(self):

        for event in pg.event.get():
            for button in self.buttons:
                button.handleEvents(event)

    def run(self):

        mainText = "Racer"
        previousScoreText = "Score: " + str(self.previousScore)
        highScoreText = "High Score : " + str(self.highScore)
        scoreText = previousScoreText + "  " + highScoreText
        mainX = self.width / 2
        mainY = self.height / 2
        scoreX = self.width / 2
        scoreY = self.height / 4
        mainTBox = Text(mainText, self.fonts[0], BLACK, "c", mainX, mainY)
        scoreTBox = Text(scoreText, self.fonts[2], BLACK, "c", scoreX, scoreY)
        tBoxes = [mainTBox, scoreTBox]
        for tBox in tBoxes:
            self.entities.add(tBox)

        while(not self.quit):
            self.handleEvents()
            screen.fill(self.backgroundColor)
            self.entities.update()
            self.entities.draw(screen)
            self.clock.tick(15)
            pg.display.update()

        return self.quitA

    def quitMenu(self):

        print("quitting Menu")
        self.quit = True

    def quitAll(self):

        print("quitting All")
        self.quit = True
        self.quitA = True


class Game():

    def __init__(self, screenDimensions, FPS):

        self.clock = pg.time.Clock()
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.dimensions = screenDimensions
        self.bgImage = pg.image.load("carBG.png").convert_alpha()
        self.bgImage = pg.transform.scale(self.bgImage, self.dimensions)

        self.bgSpeed = [0, 6]

        self.car = Car(self.dimensions)
        self.numTrees = 2
        self.trees = [Tree(self.dimensions) for i in range(self.numTrees)]

        self.entities = pg.sprite.Group()
        self.entities.add(self.car)
        self.entities.add(self.trees[0])
        self.entities.add(self.trees[1])

        self.fonts = []
        self.colors = []
        self.loadFonts()
        self.loadColors()
        self.score = 0
        self.crashed = False

        self.FPS = FPS
        self.first = True

        scoreText = "Score: " + (str)(self.score)
        scoreFont = self.fonts[0]
        scoreX, scoreY = self.width - 20, 20
        self.scoreTBox = Text(scoreText, scoreFont, BLACK, "r", scoreX, scoreY)
        FPSText = "FPS: " + str(int(self.clock.get_fps()))
        self.FPSTBox = Text(FPSText, self.fonts[2], self.colors[0], "l", 20, 20)
        self.entities.add(self.scoreTBox)
        self.entities.add(self.FPSTBox)

    def handleEvents(self):

        for event in pg.event.get():
            if(event.type == pg.KEYDOWN):
                if event.key == pg.K_ESCAPE:
                    self.gameExit = True
            self.car.handleEvents(event)

    def update(self):

        self.FPSTBox.setText("FPS: " + str(int(self.clock.get_fps())))
        # Update score
        for tree in self.trees:
            if tree.scored is False and tree.rect.y > self.car.rect.bottom:
                self.changeScore(1)
                self.scoreTBox.setText("Score: " + str(self.score))
                tree.scored = True

        self.car.update(self.dimensions)
        for tree in self.trees:
            if tree.rect.y > self.height:
                tree.__init__(self.dimensions)
            for rect in tree.collisionRects:
                # Check Collision of car and trees
                colliding = self.car.collisionRect.colliderect(rect)
                if not self.crashed and colliding:
                    self.crash()
            self.crashed = False
            tree.update()

    def render(self, displayFPS, drawCollisionRects):

        updatedRects = []
        screenRect = pg.Rect(0, 0, self.width, self.height)
        screen.blit(self.bgImage, screenRect)
        self.entities.draw(screen)
        if(drawCollisionRects is True):
            colRectColor = (150, 50, 50)
            pg.draw.rect(screen, colRectColor, self.car.collisionRect)
        if(drawCollisionRects is True):
            for tree in self.trees:
                for rect in tree.collisionRects:
                    pg.draw.rect(screen, (50, 50, 150), rect)

        return updatedRects

    def crash(self):

        self.crashed = True
        crashText = "idiot you crashed"
        crashFont = self.fonts[1]
        cTextX = self.width / 2
        cTextY = self.height / 2
        crashTBox = Text(crashText, crashFont, BLACK, "c", cTextX, cTextY)
        self.entities.add(crashTBox)
        self.entities.draw(screen)
        pg.display.update()
        time.sleep(4)
        self.gameExit = True

    def changeScore(self, amount):

        self.score = self.score + amount
        if(self.score % 3 == 0):
            self.trees.append(Tree(self.dimensions))
            self.entities.add(self.trees[len(self.trees) - 1])

    def loadFonts(self):

        baseFont = pg.font.Font("freesansbold.ttf", 40)
        largeFont = pg.font.Font("freesansbold.ttf", 80)
        verdana = pg.font.SysFont("Verdana", 50)
        self.fonts.append(baseFont)
        self.fonts.append(largeFont)
        self.fonts.append(verdana)

    def loadColors(self):

        self.colors.append(pg.Color("goldenrod"))

    def run(self):

        self.gameExit = False

        self.loadColors()
        self.loadFonts()

        while not self.gameExit:
            self.handleEvents()
            self.update()

            self.render(True, True)

            self.clock.tick(self.FPS)
            # if not self.first:
            #     pg.display.update(updatedRects)
            # else:
            #     pg.display.update()
            #     self.first = False
            pg.display.update()

        return self.score


def main(profiling, FPS):

    previousScore = 0
    highScore = 0
    quit = False

    while(not quit):
        print("Starting Menu...")
        startMenu = Menu(dimensions, previousScore, highScore)
        quit = startMenu.run()
        if(not quit):
            print("Starting Game...")
            game = Game(dimensions, FPS)
            previousScore = game.run()
            if previousScore > highScore:
                highScore = previousScore
            if(profiling):
                quit = True


pg.init()

dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF
screen = pg.display.set_mode(dimensions, displaySettings)
screen.set_alpha(None)
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)

main(False, 40)
# profile.run("main(True, 40)")
