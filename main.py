import pygame as pg
import time
import random
import shelve
import cProfile as profile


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


# a button that is interactable by click with any callback
class Button(pg.sprite.Sprite):
    def __init__(self, x, y, w, h, text, font, color, hC, tC, tHC, callback):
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
        if(self.x < mouse[0] < self.x + self.width):
            if(self.y < mouse[1] < self.y + self.height):
                return True
        return False

    # handles the buttons events by calling callback if button pressed
    def handleEvents(self, event):
        if(event.type == pg.MOUSEBUTTONDOWN):
            mouse = pg.mouse.get_pos()
            if(self.contains(mouse)):
                self.buttonDown = True
        elif(event.type == pg.MOUSEBUTTONUP):
            mouse = pg.mouse.get_pos()
            if(self.contains(mouse) and self.buttonDown):
                self.callback()
            self.buttonDown = False

    def update(self):
        # if the mouse is in the button's bounds, hoverImage is shown
        mouse = pg.mouse.get_pos()
        if(self.contains(mouse)):
            self.image = self.hoverImage
        else:
            self.image = self.baseImage


# a car that the user is able to control
class Car(pg.sprite.Sprite):
    def __init__(self, screenDimensions):
        super().__init__()

        # defines dimensions based on screen dimensions
        screenWidth = screenDimensions[0]
        screenHeight = screenDimensions[1]
        self.width = int(screenWidth / 10)
        self.height = self.width
        self.dimensions = (self.width, self.height)
        # inits image and rect of the car
        self.image = pg.image.load("images/car.png")
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        # origin at center on x and 80% on y
        originX = screenWidth * 0.5 + self.width / 2
        originY = screenHeight * 0.8 - self.height / 2
        self.rectOrigin = (originX, originY)
        self.rect.center = self.rectOrigin
        # inits collisionRect with correct dimensions
        colOriginX = self.rect.x + self.width * 3 / 16
        colOriginY = self.rect.y + self.height / 16
        colWidth = self.width * 5 / 8
        colHeight = self.height * 15 / 16
        colRect = pg.Rect(colOriginX, colOriginY, colWidth, colHeight)
        self.collisionRect = colRect
        # initial speed of zero
        self.speed = [0, 0]
        # initially not crashed
        self.crashed = False

    # checks if the car has collided with the edge and if so updates speed
    def checkCollisionWithEdge(self, screenDimensions):
        screenWidth = screenDimensions[0]
        # car colliding with left side of screen
        if self.speed[0] < 0 and self.collisionRect.left < 0:
                self.speed[0] = 0
        # car colliding with right side of screen
        elif self.speed[0] > 0 and self.collisionRect.right > screenWidth:
                self.speed[0] = 0

    # handles the cars events
    def handleEvents(self, event):
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_LEFT:
                # car now going left
                self.speed[0] = -8
            elif event.key == pg.K_RIGHT:
                # car now going right
                self.speed[0] = 8
        elif event.type == pg.KEYUP:
            if event.key == pg.K_LEFT or event.key == pg.K_RIGHT:
                # car stopped
                self.speed[0] = 0

    def update(self, screenDimensions):
        self.checkCollisionWithEdge(screenDimensions)
        # moves the car's rect and collisionRect
        self.rect = self.rect.move(self.speed)
        self.collisionRect = self.collisionRect.move(self.speed)


# a tree that serves as an obstacle
class Tree(pg.sprite.Sprite):
    def __init__(self, screenDimensions):
        super().__init__()

        # sets width based on screen width and height variably based on width
        screenWidth = screenDimensions[0]
        self.width = (int)(screenWidth / 10)
        heightVariation = random.randrange(int(-self.width / 10), int(self.width / 2))
        self.height = self.width + heightVariation
        self.dimensions = (self.width, self.height)
        # sets tree's coords randomly above screen
        self.x = random.randrange(0, screenWidth - self.width)
        self.y = random.randrange(-400, -self.height - 20)
        # sets initial speed randomly
        self.speed = [0, random.randrange(4, 6)]
        # defines if the tree has been scored by the scoring system
        self.scored = False
        # inits image and rect of the tree
        self.image = pg.image.load("images/tree.png")
        self.image = pg.transform.scale(self.image, self.dimensions)
        self.rect = self.image.get_rect()
        self.rect = self.rect.move((self.x, self.y))
        self.numColRects = 7
        self.initColRects()

    # inits the collisionRects of the tree
    def initColRects(self):
        # inits trunkColRect and adds it to collisionRects array
        trunkColW = self.width / 3
        trunkColH = self.height / self.numColRects
        trunkColX = self.x + trunkColW
        trunkColY = self.y + self.height * (1 - 1 / self.numColRects)
        trunkColRect = pg.Rect(trunkColX, trunkColY, trunkColW, trunkColH)
        self.collisionRects = [trunkColRect]
        # inits rest of collisionRects with a triangular shape
        for i in range(1, self.numColRects):
            newWidth = self.width * (self.numColRects - i) / self.numColRects
            newHeight = self.height / self.numColRects
            newX = self.x + (self.width - newWidth) / 2
            newY = self.y + (self.numColRects - i - 1) * newHeight
            newRect = pg.Rect(newX, newY, newWidth, newHeight)
            self.collisionRects.append(newRect)

    def update(self):
        # moves the tree's rect and collisionRects and updates tree's coords
        self.rect = self.rect.move(self.speed)
        self.x = self.x + self.speed[0]
        self.y = self.y + self.speed[1]
        trunkColX = self.x + self.width / 3
        trunkColY = self.y + self.height * (1 - 1 / self.numColRects)
        trunkColW = self.width / 3
        trunkColH = self.height / self.numColRects
        trunkColRect = pg.Rect(trunkColX, trunkColY, trunkColW, trunkColH)
        self.collisionRects[0] = trunkColRect
        for i in range(1, self.numColRects):
            newWidth = self.collisionRects[i].width
            newHeight = self.collisionRects[i].height
            newX = self.x + (self.width - newWidth) / 2
            newY = newY = self.y + (self.numColRects - i - 1) * newHeight
            newRect = pg.Rect(newX, newY, newWidth, newHeight)
            self.collisionRects[i] = newRect


