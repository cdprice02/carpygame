import os
import pygame as pg
import shelve
import cProfile as profile
import settings
import menu
import game

# fixes issue with ALSA lib
os.environ["SDL_AUDIODRIVER"] = "dsp"


# main startup function
def main(profiling, FPS):
    # loads previous data
    shelfFile = shelve.open("save")
    previousScore = shelfFile["previousScore"]
    highScore = shelfFile["highScore"]
    shelfFile.close()
    quit = False

    # main function loop
    while not quit:
        print("Starting Menu...")
        startMenu = menu.Menu(settings.dimensions, previousScore, highScore)
        quit = startMenu.run()
        if not quit:
            print("Starting Game...")
            gameplay = game.Game(settings.dimensions, FPS)
            previousScore = gameplay.run()
            if previousScore > highScore:
                highScore = previousScore
            if profiling:
                quit = True

    # saves data for next game run
    shelfFile = shelve.open("save")
    shelfFile["highScore"] = highScore
    shelfFile["previousScore"] = previousScore
    shelfFile.close()


pg.init()

# color constants
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)

# starts main function loop
main(False, 40)
# starts main function loop for a single profile test
# profile.run("main(True, 40)")
