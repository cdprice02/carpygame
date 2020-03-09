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
WHITE = settings.colors.get("WHITE")


# game play section of the app
class Game(state.State):
    def __init__(self, clock):
        self.dimensions = settings.dimensions
        bgImagePath = "images/backgrounds/gameBG.png"
        bgImage = pg.image.load(bgImagePath).convert_alpha()
        bgImage = pg.transform.scale(bgImage, self.dimensions)
        super().__init__("game", bgImage, clock)

        # inits gameplay variables
        self.score = 0
        self.crashed = False
        # inits all game entities
        self.player = player.Player(self.dimensions)
        exhaustEffector = particle.Effector(self.clock, self.bg, self.player, self.player.width / 2, self.player.height, 20, 2, 70, 110, 4, 10, 100, 0, (0, 0, 0, 180), (40, 40, 40, 0))
        fireEffector = particle.Effector(self.clock, self.bg, self.player, self.player.width / 2, self.player.height, 10, 1.5, 80, 100, 2, 6, 150, 50, (255, 40, 40, 200), (100, 0, 0, 50))
        self.effectors = [exhaustEffector, fireEffector]
        self.numObstacles = 2
        self.obstacles = []
        for i in range(self.numObstacles):
            randObstacle = obstacles.randomObstacle()
            self.obstacles.append(randObstacle)
        self.scoreTBox = ui.Text("Score: " + (str)(self.score),
                                 settings.fonts.get("gameS"), BLACK, "r",
                                 self.width - 20, 20)
        # adds all initial entities to entities sprite group
        self.entities.add(self.player)
        for obstacle in self.obstacles:
            self.entities.add(obstacle)
        self.entities.add(self.scoreTBox)
        # inits entities to be shown on game pause
        self.pauseBG = pg.Surface(settings.dimensions)
        self.pauseBG.fill(WHITE)
        self.pauseBG.set_alpha(50)
        pauseTBox = ui.Text("Paused", settings.fonts.get("gameB"), BLACK, "c",
                            self.width / 2, self.height / 2)
        unpauseTextTBox = ui.Text("To Unpause Press P", settings.fonts.get("gameS"), BLACK,
                                  "c", self.width / 2, self.height * 0.6)
        # self.baseBG.blit(pg.Surface(self.pauseBG, (0, 0)))
        self.pauseEntities.add(pauseTBox)
        self.pauseEntities.add(unpauseTextTBox)
        self.pauseEntities.add(self.scoreTBox)
        pauseButton = ui.Button(self.width / 2 - 50, 0, 100, 50, "Pause",
                                settings.fonts.get("gameXS"), GRAY, BLACK,
                                WHITE, GRAY, self.pause, [])
        self.interactables.add(pauseButton)
        self.pauseInteractables.add(pauseButton)

    def startup(self):
        self.__init__(self.clock)
        # TODO: make a reset function for game

    def cleanup(self):
        settings.score = self.score

    # handles events for the game
    def handleEvents(self, event):
        super().handleEvents(event)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_p:
                self.pause()
        # handles events for all necessary entities
        self.player.handleEvents(event)

    def pause(self):
        bg = pg.Surface(self.dimensions)
        bg.blit(self.baseBG, (0, 0))
        if not self.paused:
            self.render(bg)
            bg.blit(self.pauseBG, (0, 0))
        self.bg = bg
        super().pause()

    # proceeds to crash situation
    def crash(self):
        self.crashed = True
        crashTBox = ui.Text("You Crashed! D:", settings.fonts.get("gameB"),
                            BLACK, "c", self.width / 2, self.height / 2)
        # creates tempGroup to only draw crashTBox
        bg = pg.Surface(self.dimensions)
        bg.blit(self.baseBG, (0, 0))
        self.render(bg)
        bg.blit(self.pauseBG, (0, 0))
        self.bg = bg
        settings.screen.blit(self.bg, (0, 0))
        tempGroup = pg.sprite.Group()
        tempGroup.add(crashTBox)
        tempGroup.draw(settings.screen)
        # updates display and delays for 4 seconds
        pg.display.update()
        time.sleep(4)
        # exits game loop
        self.toState("menu")

    # changes game score by integer amount
    def changeScore(self, amount):
        # increments score
        self.score = self.score + amount
        # for every 3 obstacles passed another is added
        if self.score % 3 == 0:
            self.obstacles.append(obstacles.randomObstacle())
            self.entities.add(self.obstacles[len(self.obstacles) - 1])

    def update(self, dt):
        super().update(dt)
        if not self.paused:
            # updates score
            for obstacle in self.obstacles:
                passedPlayer = obstacle.rect.y > self.player.rect.bottom
                if not obstacle.scored and passedPlayer:
                    self.changeScore(1)
                    self.scoreTBox.setText("Score: " + str(self.score))
                    obstacle.scored = True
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
                obstacle.update(dt)

    def render(self, surface):
        super().render(surface)
        # draws collisionRects of all entities if should be drawn
        if not self.paused and settings.getOptionValue("drawCollisionRects"):
            pg.draw.rect(surface, (150, 50, 50),
                         self.player.collisionRect)
            for obstacle in self.obstacles:
                for rect in obstacle.collisionRects:
                    pg.draw.rect(surface, (50, 50, 150), rect)
