import pygame as pg


# inits screen and appropriate settings
dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF
global screen
screen = pg.display.set_mode(dimensions, displaySettings)
screen.set_alpha(None)