# main menu section of the app
class Menu():
    def __init__(self, screenDimensions, previousScore, highScore):
        # inits menu's dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.bgImage = pg.Surface(screenDimensions)
        self.bgImage.fill(WHITE)
        self.initFonts()
        # inits scores
        self.previousScore = previousScore
        self.highScore = highScore
        self.clock = pg.time.Clock()
        # inits quit function
        self.quit = False
        self.quitA = False
        # inits all entities for the menu
        self.entities = pg.sprite.Group()
        playButton = Button(100, 450, 175, 75, "Play", self.fonts[2], BLACK,
                            GRAY, WHITE, BLACK, self.quitMenu)
        quitButton = Button(525, 450, 175, 75, "Quit", self.fonts[2], BLACK,
                            GRAY, WHITE, BLACK, self.quitAll)
        mainText = "Racer"
        previousScoreText = "Score: " + str(self.previousScore)
        highScoreText = "High Score : " + str(self.highScore)
        scoreText = previousScoreText + "  " + highScoreText
        mainX = self.width / 2
        mainY = self.height / 2
        scoreX = self.width / 2
        scoreY = self.height / 4
        mainTBox = Text(mainText, self.fonts[0], BLACK, "c", mainX, mainY)
        scoreTBox = Text(scoreText, self.fonts[2], BLACK, "c", scoreX, scoreY)
        # stores all created buttons in self.buttons for event handling
        self.buttons = [playButton, quitButton]
        for button in self.buttons:
            self.entities.add(button)
        # stores all created text boxes for updating
        self.tBoxes = [mainTBox, scoreTBox]
        for tBox in self.tBoxes:
            self.entities.add(tBox)

    # initializes menu's necessary fonts
    def initFonts(self):
        self.fonts = []
        self.fonts.append(pg.font.Font("freesansbold.ttf", 80))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 50))
        self.fonts.append(pg.font.Font("freesansbold.ttf", 40))

    # quits the menu and continues the game loop
    def quitMenu(self):
        print("quitting Menu")
        self.quit = True

    # quits the whole app
    def quitAll(self):
        print("quitting All")
        self.quit = True
        self.quitA = True

    # handles menu's events
    def handleEvents(self):
        for event in pg.event.get():
            # handles events for every button in the menu
            for button in self.buttons:
                button.handleEvents(event)

    # starts main menu loop
    def run(self):
        # main menu loop
        while(not self.quit):
            self.handleEvents()
            screen.blit(self.bgImage, self.bgImage.get_rect())
            self.entities.update()
            self.entities.draw(screen)
            self.clock.tick(30)
            pg.display.update()

        # returns if the whole app should be closed or continue game loop
        return self.quitA


