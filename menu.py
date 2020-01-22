import pygame as pg
import ui
import settings
import tkinter as tk

BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)


# main menu section of the app
class Menu():
    def __init__(self, screenDimensions, previousScore, highScore, root):
        self.root = root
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
        self.entities = pg.sprite.RenderUpdates()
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
            settings.screen.blit(self.bgImage, self.bgImage.get_rect())
            self.entities.update()
            self.entities.draw(settings.screen)
            self.clock.tick(30)
            pg.display.update()

            # update the tkinter root
            try:
                self.root.update()
            except tk.TclError:
                self.quit = True

        # returns if the whole app should be closed or continue game loop
        return self.quitA
