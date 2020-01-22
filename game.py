import pygame as pg
import player
import settings
import ui
import time
import obstacles
import tkinter as tk

BLACK = (0, 0, 0)


# game play section of the app
class Game():
    def __init__(self, screenDimensions, FPS, root):
        self.root = root
        self.clock = pg.time.Clock()
        # inits games dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.dimensions = screenDimensions
        self.bgImage = pg.image.load("images/gameBG.png").convert_alpha()
        self.bgImage = pg.transform.scale(self.bgImage, self.dimensions)
        # inits bgSpeed to 6 on y
        self.bgSpeed = [0, 6]
        # inits fonts and colors for the game
        self.fonts = []
        self.colors = []
        self.loadFonts()
        self.loadColors()
        # inits gameplay variables
        self.score = 0
        self.crashed = False
        self.FPS = FPS
        self.first = True
        # inits all game entities
        self.player = player.Player(self.dimensions)
        self.numObstacles = 2
        self.obstacles = []
        for i in range(self.numObstacles):
            randObstacle = obstacles.randomObstacle()
            self.obstacles.append(randObstacle)
        scoreText = "Score: " + (str)(self.score)
        scoreFont = self.fonts[0]
        scoreX, scoreY = self.width - 20, 20
        self.scoreTBox = ui.Text(scoreText, scoreFont, BLACK, "r", scoreX,
                                 scoreY)
        FPSText = "FPS: " + str(int(self.clock.get_fps()))
        self.FPSTBox = ui.Text(FPSText, self.fonts[2], self.colors[0], "l", 20,
                               20)
        # adds all initial entities to entities sprite group
        self.entities = pg.sprite.Group()
        self.entities.add(self.player)
        for obstacle in self.obstacles:
            self.entities.add(obstacle)
        self.entities.add(self.scoreTBox)
        self.entities.add(self.FPSTBox)

    def loadFonts(self):
        baseFont = pg.font.Font("freesansbold.ttf", 40)
        largeFont = pg.font.Font("freesansbold.ttf", 80)
        verdana = pg.font.SysFont("Verdana", 50)
        self.fonts.append(baseFont)
        self.fonts.append(largeFont)
        self.fonts.append(verdana)

    def loadColors(self):
        self.colors.append(pg.Color("goldenrod"))

    # handles events for the game
    def handleEvents(self):
        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                # exits game loop if escape key is pressed
                if event.key == pg.K_ESCAPE:
                    self.gameExit = True
            # handles events for all necessary entities
            self.player.handleEvents(event)

    # proceeds to crash situation
    def crash(self):
        self.crashed = True
        # inits crashTBox
        crashText = "You Crashed! D:"
        crashFont = self.fonts[1]
        cTextX = self.width / 2
        cTextY = self.height / 2
        crashTBox = ui.Text(crashText, crashFont, BLACK, "c", cTextX, cTextY)
        # creates tempGroup to only draw crashTBox
        tempGroup = pg.sprite.Group()
        tempGroup.add(crashTBox)
        tempGroup.draw(settings.screen)
        # updates display and delays for 4 seconds
        pg.display.update()
        time.sleep(4)
        # exits game loop
        self.gameExit = True

    # changes game score by integer amount
    def changeScore(self, amount):
        # increments score
        self.score = self.score + amount
        # for every 3 obstacles passed another is added
        if self.score % 3 == 0:
            randObstacle = obstacles.randomObstacle()
            self.obstacles.append(randObstacle)
            self.entities.add(self.obstacles[len(self.obstacles) - 1])

    def update(self):
        # updates FPS text
        self.FPSTBox.setText("FPS: " + str(int(self.clock.get_fps())))
        # updates score
        for obstacle in self.obstacles:
            if obstacle.scored is False and obstacle.rect.y > self.player.rect.bottom:
                self.changeScore(1)
                self.scoreTBox.setText("Score: " + str(self.score))
                obstacle.scored = True
        # updates all entities
        self.player.update(self.dimensions)
        for obstacle in self.obstacles:
            # deletes any obstacles that pass screen and reinitializes them
            if obstacle.rect.y > self.height:
                obstacle.__init__(self.dimensions)
            for rect in obstacle.collisionRects:
                # checks collision of player and obstacles
                colliding = self.player.collisionRect.colliderect(rect)
                if not self.crashed and colliding:
                    self.crash()
            self.crashed = False
            obstacle.update()

    def render(self, displayFPS, drawCollisionRects):
        updatedRects = []
        if self.first:
            screenRect = pg.Rect(0, 0, settings.screen.get_width(),
                                 settings.screen.get_height())
            settings.screen.blit(self.bgImage, screenRect)
            self.first = False
        else:
            self.entities.clear(settings.screen, self.bgImage)
            updatedRects = self.entities.draw(settings.screen)
        # draws collisionRects of all entities if collisions should be drawn
        if drawCollisionRects is True:
            playerColRectColor = (150, 50, 50)
            obstacleColRectColor = (50, 50, 150)
            pg.draw.rect(settings.screen, playerColRectColor,
                         self.player.collisionRect)
            for obstacle in self.obstacles:
                for rect in obstacle.collisionRects:
                    pg.draw.rect(settings.screen, obstacleColRectColor, rect)
        return updatedRects

    # runs main game loop
    def run(self):
        self.gameExit = False

        self.loadColors()
        self.loadFonts()

        while not self.gameExit:
            self.handleEvents()
            self.update()
            self.render(True, False)
            self.clock.tick(self.FPS)
            pg.display.update()

            # update the tkinter root
            try:
                self.root.update()
            except tk.TclError:
                self.gameExit = True  

        # returns the score to the main function loop
        return self.score