# game play section of the app
class Game():
    def __init__(self, screenDimensions, FPS):
        self.clock = pg.time.Clock()
        # inits games dimensions and bgImage
        self.width = screenDimensions[0]
        self.height = screenDimensions[1]
        self.dimensions = screenDimensions
        self.bgImage = pg.image.load("images/carBG.png").convert_alpha()
        self.bgImage = pg.transform.scale(self.bgImage, self.dimensions)
        # inits bgSpeed to 6 on y
        self.bgSpeed = [0, 6]
        # inits fonts and colors for the game
        self.fonts = []
        self.colors = []
        self.loadFonts()
        self.loadColors()
        # inits gameplay variables
        self.score = 0
        self.crashed = False
        self.FPS = FPS
        self.first = True
        # inits all game entities
        self.car = Car(self.dimensions)
        self.numTrees = 2
        self.trees = [Tree(self.dimensions) for i in range(self.numTrees)]
        scoreText = "Score: " + (str)(self.score)
        scoreFont = self.fonts[0]
        scoreX, scoreY = self.width - 20, 20
        self.scoreTBox = Text(scoreText, scoreFont, BLACK, "r", scoreX, scoreY)
        FPSText = "FPS: " + str(int(self.clock.get_fps()))
        self.FPSTBox = Text(FPSText, self.fonts[2], self.colors[0], "l", 20, 20)
        # adds all initial entities to entities sprite group
        self.entities = pg.sprite.Group()
        self.entities.add(self.car)
        self.entities.add(self.trees[0])
        self.entities.add(self.trees[1])
        self.entities.add(self.scoreTBox)
        self.entities.add(self.FPSTBox)

    # handles events for the game
    def handleEvents(self):
        for event in pg.event.get():
            if(event.type == pg.KEYDOWN):
                # exits game loop if escape key is pressed
                if event.key == pg.K_ESCAPE:
                    self.gameExit = True
            # handles events for all necessary entities
            self.car.handleEvents(event)

    def update(self):
        # updates FPS text
        self.FPSTBox.setText("FPS: " + str(int(self.clock.get_fps())))
        # updates score
        for tree in self.trees:
            if tree.scored is False and tree.rect.y > self.car.rect.bottom:
                self.changeScore(1)
                self.scoreTBox.setText("Score: " + str(self.score))
                tree.scored = True
        # updates all entities
        self.car.update(self.dimensions)
        for tree in self.trees:
            # deletes any trees that pass screen and reinitializes them
            if tree.rect.y > self.height:
                tree.__init__(self.dimensions)
            for rect in tree.collisionRects:
                # checks collision of car and trees
                colliding = self.car.collisionRect.colliderect(rect)
                if not self.crashed and colliding:
                    self.crash()
            self.crashed = False
            tree.update()

    def render(self, displayFPS, drawCollisionRects):
        updatedRects = []
        screenRect = pg.Rect(0, 0, self.width, self.height)
        screen.blit(self.bgImage, screenRect)
        self.entities.draw(screen)
        # draws collisionRects of all entities if collisions should be drawn
        if(drawCollisionRects is True):
            carColRectColor = (150, 50, 50)
            treeColRectColor = (50, 50, 150)
            pg.draw.rect(screen, carColRectColor, self.car.collisionRect)
            for tree in self.trees:
                for rect in tree.collisionRects:
                    pg.draw.rect(screen, treeColRectColor, rect)
        return updatedRects

    # proceeds to crash situation
    def crash(self):
        self.crashed = True
        # inits crashTBox
        crashText = "You Crashed! D:"
        crashFont = self.fonts[1]
        cTextX = self.width / 2
        cTextY = self.height / 2
        crashTBox = Text(crashText, crashFont, BLACK, "c", cTextX, cTextY)
        # creates tempGroup to only draw crashTBox
        tempGroup = pg.sprite.Group()
        tempGroup.add(crashTBox)
        tempGroup.draw(screen)
        # updates display and delays for 4 seconds
        pg.display.update()
        time.sleep(4)
        # exits game loop
        self.gameExit = True

    # changes game score by integer amount
    def changeScore(self, amount):
        # increments score
        self.score = self.score + amount
        # for every 3 trees passed another is added
        if(self.score % 3 == 0):
            self.trees.append(Tree(self.dimensions))
            self.entities.add(self.trees[len(self.trees) - 1])

    def loadFonts(self):
        baseFont = pg.font.Font("freesansbold.ttf", 40)
        largeFont = pg.font.Font("freesansbold.ttf", 80)
        verdana = pg.font.SysFont("Verdana", 50)
        self.fonts.append(baseFont)
        self.fonts.append(largeFont)
        self.fonts.append(verdana)

    def loadColors(self):
        self.colors.append(pg.Color("goldenrod"))

    # runs main game loop
    def run(self):
        self.gameExit = False

        self.loadColors()
        self.loadFonts()

        while not self.gameExit:
            self.handleEvents()
            self.update()
            self.render(True, False)
            self.clock.tick(self.FPS)
            # if not self.first:
            #     pg.display.update(updatedRects)
            # else:
            #     pg.display.update()
            #     self.first = False
            pg.display.update()

        return self.score


# main startup function
def main(profiling, FPS):
    # loads previous data
    shelfFile = shelve.open("save")
    previousScore = shelfFile["previousScore"]
    highScore = shelfFile["highScore"]
    shelfFile.close()
    quit = False

    # main function loop
    while(not quit):
        print("Starting Menu...")
        startMenu = Menu(dimensions, previousScore, highScore)
        quit = startMenu.run()
        if(not quit):
            print("Starting Game...")
            game = Game(dimensions, FPS)
            previousScore = game.run()
            if previousScore > highScore:
                highScore = previousScore
            if(profiling):
                quit = True

    # saves data for next game run
    shelfFile = shelve.open("save")
    shelfFile["highScore"] = highScore
    shelfFile["previousScore"] = previousScore
    shelfFile.close()


pg.init()

# inits screen and appropriate settings
dimensions = (800, 600)
displaySettings = pg.DOUBLEBUF
screen = pg.display.set_mode(dimensions, displaySettings)
screen.set_alpha(None)
# color constants
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)

# starts main function loop
main(False, 40)
# starts main function loop for a single profile test
# profile.run("main(True, 40)")
