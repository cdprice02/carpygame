import pygame as pg
import ui
import settings
import math
import particle

BLACK = settings.colors.get("BLACK")
GRAY = settings.colors.get("GRAY")
WHITE = settings.colors.get("WHITE")


# main menu section of the app
class Menu():
    def __init__(self, screenDimensions, previousScore, highScore):
        # inits menu's dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.bgImage = pg.Surface(screenDimensions)
        self.bgImage.fill(WHITE)
        self.initFonts()
        # inits scores
        self.previousScore = previousScore
        self.highScore = highScore
        self.clock = pg.time.Clock()
        # inits quit function
        self.quit = False
        self.quitA = False
        # inits all entities for the menu
        self.entities = pg.sprite.Group()
        self.particleEffector = particle.ParticleEffector(self.clock, self.bgImage, 200, 200, [2, 0], 60, 1, math.pi / 3, math.pi * 2 / 3, 8, 10, 10, 0, (255, 0, 0), GRAY, 127, 0)
        self.entities.add(self.particleEffector)
        playButton = ui.Button(100, 450, 175, 75, "Play", self.fonts[2], BLACK,
                               GRAY, WHITE, BLACK, self.quitMenu)
        quitButton = ui.Button(525, 450, 175, 75, "Quit", self.fonts[2], BLACK,
                               GRAY, WHITE, BLACK, self.quitAll)
        mainText = "Racer"
        previousScoreText = "Score: " + str(self.previousScore)
        highScoreText = "High Score : " + str(self.highScore)
        scoreText = previousScoreText + "  " + highScoreText
        mainX = self.width / 2
        mainY = self.height / 2
        scoreX = self.width / 2
        scoreY = self.height / 4
        mainTBox = ui.Text(mainText, self.fonts[0], BLACK, "c", mainX, mainY)
        scoreTBox = ui.Text(scoreText, self.fonts[2], BLACK, "c", scoreX, scoreY)
        # stores all created buttons in self.buttons for event handling
        self.buttons = [playButton, quitButton]
        for button in self.buttons:
            self.entities.add(button)
        # stores all created text boxes for updating
        self.tBoxes = [mainTBox, scoreTBox]
        for tBox in self.tBoxes:
            self.entities.add(tBox)

    # initializes menu's necessary fonts
    def initFonts(self):
        self.fonts = []
        self.fonts.append(pg.font.Font("freesansbold.ttf", 80))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 50))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 40))

    # quits the menu and continues the game loop
    def quitMenu(self):
        print("quitting Menu")
        self.quit = True

    # quits the whole app
    def quitAll(self):
        print("quitting All")
        self.quit = True
        self.quitA = True

    # handles menu's events
    def handleEvents(self):
        for event in pg.event.get():
            # handles events for every button in the menu
            for button in self.buttons:
                button.handleEvents(event)

    # starts main menu loop
    def run(self):
        # main menu loop
        while not self.quit:
            self.handleEvents()
            self.entities.update()
            self.entities.clear(settings.screen, self.bgImage)
            self.entities.draw(settings.screen)
            self.clock.tick(30)
            pg.display.update()

        # returns if the whole app should be closed or continue game loop
        return self.quitA
