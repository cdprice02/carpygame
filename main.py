import os
import pygame as pg
import cProfile as profile
import game
import menu
import options
import state

# fixes issue with ALSA lib
os.environ["SDL_AUDIODRIVER"] = "dsp"


# main startup function
def main():
    app = state.Control()
    app.startup()
    app.setupStates(getStateDict(app), "menu")

    while not app.done:
        app.mainLoop()
        if app.flipped:
            app.flipped = False
            app.setupStates(getStateDict(app), app.stateName)

    app.cleanup()


def getStateDict(app):
    return {
        "menu": menu.Menu(app.previousScore, app.highScore, app.clock),
        "game": game.Game(app.clock),
        "options": options.OptionMenu(app.clock)
    }


pg.init()

# starts main function loop
main()
# starts main function loop for a single profile test
# profile.run("main()")
