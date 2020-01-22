import os
import tkinter as tk
import traceback
import platform
import pygame as pg
import shelve
import cProfile as profile
import settings
import menu
import game

# fixes issue with ALSA lib
os.environ["SDL_AUDIODRIVER"] = "dsp"


# main startup function
def main(profiling, FPS, root):
    embed = tk.Frame(root, width=800, height=600)
    embed.pack(side=tk.TOP)
    
    # some SDL magic (don't know how and why this works tbh)
    os.environ['SDL_WINDOWID'] = str(embed.winfo_id())
    if platform.system == "Windows":
        os.environ['SDL_VIDEODRIVER'] = 'windib'

    # loads previous data
    shelfFile = shelve.open("save")
    previousScore = 5 # shelfFile["previousScore"]
    highScore = 102 # shelfFile["highScore"]
    shelfFile.close()
    quit = False

    # main function loop
    while not quit:
        print("Starting Menu...")
        startMenu = menu.Menu(settings.dimensions, previousScore, highScore, root)
        quit = startMenu.run()
        if not quit:
            print("Starting Game...")
            gameplay = game.Game(settings.dimensions, FPS, root)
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

try:
    # initialise the root widget
    root = tk.Tk()
    root.geometry('800x660')
    main(False, 40, root)
except Exception:
    traceback.print_exc()
    pg.quit()

# starts main function loop
# main(False, 40, root)
# starts main function loop for a single profile test
# profile.run("main(True, 40)")
