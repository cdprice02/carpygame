import pygame as pg
import shelve
import settings
from ui import Text


class State():
    def __init__(self, name, baseBGImage, clock):
        self.done = False
        self.next = None
        self.quit = False
        self.previous = None

        self.width = self.dimensions[0]
        self.height = self.dimensions[1]

        self.baseBG = baseBGImage
        self.pauseBG = baseBGImage
        self.bg = self.baseBG
        self.name = name
        self.clock = clock

        self.paused = False
        self.firstRender = True

        self.interactables = pg.sprite.Group()
        self.pauseInteractables = pg.sprite.Group()
        self.effectors = pg.sprite.Group()
        self.entities = pg.sprite.Group()
        self.pauseEntities = pg.sprite.Group()

    def toState(self, next):
        self.next = next
        self.done = True

    def startup(self):
        print("startup " + self.name)

    def cleanup(self):
        print("cleanup " + self.name)

    def pause(self):
        if self.paused:
            print(self.name + " unpaused")
            self.paused = False
        else:
            print(self.name + " paused")
            self.paused = True
        self.firstRender = True

    def handleEvents(self, event):
        if self.paused:
            for interactable in self.pauseInteractables:
                interactable.handleEvents(event)
        else:
            for interactable in self.interactables:
                interactable.handleEvents(event)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                self.done = True

    def update(self, dt):
        if self.paused:
            self.pauseInteractables.update(dt)
            self.pauseEntities.update(dt)
        else:
            self.interactables.update(dt)
            self.entities.update(dt)
            if settings.getOptionValue("drawParticles"):
                for effector in self.effectors:
                    effector.update(dt)

    def render(self, surface):
        if self.paused:
            if self.firstRender:
                self.firstRender = False
                surface.blit(self.bg, (0, 0))
            self.pauseInteractables.clear(surface, self.bg)
            self.pauseEntities.clear(surface, self.bg)
            self.pauseInteractables.draw(surface)
            self.pauseEntities.draw(surface)
        else:
            if self.firstRender:
                self.firstRender = False
                surface.blit(self.bg, (0, 0))
            for effector in self.effectors:
                effector.clear(surface, self.bg)
            self.interactables.clear(surface, self.bg)
            self.entities.clear(surface, self.bg)
            if settings.getOptionValue("drawParticles"):
                for effector in self.effectors:
                    effector.draw(surface)
            self.interactables.draw(surface)
            self.entities.draw(surface)


class Control():
    def __init__(self):
        self.clock = pg.time.Clock()
        self.done = False
        self.stateDict = {}
        self.flipped = False
        FPSText = "FPS: " + str(int(self.clock.get_fps()))
        self.FPSTBox = Text(FPSText, settings.fonts.get("FPS"),
                            settings.colors.get("GOLDENROD"), "l", 20, 20)
        self.FPSEntity = pg.sprite.Group()
        self.FPSEntity.add(self.FPSTBox)
        self.dt = 0

    def startup(self):
        # loads previous data
        shelfFile = shelve.open("save")
        self.previousScore = shelfFile["previousScore"]
        self.highScore = shelfFile["highScore"]
        settings.previousScore = self.previousScore
        shelfFile.close()

    def cleanup(self):
        # saves data for next game run
        shelfFile = shelve.open("save")
        shelfFile["highScore"] = self.highScore
        shelfFile["previousScore"] = self.previousScore
        shelfFile.close()

    def setupStates(self, stateDict, initState):
        self.stateDict = stateDict
        self.stateName = initState
        self.state = self.stateDict[self.stateName]

    def flipState(self):
        self.state.done = False
        previous = self.state
        self.stateName = self.state.next
        self.state.cleanup()
        self.previousScore = settings.score
        if self.previousScore > self.highScore:
            self.highScore = self.previousScore
        self.state = self.stateDict[self.stateName]
        self.state.startup()
        self.state.previous = previous
        self.flipped = True

    def handleEvents(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.done = True
            self.state.handleEvents(event)

    def update(self, dt):
        if self.state.quit:
            self.done = True
        elif self.state.done:
            if self.state.next is None:
                self.done = True
            else:
                self.flipState()
        if not self.state.paused:
            self.state.update(dt)
        if settings.getOptionValue("displayFPS"):
            self.FPSTBox.setText("FPS: " + str(int(self.clock.get_fps())))

    def render(self):
        self.FPSEntity.clear(settings.screen, self.state.bg)
        self.state.render(settings.screen)
        if settings.getOptionValue("displayFPS"):
            self.FPSEntity.draw(settings.screen)

    def mainLoop(self):
        self.handleEvents()
        self.update(self.dt)
        self.render()
        self.dt = self.clock.tick(settings.getOptionValue("FPS")) / 1000
        pg.display.update()
