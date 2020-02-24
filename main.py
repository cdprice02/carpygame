import os
import pygame as pg
import cProfile as profile
import game
import menu
import settings
import state

# fixes issue with ALSA lib
os.environ["SDL_AUDIODRIVER"] = "dsp"


# main startup function
def main(profiling, FPS):

    appSettings = {
        "dimensions": settings.dimensions,
        "fps": settings.FPS
    }
    app = state.Control(**appSettings)
    app.startup()
    stateDict = getStateDict(app)
    app.setupStates(stateDict, "menu")

    while not app.done:
        app.mainLoop()
        if app.flipped:
            # print("prevScore: " + str(app.previousScore) + "   highScore: " + str(app.highScore))
            app.flipped = False
            stateDict = getStateDict(app)
            app.setupStates(stateDict, app.stateName)

    app.cleanup()

    # main function loop
    # while not quit:
    #     print("Starting Menu...")
    #     startMenu = menu.Menu(settings.dimensions, previousScore, highScore)
    #     quit = startMenu.run()
    #     if not quit:
    #         print("Starting Game...")
    #         gameplay = game.Game(settings.dimensions, FPS)
    #         previousScore = gameplay.run()
    #         if previousScore > highScore:
    #             highScore = previousScore
    #         if profiling:
    #             quit = True


def getStateDict(app):
    stateDict = {
        "menu": menu.Menu(settings.dimensions, app.previousScore, app.highScore, app.clock),
        "game": game.Game(settings.dimensions, settings.FPS, app.clock)
    }
    return stateDict


pg.init()

# starts main function loop
main(False, settings.FPS)
# starts main function loop for a single profile test
# profile.run("main(True, settings.FPS)")
