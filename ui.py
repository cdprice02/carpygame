import pygame as pg


# a button that is interactable by click with any callback
class Button(pg.sprite.Sprite):
    def __init__(self, x, y, w, h, text, font, color, hC, tC, tHC, callback, params):
        super().__init__()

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
        # inits button's callback method to be called on click
        self.callback = callback
        self.params = params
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

    def update(self):
        # if the mouse is in the button's bounds, hoverImage is shown
        mouse = pg.mouse.get_pos()
        if self.contains(mouse):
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
