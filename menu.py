import pygame as pg
import ui
import settings
import state

BLACK = settings.colors.get("BLACK")
GRAY = settings.colors.get("GRAY")
WHITE = settings.colors.get("WHITE")


# main menu section of the app
class Menu(state.State):
    def __init__(self, previousScore, highScore, clock):
        self.dimensions = settings.dimensions
        bgImage = pg.Surface(self.dimensions)
        bgImage.fill(WHITE)
        super().__init__("menu", bgImage, clock)

        # inits scores
        self.previousScore = previousScore
        self.highScore = highScore
        # inits all entities for the menu
        playButton = ui.Button(100, 400, 200, 75, "Play",
                               settings.fonts.get("menuS"), BLACK, GRAY, WHITE,
                               BLACK, self.toState, ["game"])
        quitButton = ui.Button(500, 400, 200, 75, "Quit",
                               settings.fonts.get("menuS"), BLACK, GRAY, WHITE,
                               BLACK, self.toState, [None])
        optionsButton = ui.Button(300, 500, 200, 75, "Options",
                                  settings.fonts.get("menuS"), BLACK, GRAY,
                                  WHITE, BLACK, self.toState, ["options"])
        mainTBox = ui.Text("Racer", settings.fonts.get("menuB"), BLACK, "c",
                           self.width / 2, self.height / 2)
        scoreTBox = ui.Text("Score: " + str(self.previousScore) + "  " +
                            "High Score : " + str(self.highScore),
                            settings.fonts.get("menuS"), BLACK, "c",
                            self.width / 2, self.height / 4)
        # stores all created buttons in self.buttons for event handling
        interactables = [playButton, optionsButton, quitButton]
        for i in interactables:
            self.interactables.add(i)
        # stores all created text boxes for updating
        self.tBoxes = [mainTBox, scoreTBox]
        for tBox in self.tBoxes:
            self.entities.add(tBox)

    def startup(self):
        self.tBoxes[1].setText("Score: " + str(self.previousScore) + "  " + "High Score : " + str(self.highScore))
