import pygame as pg
from settings import rectContainingTwoRects


# an interactable ui element that calls callback with params when activated
class Interactable(pg.sprite.Sprite):
    def __init__(self, callback, params):
        super().__init__()

        self.activated = False

        self.callback = callback
        self.params = params

    def handleEvents(self, event):
        if self.activated:
            self.activated = False
            self.callback(*self.params)


# a button that is interactable by click with any callback
class Button(Interactable):
    def __init__(self, x, y, w, h, text, font, color, hC, tC, tHC, callback, params):
        super().__init__(callback, params)

        # inits button's rect and coords
        self.x = x
        self.y = y
        self.width = w
        self.height = h
        self.rect = pg.Rect(x, y, w, h)
        # inits button's text and colors
        self.font = font
        self.text = text
        self.color = color
        self.hColor = hC
        self.tColor = tC
        self.tHColor = tHC
        cenX = self.x + self.width / 2
        cenY = self.y + self.height / 2
        self.tBox = Text(self.text, self.font, self.tColor, "c", cenX, cenY)
        self.hTBox = Text(self.text, self.font, self.tHColor, "c", cenX, cenY)
        # button initially not down
        self.buttonDown = False
        self.initImages()
        # button's image initially baseImage
        self.image = self.baseImage

    # initializes the full images of the buttons including color and text
    def initImages(self):
        # inits image to be shown when not hovered
        self.baseImage = pg.Surface((self.width, self.height))
        self.baseImage.fill(self.color)
        bRelTextX = self.tBox.rect.x - self.x
        bRelTextY = self.tBox.rect.y - self.y
        # overlays text of button onto colored rect
        self.baseImage.blit(self.tBox.image, (bRelTextX, bRelTextY))
        # inits image to be shown on hover
        self.hoverImage = pg.Surface((self.width, self.height))
        self.hoverImage.fill(self.hColor)
        hRelTextX = self.hTBox.rect.x - self.x
        hRelTextY = self.hTBox.rect.y - self.y
        # overlays text of button onto colored rect
        self.hoverImage.blit(self.hTBox.image, (hRelTextX, hRelTextY))

    # returns boolean if mouse coords are contained within the buttons bounds
    def contains(self, mouse):
        if self.x < mouse[0] < self.x + self.width:
            if self.y < mouse[1] < self.y + self.height:
                return True
        return False

    # handles the buttons events by calling callback if button pressed
    def handleEvents(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            mouse = pg.mouse.get_pos()
            if self.contains(mouse):
                self.buttonDown = True
        elif event.type == pg.MOUSEBUTTONUP:
            mouse = pg.mouse.get_pos()
            if self.contains(mouse) and self.buttonDown:
                self.callback(*self.params)
            self.buttonDown = False

    def update(self, dt):
        # if the mouse is in the button's bounds, hoverImage is shown
        mouse = pg.mouse.get_pos()
        if self.contains(mouse):
            self.image = self.hoverImage
        else:
            self.image = self.baseImage


class RadioButtonGroup(Interactable):
    def __init__(self, radioButtons, defaultIndex):
        self.radioButtons = radioButtons

        default = self.radioButtons[defaultIndex]
        self.toggled = default
        super().__init__(self.toggle, [])

        self.initButtons()
        self.initRectAndImage()

    def initButtons(self):
        for i in range(0, len(self.radioButtons)):
            if self.radioButtons[i] == self.toggled:
                if not self.radioButtons[i].toggled:
                    self.radioButtons[i].toggle()
            else:
                if self.radioButtons[i].toggled:
                    self.radioButtons[i].toggle()

    def initRectAndImage(self):
        first = True
        rect = pg.Rect(0, 0, 1, 1)
        for button in self.radioButtons:
            if first:
                first = False
                rect = button.rect
            else:
                rect = rectContainingTwoRects(rect, button.rect)
        self.rect = rect
        self.image = pg.Surface((self.rect.width, self.rect.height), pg.SRCALPHA)

    def toggle(self):
        for i in range(0, len(self.radioButtons)):
            if not self.radioButtons[i] == self.toggled:
                if self.radioButtons[i]:
                    self.radioButtons[i].toggle()
            else:
                if not self.radioButtons[i].toggled:
                    self.radioButtons[i].toggle()

    def handleEvents(self, event):
        for i in range(0, len(self.radioButtons)):
            if self.radioButtons[i].handleEvents(event):
                previousToggled = self.toggled
                self.toggled = self.radioButtons[i]
                if self.toggled != previousToggled:
                    self.activated = True
                else:
                    self.radioButtons[i].toggle()
        super().handleEvents(event)

    def update(self, dt):
        for button in self.radioButtons:
            button.update(dt)
            self.image.blit(button.image, (button.rect.x - self.rect.x, button.rect.y - self.rect.y))


class RadioButton(Interactable):
    def __init__(self, x, y, r, labelOffsetX, labelOffsetY, text, font, color, hC, toggleC, tC, tHC, initState, callback, params):
        super().__init__(callback, params)

        # inits button's rect and coords
        self.buttonX = x
        self.buttonY = y
        self.r = r
        self.buttonRect = pg.Rect(self.buttonX - r, self.buttonY - r, r * 2, r * 2)
        # inits button's text and colors
        self.font = font
        self.text = text
        self.color = color
        self.hColor = hC
        self.toggleColor = toggleC
        self.tColor = tC
        self.tHColor = tHC
        textX = self.buttonX + labelOffsetX
        textY = self.buttonY + labelOffsetY
        self.tBox = Text(self.text, self.font, self.tColor, "l", textX, textY)
        self.hTBox = Text(self.text, self.font, self.tHColor, "l", textX, textY)
        # button initially not down
        self.buttonDown = False
        self.toggled = initState
        # inits image's dimensions and rect's position
        self.rect = rectContainingTwoRects(self.buttonRect, self.tBox.rect)
        self.x = self.rect.x
        self.y = self.rect.y
        self.dimensions = (self.rect.width, self.rect.height)
        self.initImages()
        # button's image initially baseImage
        self.image = self.baseImage

    def initImages(self):
        self.baseImage = pg.Surface(self.dimensions, pg.SRCALPHA)
        pg.draw.circle(self.baseImage, self.color, (self.buttonX + self.r - self.x, self.buttonY + self.r - self.y), self.r)
        self.baseImage.blit(self.tBox.image, (self.tBox.rect.x - self.x, self.tBox.rect.y - self.y))
        self.hoverImage = pg.Surface(self.dimensions, pg.SRCALPHA)
        pg.draw.circle(self.hoverImage, self.hColor, (self.buttonX + self.r - self.x, self.buttonY + self.r - self.y), self.r)
        self.hoverImage.blit(self.hTBox.image, (self.hTBox.rect.x - self.x, self.hTBox.rect.y - self.y))
        self.toggleImage = pg.Surface(self.dimensions, pg.SRCALPHA)
        pg.draw.circle(self.toggleImage, self.color, (self.buttonX + self.r - self.x, self.buttonY + self.r - self.y), self.r)
        pg.draw.circle(self.toggleImage, self.toggleColor, (self.buttonX + self.r - self.x, self.buttonY + self.r - self.y), int(self.r * 0.7))
        self.toggleImage.blit(self.tBox.image, (self.tBox.rect.x - self.x, self.tBox.rect.y - self.y))

    def toggle(self):
        if self.toggled:
            self.toggled = False
        else:
            self.toggled = True

    # returns boolean if mouse coords are contained within the buttons bounds
    def contains(self, mouse):
        if self.buttonX < mouse[0] < self.buttonX + self.r * 2:
            if self.buttonY < mouse[1] < self.buttonY + self.r * 2:
                return True
        elif self.tBox.rect.x < mouse[0] < self.tBox.rect.x + self.tBox.rect.width:
            if self.tBox.rect.y < mouse[1] < self.tBox.rect.y + self.tBox.rect.height:
                return True
        return False

    def handleEvents(self, event):
        returnVal = False
        if event.type == pg.MOUSEBUTTONDOWN:
            mouse = pg.mouse.get_pos()
            if self.contains(mouse):
                self.buttonDown = True
        elif event.type == pg.MOUSEBUTTONUP:
            mouse = pg.mouse.get_pos()
            if self.contains(mouse) and self.buttonDown:
                self.callback(*self.params)
                self.toggle()
                returnVal = True
            self.buttonDown = False
        return returnVal

    def update(self, dt):
        if self.toggled:
            self.image = self.toggleImage
        elif self.contains(pg.mouse.get_pos()):
            self.image = self.hoverImage
        else:
            self.image = self.baseImage


# a text box
class Text(pg.sprite.Sprite):
    def __init__(self, text, font, color, align, x, y):
        super().__init__()

        self.font = font
        self.color = color
        self.align = align.lower()
        self.x = x
        self.y = y
        self.setText(text)

    # sets the text of the text box and updates the image and rect of it
    def setText(self, text):
        self.text = text
        self.image = self.font.render(self.text, True, self.color)
        self.rect = self.image.get_rect()
        self.alignRect()

    # aligns the x and y of the text box based on align
    def alignRect(self):
        if self.align == "c" or self.align == "center":
            self.rect.center = ((self.x, self.y))
        elif self.align == "r" or self.align == "right":
            self.rect.topright = ((self.x, self.y))
        else:
            self.rect.topleft = ((self.x, self.y))
