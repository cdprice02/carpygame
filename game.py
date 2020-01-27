import pygame as pg
import player
import settings
import ui
import time
import obstacles

BLACK = settings.colors.get("BLACK")


# game play section of the app
class Game():
    def __init__(self, screenDimensions, FPS):
        self.clock = pg.time.Clock()
        # inits games dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.dimensions = screenDimensions
        self.bgImage = pg.image.load("images/backgrounds/gameBG.png").convert_alpha()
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
        self.paused = False
        self.FPS = FPS
        self.firstRender = True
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
        # inits entities to be shown on game pause
        self.pauseEntities = pg.sprite.Group()
        fadedScreenImage = pg.Surface((settings.screen.get_width(), settings.screen.get_height()))
        fadedScreenImage.fill((255, 255, 255))
        fadedScreenImage.set_alpha(50)
        self.fadedScreen = pg.sprite.Sprite()
        self.fadedScreen.image = fadedScreenImage
        self.fadedScreen.rect = settings.screenRect
        pauseTBox = ui.Text("Paused", self.fonts[1], BLACK, "c", self.width / 2, self.height / 2)
        unpauseTextTBox = ui.Text("To Unpause Press P", self.fonts[0], BLACK, "c", self.width / 2, self.height * 0.6)
        self.pauseEntities.add(self.fadedScreen)
        self.pauseEntities.add(pauseTBox)
        self.pauseEntities.add(unpauseTextTBox)
        self.pauseEntities.add(self.FPSTBox)
        self.pauseEntities.add(self.scoreTBox)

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
                elif event.key == pg.K_p:
                    self.pause()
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
        tempGroup.add(self.fadedScreen)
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

    # pauses the Game
    def pause(self):
        if self.paused:
            self.paused = False
            self.firstRender = True
        else:
            self.paused = True
            self.firstRender = True

    def update(self):
        # updates FPS text
        self.FPSTBox.setText("FPS: " + str(int(self.clock.get_fps())))
        if not self.paused:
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
        if self.paused:
            if self.firstRender:
                self.firstRender = False
                updatedRects = self.pauseEntities.draw(settings.screen)
        else:
            if self.firstRender:
                settings.screen.blit(self.bgImage, settings.screenRect)
                self.firstRender = False
            self.pauseEntities.clear(settings.screen, self.bgImage)
            self.entities.clear(settings.screen, self.bgImage)
            updatedRects = self.entities.draw(settings.screen)
            # draws collisionRects of all entities if should be drawn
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
            if not self.paused:
                self.update()
            self.render(True, False)
            self.clock.tick(self.FPS)
            pg.display.update()

        # returns the score to the main function loop
        return self.score
