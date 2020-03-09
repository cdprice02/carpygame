import pygame as pg
import random
import math
import settings

BLACK = settings.colors["BLACK"]


# NOT WORKING
# group of effectors
class EffectorGroup(pg.sprite.Sprite):
    def __init__(self, bgImage, effectors):
        super().__init__()

        self.bgImage = bgImage
        self.effectors = effectors
        self.initImageAndRect()

    def initImageAndRect(self):
        xMin = settings.dimensions[0]
        xMax = 0
        yMin = settings.dimensions[1]
        yMax = 0
        for effector in self.effectors:
            rect = self.getEffectorRect(effector)
            if rect.x < xMin:
                xMin = rect.x
            if rect.x + rect.width > xMax:
                xMax = rect.x + rect.width
            if rect.y < yMin:
                yMin = rect.y
            if rect.y + rect.height > yMax:
                yMax = rect.y + rect.height
        self.x = xMin
        self.y = yMin
        self.dimensions = (xMax - xMin, yMax - yMin)
        # print("Final Rect: " + str(self.x) + " " + str(self.y) + " " + str(self.dimensions))
        self.image = pg.Surface(self.dimensions, pg.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y
        self.speed = [0, 0]

    def getEffectorRect(self, effector):
        # MAKE IMAGE DIMENSIONS DEPENDENT ON PARAMETERS FOR BETTER PERFORMANCE
        r = effector.pLifetime * settings.FPS * (effector.iSpeed + effector.pAcceleration * effector.pLifetime / 2)
        # minX
        if effector.minTheta % (2 * math.pi) < math.pi and effector.maxTheta % (2 * math.pi) > math.pi:
            minX = effector.x - r
        elif math.cos(effector.minTheta) < math.cos(effector.maxTheta):
            minX = effector.x + r * math.cos(effector.minTheta)
        else:
            minX = effector.x + r * math.cos(effector.maxTheta)
        # maxX
        if effector.minTheta % (2 * math.pi) < 0 and effector.maxTheta % (2 * math.pi) > 0:
            maxX = effector.x + r
        elif math.cos(effector.minTheta) > math.cos(effector.maxTheta):
            maxX = effector.x + r * math.cos(effector.minTheta)
        else:
            maxX = effector.x + r * math.cos(effector.maxTheta)
        if effector.x < minX:
            minX = effector.x
        if effector.x > maxX:
            maxX = effector.x
        # rounding x
        minX = minX - minX % 1
        maxX = maxX + (1 - maxX % 1)
        # minY
        if effector.minTheta % (2 * math.pi) < (math.pi * 3 / 2) and effector.maxTheta % (2 * math.pi) > (math.pi * 3 / 2):
            minY = effector.y - r
        elif math.sin(effector.minTheta) < math.sin(effector.maxTheta):
            minY = effector.y + r * math.sin(effector.minTheta)
        else:
            minY = effector.y + r * math.sin(effector.maxTheta)
        # maxY
        if (effector.minTheta % (2 * math.pi)) < (math.pi / 2) and effector.maxTheta % (2 * math.pi) > (math.pi / 2):
            maxY = effector.y + r
        elif math.sin(effector.minTheta) > math.sin(effector.maxTheta):
            maxY = effector.y + r * math.sin(effector.minTheta)
        else:
            maxY = effector.y + r * math.sin(effector.maxTheta)
        if effector.y < minY:
            minY = effector.y
        if effector.y > maxY:
            maxY = effector.y
        # rounding y
        minY = minY - minY % 1
        maxY = maxY + (1 - maxY % 1)
        imageW = maxX - minX
        imageH = maxY - minY
        # account for radius overlap
        minX = minX - effector.pRadius
        minY = minY - effector.pRadius
        dimensions = (imageW + 2 * effector.pRadius, imageH + 2 * effector.pRadius)
        rect = pg.Rect((minX, minY), dimensions)
        return rect

    def setSpeed(self, speed):
        self.speed = speed
        for effector in self.effectors:
            effector.setSpeed(speed)

    def update(self, dt):
        self.rect = self.rect.move(self.speed[0] * dt, self.speed[1] * dt)
        for i in range(len(self.effectors)):
            # self.effectors[i].bgImage = blackImage
            self.effectors[i].update(dt)
            self.effectors[i].draw(self.image)


# produces particles at specific frequency and parameters
class Effector(pg.sprite.Group):
    def __init__(self, clock, bgImage, obj, offX, offY, frequency, lifetime,
                 minTheta, maxTheta, spawnRadius, pRadius, iSpeed, fSpeed,
                 iColor, fColor):
        super().__init__()

        # init game and image constants needed
        self.clock = clock
        self.bgImage = bgImage
        self.delta = 0
        # init position and speed of the effector
        self.obj = obj
        self.offX = offX
        self.offY = offY
        self.x = obj.x + offX
        self.y = obj.y + offY
        self.dimensions = settings.dimensions
        self.speed = obj.speed
        self.frequency = frequency
        # save initial and final values for necessary particle parameters
        self.pLifetime = lifetime
        self.minTheta = minTheta * math.pi / 180
        self.maxTheta = maxTheta * math.pi / 180
        self.radius = spawnRadius
        self.pRadius = pRadius
        self.iSpeed = iSpeed
        self.fSpeed = fSpeed
        self.iColor = iColor
        self.fColor = fColor
        self.pAcceleration = (fSpeed - iSpeed) / lifetime
        # adds a particle initially
        self.addNewParticle()

    # returns x and y that is contained in the spawn radius around x and y
    def randomPositionInRadius(self):
        # random x on diameter of circle
        randPosX = int(random.randrange(-self.radius, self.radius))
        # calculates maximum y with semicircle equation
        maxY = int(pow(pow(self.radius, 2) - pow(randPosX, 2), 0.5))
        if(maxY == 0):
            randPosY = 0
        else:
            randPosY = int(random.randrange(-maxY, maxY))
        # sets random position with respect to position of effector
        randPosX = randPosX + self.x
        randPosY = randPosY + self.y
        return randPosX, randPosY

    # adds a new particle to the effector's particles group
    def addNewParticle(self):
        # gets random position for the new particle
        randPosX, randPosY = self.randomPositionInRadius()
        # gets random angle to send the particle
        theta = random.uniform(self.minTheta, self.maxTheta)
        # inits new particle
        newParticle = Particle(self.clock, randPosX, randPosY, theta,
                               self.pLifetime, self.pRadius, self.iSpeed,
                               self.fSpeed, self.iColor, self.fColor)
        self.add(newParticle)

    # sets speed of the effector
    def setSpeed(self, speed):
        self.speed = speed

    def update(self, dt):
        self.speed = self.obj.speed
        self.x = self.x + self.speed[0] * dt
        self.y = self.y + self.speed[1] * dt
        # gets change in time of the effector's life
        newDelta = dt
        self.delta = self.delta + newDelta
        # updates the particles
        for particle in self:
            super().update(dt)
        # removes particles if lifetime of them is expired
        for particle in self:
            kill = particle.shouldKill()
            if kill:
                self.remove(particle)
                del particle
        # adds another particle at frequency
        if self.delta > (1 / self.frequency):
            self.delta = 0
            self.addNewParticle()


# particle that can be drawn with varying colors and speeds
class Particle(pg.sprite.Sprite):
    def __init__(self, clock, x, y, theta, lifetime, radius, iSpeed, fSpeed, iColor,
                 fColor):
        super().__init__()

        # inits game constants needed
        self.clock = clock
        self.delta = 0
        # inits particle's position, dimensions, and speed/direction
        self.x = x
        self.y = y
        self.radius = radius
        self.width = radius * 2
        self.height = radius * 2
        self.theta = theta
        self.iSpeed = iSpeed
        xSpeed = int(self.iSpeed * math.cos(self.theta))
        ySpeed = int(self.iSpeed * math.sin(self.theta))
        self.speed = [xSpeed, ySpeed]
        # inits particle's colors
        self.iColor = iColor
        self.color = iColor
        self.pColor = BLACK
        # inits lifetimes of the particle
        self.iLifetime = lifetime
        self.lifetime = lifetime
        # inits variation speeds for particle's variables
        self.acceleration = (fSpeed - iSpeed) / lifetime
        rChange = (fColor[0] - iColor[0]) / lifetime
        gChange = (fColor[1] - iColor[1]) / lifetime
        bChange = (fColor[2] - iColor[2]) / lifetime
        aChange = (fColor[3] - iColor[3]) / lifetime
        self.colorChange = [rChange, gChange, bChange, aChange]
        # inits image and rect of the particle
        self.image = pg.image.load("images/circle.png")
        self.initImage()
        rectLeft = self.x - self.radius
        rectTop = self.y - self.radius
        self.rect = pg.Rect(rectLeft, rectTop, self.width, self.height)

    # inits image of the particle with its color
    def initImage(self):
        self.image = settings.replaceColor(self.image, self.pColor, self.color)
        self.pColor = self.color
        self.image = pg.transform.scale(self.image, (self.width, self.height))

    # returns whether or not to kill particle based on its lifetime
    def shouldKill(self):
        if(self.lifetime < 0):
            return True
        return False

    def update(self, dt):
        # updates particle's lifetime
        self.delta = self.delta + dt
        self.lifetime = self.lifetime - dt
        # updates particle's location
        self.x = self.x + self.speed[0] * dt
        self.y = self.y + self.speed[1] * dt
        self.rect = self.rect.move(self.speed[0] * dt, self.speed[1] * dt)
        # updates speed of particle
        self.speed[0] = (self.iSpeed + self.acceleration * self.delta) * math.cos(self.theta)
        self.speed[1] = (self.iSpeed + self.acceleration * self.delta) * math.sin(self.theta)
        # updates color to new color
        newR = self.iColor[0] + int(self.delta * self.colorChange[0])
        newG = self.iColor[1] + int(self.delta * self.colorChange[1])
        newB = self.iColor[2] + int(self.delta * self.colorChange[2])
        newA = self.iColor[3] + int(self.delta * self.colorChange[3])
        # bounds color to allowed rgba values
        if newR < 0:
            newR = 0
        elif newR > 255:
            newR = 255
        if newG < 0:
            newG = 0
        elif newG > 255:
            newG = 255
        if newB < 0:
            newB = 0
        elif newB > 255:
            newB = 255
        if newA < 0:
            newA = 0
        elif newA > 255:
            newA = 255
        self.color = (newR, newG, newB, newA)
        # updates image with new color
        self.initImage()
