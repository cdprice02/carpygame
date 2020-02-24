import pygame as pg
pg.font.init()


# inits screen and appropriate settings
dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF | pg.SRCALPHA
screen = pg.display.set_mode(dimensions, displaySettings)
screenRect = pg.Rect(0, 0, dimensions[0], dimensions[1])

colors = {
    "BLACK": (0, 0, 0),
    "GRAY": (40, 40, 40),
    "WHITE": (255, 255, 255),
    "GOLDENROD": pg.Color("goldenrod")
}

fonts = {
    "menuB": pg.font.Font("freesansbold.ttf", 80),
    "menuM": pg.font.Font("freesansbold.ttf", 50),
    "menuS": pg.font.Font("freesansbold.ttf", 40),
    "fps": pg.font.SysFont("Verdana", 50),
    "gameB": pg.font.Font("freesansbold.ttf", 80),
    "gameS": pg.font.Font("freesansbold.ttf", 40)
}

FPS = 40


def replaceColor(image, color, repColor):
    arr = pg.PixelArray(image)
    arr.replace(color, repColor)
    image = arr.surface
    del arr
    return image
