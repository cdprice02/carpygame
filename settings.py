import pygame as pg


# inits screen and appropriate settings
dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF | pg.SRCALPHA
screen = pg.display.set_mode(dimensions, displaySettings)
screenRect = pg.Rect(0, 0, dimensions[0], dimensions[1])

colors = {
    "BLACK": (0, 0, 0),
    "GRAY": (40, 40, 40),
    "WHITE": (255, 255, 255)
}

FPS = 40


def replaceColor(image, color, repColor):
    arr = pg.PixelArray(image)
    arr.replace(color, repColor)
    image = arr.surface
    del arr
    return image
