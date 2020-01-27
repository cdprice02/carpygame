import pygame as pg
import random
import math
import settings

BLACK = settings.colors["BLACK"]


class ParticleEffector(pg.sprite.Sprite):
    def __init__(self, clock, bgImage, x, y, speed, frequency, lifetime, minTheta, maxTheta, radiusSpawn, radiusParticle, initSpeed, finalSpeed, initColor, finalColor, initAlpha, finalAlpha):
        super().__init__()

        self.clock = clock
        self.bgImage = bgImage
        self.transparentImage = pg.Surface(settings.dimensions, pg.SRCALPHA)

        self.x = x
        self.y = y
        self.speed = speed
        self.frequency = frequency
        self.particleLifetime = lifetime
        self.minTheta = minTheta
        self.maxTheta = maxTheta
        self.radius = radiusSpawn
        self.particleRadius = radiusParticle
        self.initSpeed = initSpeed
        self.finalSpeed = finalSpeed
        self.initColor = initColor
        self.finalColor = finalColor
        self.initAlpha = initAlpha
        self.finalAlpha = finalAlpha

        self.particles = pg.sprite.Group()
        self.delta = 0

        self.image = self.bgImage
        self.rect = settings.screenRect

        self.addNewParticle()

    def randomPositionInRadius(self):
        randPosX = int(random.randrange(-self.radius, self.radius))
        maxY = int(pow(pow(self.radius, 2) - pow(randPosX, 2), 0.5))
        if(maxY == 0):
            randPosY = 0
        else:
            randPosY = int(random.randrange(-maxY, maxY))
        randPosX = randPosX + self.x
        randPosY = randPosY + self.y
        return randPosX, randPosY

    def addNewParticle(self):
        randPosX, randPosY = self.randomPositionInRadius()
        theta = random.uniform(self.minTheta, self.maxTheta)
        self.particles.add(Particle(randPosX, randPosY, theta, self.particleLifetime, self.particleRadius, self.initSpeed, self.finalSpeed, self.initColor, self.finalColor, self.initAlpha, self.finalAlpha))

    def setSpeed(self, speed):
        self.speed = speed

    def update(self):
        self.rect = self.rect.move(self.speed)
        newDelta = self.clock.get_time() / 1000
        self.delta = self.delta + newDelta
        self.particles.update(newDelta)
        for particle in self.particles:
            kill = particle.shouldKill(newDelta)
            if kill:
                self.particles.remove(particle)
        if self.delta > (1 / self.frequency):
            self.delta = 0
            self.addNewParticle()
        self.particles.clear(self.image, self.bgImage)
        self.image = self.transparentImage
        self.particles.draw(self.image)


class Particle(pg.sprite.Sprite):
    def __init__(self, x, y, theta, lifetime, radius, initSpeed, finalSpeed, initColor, finalColor, initAlpha, finalAlpha):
        super().__init__()

        self.initLifetime = lifetime
        self.initSpeed = initSpeed
        self.finalSpeed = finalSpeed
        self.initColor = initColor
        self.finalColor = finalColor
        self.initAlpha = initAlpha
        self.finalAlpha = finalAlpha

        self.x = x
        self.y = y
        self.theta = theta
        self.color = initColor
        self.speed = [int(self.initSpeed * math.cos(self.theta)), int(self.initSpeed * math.sin(self.theta))]
        self.alpha = self.initAlpha
        self.lifetime = lifetime
        self.radius = radius

        self.acceleration = (finalSpeed - initSpeed) / lifetime
        self.colorChange = [(finalColor[0] - initColor[0]) / lifetime, (finalColor[1] - initColor[1]) / lifetime, (finalColor[2] - initColor[2]) / lifetime]
        self.alphaChange = (finalAlpha - initAlpha) / lifetime

        self.circleImage = pg.image.load("images/circle.png")
        self.initImage()
        self.rect = pg.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def initImage(self):
        tempImage = self.circleImage
        invColor = (255 - self.color[0], 255 - self.color[1], 255 - self.color[2])
        self.image = pg.Surface(tempImage.get_size(), depth=32)

        tempImage = settings.replaceColor(tempImage, BLACK, self.color)

        key = invColor
        self.image.fill(key)
        self.image.set_colorkey(key)
        self.image.blit(tempImage, (0, 0))
        self.image = pg.transform.scale(self.image, (self.radius * 2, self.radius * 2))
        self.image.set_alpha(self.alpha)

    # returns whether or not to kill particle
    def shouldKill(self, delta):
        if(self.lifetime < 0):
            return True
        return False

    def update(self, delta):
        self.lifetime = self.lifetime - delta

        self.x = self.x + self.speed[0]
        self.y = self.y + self.speed[1]
        self.rect = self.rect.move(self.speed)

        totalDeltaTime = self.initLifetime - self.lifetime

        # updates speed of particle
        self.speed[0] = (self.initSpeed + self.acceleration * totalDeltaTime) * math.cos(self.theta)
        self.speed[1] = (self.initSpeed + self.acceleration * totalDeltaTime) * math.sin(self.theta)

        # updates color to new color
        colorRChange = int(totalDeltaTime * self.colorChange[0])
        colorGChange = int(totalDeltaTime * self.colorChange[1])
        colorBChange = int(totalDeltaTime * self.colorChange[2])

        newR = self.initColor[0] + colorRChange
        newG = self.initColor[1] + colorGChange
        newB = self.initColor[2] + colorBChange
        newColor = (newR, newG, newB)

        self.color = newColor

        # updates alpha value
        self.alpha = self.initAlpha + self.alphaChange * totalDeltaTime

        # updates image with new color and alpha
        self.initImage()
