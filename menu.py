import pygame as pg
import ui
import settings
import state

BLACK = settings.colors.get("BLACK")
GRAY = settings.colors.get("GRAY")
WHITE = settings.colors.get("WHITE")


# main menu section of the app
class Menu(state.State):
    def __init__(self, screenDimensions, previousScore, highScore, clock):
        super().__init__("menu")

        # inits menu's dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.bgImage = pg.Surface(screenDimensions)
        self.bgImage.fill(WHITE)
        # inits scores
        self.previousScore = previousScore
        self.highScore = highScore
        self.clock = clock
        # inits firstRender
        self.firstRender = True
        # inits all entities for the menu
        self.entities = pg.sprite.Group()
        self.effectors = []
        playButton = ui.Button(100, 450, 175, 75, "Play", settings.fonts.get("menuS"), BLACK,
                               GRAY, WHITE, BLACK, self.toState, ["game"])
        quitButton = ui.Button(525, 450, 175, 75, "Quit", settings.fonts.get("menuS"), BLACK,
                               GRAY, WHITE, BLACK, self.toState, [None])
        mainText = "Racer"
        previousScoreText = "Score: " + str(self.previousScore)
        highScoreText = "High Score : " + str(self.highScore)
        scoreText = previousScoreText + "  " + highScoreText
        mainX = self.width / 2
        mainY = self.height / 2
        scoreX = self.width / 2
        scoreY = self.height / 4
        mainTBox = ui.Text(mainText, settings.fonts.get("menuB"), BLACK, "c", mainX, mainY)
        scoreTBox = ui.Text(scoreText, settings.fonts.get("menuS"), BLACK, "c", scoreX, scoreY)
        # stores all created buttons in self.buttons for event handling
        self.buttons = [playButton, quitButton]
        for button in self.buttons:
            self.entities.add(button)
        # stores all created text boxes for updating
        self.tBoxes = [mainTBox, scoreTBox]
        for tBox in self.tBoxes:
            self.entities.add(tBox)

    def startup(self):
        self.firstRender = True
        self.tBoxes[1].setText("Score: " + str(self.previousScore) + "  " + "High Score : " + str(self.highScore))

    def cleanup(self):
        self.returnValues = [0]

    # handles menu's events
    def handleEvents(self, event):
        # handles events for every button in the menu
        for button in self.buttons:
            button.handleEvents(event)

    def render(self):
        for effector in self.effectors:
            effector.clear(settings.screen, self.bgImage)
        self.entities.clear(settings.screen, self.bgImage)
        if self.firstRender:
            self.firstRender = False
            settings.screen.blit(self.bgImage, (0, 0))
        self.entities.draw(settings.screen)
        for effector in self.effectors:
            effector.draw(settings.screen)

    def update(self):
        self.entities.update()
        for effector in self.effectors:
            effector.update()
