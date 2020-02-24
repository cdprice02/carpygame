import pygame as pg
import player
import settings
import ui
import time
import obstacles
import particle
import state

BLACK = settings.colors.get("BLACK")
GRAY = settings.colors.get("GRAY")


# game play section of the app
class Game(state.State):
    def __init__(self, screenDimensions, FPS, clock):
        super().__init__("game")

        self.clock = clock
        # inits games dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.dimensions = screenDimensions
        bgImagePath = "images/backgrounds/gameBG.png"
        self.bgImage = pg.image.load(bgImagePath).convert_alpha()
        self.bgImage = pg.transform.scale(self.bgImage, self.dimensions)
        # inits bgSpeed to 6 on y
        self.bgSpeed = [0, 6]
        # inits gameplay variables
        self.score = 0
        self.crashed = False
        self.paused = False
        self.FPS = FPS
        self.firstRender = True
        # inits all game entities
        self.player = player.Player(self.dimensions)
        exhaustX = self.player.x + self.player.width / 2
        exhaustY = self.player.y + self.player.height
        exhaustEffector = particle.Effector(self.clock, self.bgImage, exhaustX, exhaustY, self.player.speed, 20, 2, 70, 110, 4, 10, 3, 0, (0, 0, 0, 180), (40, 40, 40, 0))
        fireEffector = particle.Effector(self.clock, self.bgImage, exhaustX, exhaustY, self.player.speed, 10, 1.5, 80, 100, 2, 6, 4, 1, (255, 40, 40, 200), (100, 0, 0, 50))
        self.effectors = [exhaustEffector, fireEffector]
        self.numObstacles = 2
        self.obstacles = []
        for i in range(self.numObstacles):
            randObstacle = obstacles.randomObstacle()
            self.obstacles.append(randObstacle)
        scoreText = "Score: " + (str)(self.score)
        scoreFont = settings.fonts.get("gameS")
        scoreX, scoreY = self.width - 20, 20
        self.scoreTBox = ui.Text(scoreText, scoreFont, BLACK, "r", scoreX,
                                 scoreY)
        FPSText = "FPS: " + str(int(self.clock.get_fps()))
        self.FPSTBox = ui.Text(FPSText, settings.fonts.get("fps"),
                               settings.colors.get("GOLDENROD"), "l", 20, 20)
        # adds all initial entities to entities sprite group
        self.entities = pg.sprite.Group()
        self.entities.add(self.player)
        for obstacle in self.obstacles:
            self.entities.add(obstacle)
        self.entities.add(self.scoreTBox)
        self.entities.add(self.FPSTBox)
        # inits entities to be shown on game pause
        self.pauseEntities = pg.sprite.Group()
        fadedScreenImage = pg.Surface(settings.dimensions)
        fadedScreenImage.fill((255, 255, 255))
        fadedScreenImage.set_alpha(50)
        self.fadedScreen = pg.sprite.Sprite()
        self.fadedScreen.image = fadedScreenImage
        self.fadedScreen.rect = settings.screenRect
        pauseTBox = ui.Text("Paused", settings.fonts.get("gameB"), BLACK, "c",
                            self.width / 2, self.height / 2)
        unpauseTextTBox = ui.Text("To Unpause Press P", settings.fonts.get("gameS"), BLACK,
                                  "c", self.width / 2, self.height * 0.6)
        self.pauseEntities.add(self.fadedScreen)
        self.pauseEntities.add(pauseTBox)
        self.pauseEntities.add(unpauseTextTBox)
        self.pauseEntities.add(self.FPSTBox)
        self.pauseEntities.add(self.scoreTBox)

    def startup(self):
        self.__init__((self.width, self.height), self.FPS, self.clock)

    def cleanup(self):
        self.returnValues = [self.score]

    # handles events for the game
    def handleEvents(self, event):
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
        crashFont = settings.fonts.get("gameB")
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
        for entity in tempGroup:
            tempGroup.remove(entity)
        # exits game loop
        self.toState("menu")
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
        if not self.paused:
            # updates score
            for obstacle in self.obstacles:
                passedPlayer = obstacle.rect.y > self.player.rect.bottom
                if not obstacle.scored and passedPlayer:
                    self.changeScore(1)
                    self.scoreTBox.setText("Score: " + str(self.score))
                    obstacle.scored = True
            # updates all entities
            self.entities.update()
            for effector in self.effectors:
                effector.update()
                effector.setSpeed(self.player.speed)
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
        if self.paused:
            if self.firstRender:
                self.firstRender = False
                self.pauseEntities.draw(settings.screen)
        else:
            if self.firstRender:
                settings.screen.blit(self.bgImage, settings.screenRect)
                self.firstRender = False
            for effector in self.effectors:
                effector.clear(settings.screen, self.bgImage)
            self.pauseEntities.clear(settings.screen, self.bgImage)
            self.entities.clear(settings.screen, self.bgImage)
            for effector in self.effectors:
                effector.draw(settings.screen)
            self.entities.draw(settings.screen)
            # draws collisionRects of all entities if should be drawn
            if drawCollisionRects is True:
                playerColRectColor = (150, 50, 50)
                oColRectColor = (50, 50, 150)
                pg.draw.rect(settings.screen, playerColRectColor,
                             self.player.collisionRect)
                for obstacle in self.obstacles:
                    for rect in obstacle.collisionRects:
                        pg.draw.rect(settings.screen, oColRectColor, rect)
