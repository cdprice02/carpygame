import pygame as pg
import settings
import ui
import state


BLACK = settings.colors.get("BLACK")
GRAY = settings.colors.get("GRAY")
WHITE = settings.colors.get("WHITE")


class OptionMenu(state.State):
    def __init__(self, clock):
        self.dimensions = settings.dimensions
        bgImage = pg.Surface(self.dimensions)
        bgImage.fill(WHITE)
        super().__init__("options", bgImage, clock)

        returnButton = ui.Button(300, 500, 200, 75, "Return",
                                 settings.fonts.get("menuS"), BLACK, GRAY,
                                 WHITE, BLACK, self.toState, ["menu"])
        FPS40Button = ui.RadioButton(100, 100, 12, 40, -6, "40 FPS", settings.fonts.get("menuS"), BLACK, GRAY, WHITE, BLACK, GRAY, False, settings.setOptionValue, ["FPS", 0])
        FPS60Button = ui.RadioButton(100, 200, 12, 40, -6, "60 FPS", settings.fonts.get("menuS"), BLACK, GRAY, WHITE, BLACK, GRAY, False, settings.setOptionValue, ["FPS", 1])
        FPSButtonGroup = ui.RadioButtonGroup([FPS40Button, FPS60Button], settings.optionValsIndex["FPS"])
        displayFPSToggle = ui.RadioButton(400, 100, 12, 40, -6, "Display FPS", settings.fonts.get("menuS"), BLACK, GRAY, WHITE, BLACK, GRAY, settings.getOptionValue("displayFPS"), settings.toggleOptionValue, ["displayFPS"])
        drawGameCollidersToggle = ui.RadioButton(400, 200, 12, 40, -6, "Draw Game Colliders", settings.fonts.get("menuS"), BLACK, GRAY, WHITE, BLACK, GRAY, settings.getOptionValue("drawCollisionRects"), settings.toggleOptionValue, ["drawCollisionRects"])
        drawParticlesToggle = ui.RadioButton(400, 300, 12, 40, -6, "Draw Particles", settings.fonts.get("menuS"), BLACK, GRAY, WHITE, BLACK, GRAY, settings.getOptionValue("drawParticles"), settings.toggleOptionValue, ["drawParticles"])
        interactables = [returnButton, FPSButtonGroup, displayFPSToggle, drawGameCollidersToggle, drawParticlesToggle]
        for i in interactables:
            self.interactables.add(i)
