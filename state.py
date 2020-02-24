import pygame as pg
import shelve
import settings as s


class State():
    def __init__(self, name):
        self.done = False
        self.next = None
        self.quit = False
        self.previous = None
        self.paused = False
        self.name = name
        self.firstRender = True
        self.returnValues = []

    def toState(self, next):
        self.next = next
        self.done = True

    def startup(self):
        print("startup " + self.name)

    def cleanup(self):
        self.returnValues = []
        print("cleanup " + self.name)

    def pause(self):
        if self.paused:
            print(self.name + " unpaused")
            self.paused = False
            self.firstRender = True
        else:
            print(self.name + " paused")
            self.paused = True
            self.firstRender = True

    def handleEvents(self, event):
        print("handle " + self.name + "'s events")
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                self.done = True

    def update(self):
        print("update " + self.name)
        print(self.quit)

    def render(self):
        print("render " + self.name)


class Control():
    def __init__(self, **settings):
        self.settings = settings
        self.__dict__.update(settings)
        self.clock = pg.time.Clock()
        self.done = False
        self.previousStateName = None
        self.prevStateValues = []
        self.stateDict = {}
        self.flipped = False

    def startup(self):
        # loads previous data
        shelfFile = shelve.open("save")
        self.previousScore = shelfFile["previousScore"]
        self.highScore = shelfFile["highScore"]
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
        self.previousStateName = self.stateName
        self.stateName = self.state.next
        self.state.cleanup()
        self.previousScore = self.state.returnValues[0]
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

    def update(self):
        if self.state.quit:
            self.done = True
        elif self.state.done:
            if self.state.next is None:
                self.done = True
            else:
                self.flipState()
        if not self.state.paused:
            self.state.update()

    def render(self):
        if self.stateName == "game":
            self.state.render(True, False)
        else:
            self.state.render()

    def mainLoop(self):
        self.handleEvents()
        self.update()
        self.render()
        self.clock.tick(self.settings["fps"])
        pg.display.update()
