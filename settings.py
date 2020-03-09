import pygame as pg
pg.font.init()


# inits screen and appropriate settings
dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF | pg.SRCALPHA
screen = pg.display.set_mode(dimensions, displaySettings)
screenRect = pg.Rect(0, 0, dimensions[0], dimensions[1])

optionVals = {
    "FPS": [40, 60],
    "displayFPS": [True, False],
    "drawCollisionRects": [True, False],
    "drawParticles": [True, False]
}

optionValsIndex = {
    "FPS": 0,
    "displayFPS": 0,
    "drawCollisionRects": 1,
    "drawParticles": 0
}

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
    "FPS": pg.font.SysFont("Verdana", 50),
    "gameB": pg.font.Font("freesansbold.ttf", 80),
    "gameS": pg.font.Font("freesansbold.ttf", 40),
    "gameXS": pg.font.Font("freesansbold.ttf", 30)
}

score = 0


def toggleOptionValue(option):
    if getOptionValue(option):
        setOptionValue(option, 1)
    else:
        setOptionValue(option, 0)


def setOptionValue(option, valueIndex):
    optionValsIndex[option] = valueIndex


def getOptionValue(option):
    return optionVals[option][optionValsIndex[option]]


def replaceColor(image, color, repColor):
    arr = pg.PixelArray(image)
    arr.replace(color, repColor)
    image = arr.surface
    del arr
    return image


def rectContainingTwoRects(rectA, rectB):
    if rectA.x < rectB.x:
        x = rectA.x
        if rectA.x + rectA.width >= rectB.x + rectB.width:
            w = rectA.width
        elif rectA.x + rectA.width < rectB.x:
            w = rectB.x - rectA.x + rectB.width
        else:
            w = rectB.width - (rectB.x - rectA.x) + rectB.width
    else:
        x = rectB.x
        if rectB.x + rectB.width >= rectA.x + rectA.width:
            w = rectB.width
        if rectB.x + rectB.width < rectA.x:
            w = rectA.x - rectB.x + rectA.width
        else:
            w = rectA.width - (rectA.x - rectB.x) + rectA.width
    if rectA.y < rectB.y:
        y = rectA.y
        if rectA.y + rectA.height >= rectB.y + rectB.height:
            h = rectA.height
        elif rectA.y + rectA.height < rectB.y:
            h = rectB.y - rectA.y + rectB.height
        else:
            h = rectB.height - (rectB.y - rectA.y) + rectB.height
    else:
        y = rectB.y
        if rectB.y + rectB.height >= rectA.y + rectA.height:
            h = rectB.height
        elif rectB.y + rectB.height < rectA.y:
            h = rectA.y - rectB.y + rectA.height
        else:
            h = rectA.height - (rectA.y - rectB.y) + rectA.height

    return pg.Rect(x, y, w, h)
