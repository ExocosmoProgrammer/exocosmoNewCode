import math
import random
import copy
import pygame

from plainSprites import plainSprite
from variables import (width, height, GAMESPEED, environmentObjectsPerBiome, IMAGES, plainSpritesPerBiome,
                       randomDamagingTrapsPerBiome, notRespawningEnvironmentObjectsPerBiome, cells,
                       environmentObjectLayoutsPerBiome)
from foe import foe
from definitions import skip, percentChance, greater, lesser, getYBoundaryFromPlace, getYBoundary
from environmentObject import environmentObject
from rects import rect
from passiveCritter import passiveCritter
from damagingTrap import damagingTrap


class room:
    def __init__(self, coordinate, biome, **extra):
        self.foes = []
        self.coordinate = list(coordinate)
        self.biome = biome
        self.doors = []
        self.mapMarker = f'mapImage{random.randint(1, 6)}.png'
        self.enemyBullets = []
        self.droppedItems = []
        self.damagingTraps = []
        self.waves = []
        self.teleporters = []
        self.locks = True
        self.wave = -1
        self.leftXBoundary = 0
        self.rightXBoundary = width
        # If self.difficulty is -1, enemies can spawn here randomly.
        self.difficulty = -1
        roomActions = {('desert', -3): self.actAsDesertCaveDepthThreeRoom}
        self.environmentObjects = []
        self.temporaryAnimations = []
        self.isSafe = 0
        self.cells = cells.copy()
        self.plainSprites = []
        self.yBoundaries = 0
        self.bottomYBoundary = height
        self.cleared = 1
        self.addsResources = True
        self.passiveCritters = []
        self.respawnsFoes = False
        self.usuallyLocks = False
        self.disconnected = False
        self.oxygenLoss = 0
        self.roomThatCanBeManuallyTeleportedTo = None
        self.environmentObjectsUponRespawn = None
        self.isBossRoom = False
        self.constantDamage = 0
        self.resetsBulletsOnRespawn = False
        self.resetsDamagingTrapsOnRespawn = False
        self.damageMarkers = []
        self.oneTimeEntranceEffect = None

        # The next four attributes determine the horizontal or vertical range that the player's center must be in for
        # the player to exit in each direction.
        self.playerXRangeToGoUp = [0, width]
        self.playerXRangeToGoDown = [0, width]
        self.playerXRangeToGoLeft = [0, height]
        self.playerXRangeToGoRight = [0, height]

        # Each key in specialRects should be a rect object. Each value in specialRects should be a function. For each
        # key, if the player collides with the key, then the corresponding value should be called.
        self.specialRects = {}

        match biome:
            case 'desert':
                match coordinate[2]:
                    case 0:
                        self.background = 'earlyMorningOvergroundDesertBackground.bmp'
                        self.standardRoomMaxDifficulty = 0
                        self.maxResources = 0

                    case -1:
                        self.calmSong = 'desertCaveCalm.mp3'
                        self.locks = False
                        self.combatSong = 'desertCaveCombatLayer1.mp3'

                        if coordinate == [0, 6, -1]:
                            self.yBoundaries = height * 543 / 900
                            self.leftXBoundary = width * 37 / 128
                            self.rightXBoundary = width * 749 / 1024
                            self.difficulty = -2
                            self.standardRoomMaxDifficulty = 0
                            self.maxResources = 0
                            self.environmentObjects = []
                            self.plainSprites = []
                            self.damagingTraps = []
                            self.addsResources = 0

                        else:
                            self.background = 'desertCaveTopLayerNew.bmp'
                            self.yBoundaries = height * 125 / 900
                            self.standardRoomMaxDifficulty = random.choice([1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6])
                            self.foeDifficulties = {'desertCaveJellyfish': (1, 33), 'desertCaveLargeFly': (1, 33),
                                                    'desertCaveSpider': (5, 50), 'desertCaveMoth': (3, 50)}

                    case -2:
                        self.background = 'temporaryDesertCave.bmp'
                        self.yBoundaries = 0
                        self.standardRoomMaxDifficulty = random.randint(7, 8)
                        self.foeDifficulties = {'desertCaveSummoner': (4, 25)}
                        self.calmSong = 'desertCaveCalm.mp3'
                        self.combatSong = 'desertCaveCombatLayer1.mp3'

                    case -3:
                        self.background = 'temporaryBottomDesertCave.bmp'
                        self.yBoundaries = 0
                        self.standardRoomMaxDifficulty = 20
                        self.foeDifficulties = {'antlionLarva': (1, 50), 'desertCaveSummoner': (4, 25)}
                        self.spawnCooldown = 100
                        self.calmSong = 'desertCaveCalm.mp3'
                        self.combatSong = 'desertCaveCombatLayer1.mp3'

                # TODO Remove this line.
                self.calmSong = self.combatSong = 'Unknown3V6.mp3'

            case 'ship':
                self.yBoundaries = 84 * height / 900
                self.difficulty = 0
                self.standardRoomMaxDifficulty = 0
                self.maxResources = 0
                self.respawnsFoes = True
                self.usuallyLocks = True
                self.background = 'shipBackgroundWithDoor.bmp'
                self.calmSong = self.combatSong = 'Crashed.mp3'
                self.playerXRangeToGoUp = self.playerXRangeToGoDown = [width * 55 / 112, width * 61 / 112]

            case 'gauntlet':
                self.yBoundaries = 9 * height / 82
                self.difficulty = 0
                self.standardRoomMaxDifficulty = 0
                self.maxResources = 0
                self.respawnsFoes = True
                self.locks = False
                self.usuallyLocks = False
                self.background = 'gauntletBackground.bmp'
                self.calmSong = self.combatSong = 'Crashed.mp3'
                self.constantDamage = 0.1
                self.resetsDamagingTrapsOnRespawn = True

            case 'desertCaveForest':
                self.difficulty = -2
                self.standardRoomMaxDifficulty = 0
                self.maxResources = 0
                self.background = 'desertCaveForest.bmp'
                self.yBoundaries = height * 23 / 164
                self.environmentObjects = []
                self.plainSprites = []
                self.damagingTraps = []
                self.addsResources = False
                self.calmSong = self.combatSong = 'lumisForest.mp3'
                # TODO Remove this line.
                self.calmSong = self.combatSong = 'Unknown3V6.mp3'

                # Add trees.
                for i in range(70):
                    try:
                        # Get a random tree sprite.
                        treeSprite = random.choice([f'desertCaveLumisTree{i}' for i in \
                                                    ['', 'B', 'C', 'D', 'E', 'F', 'G', 'H']])

                        # Choose a place where the tree can fit.
                        pyRect = IMAGES[f'{treeSprite}.png'].get_rect()

                        # I add 'indestructible' to make forest trees indestructible.
                        rectangle = environmentObject(treeSprite + 'Indestructible', 0, 0).hitbox
                        coord = self.getLocationInCell(pyRect, hitbox=rectangle)

                        # Add the tree.
                        self.environmentObjects.append(environmentObject(treeSprite + 'Indestructible', coord[0],
                                                                         coord[1]))

                    except (IndexError, KeyError):
                        pass

                # Add ferns.
                for i in range(70):
                    try:
                        coord = self.getLocationInCell(IMAGES['desertCaveLumisFern.png'].get_rect())
                        self.plainSprites.append(plainSprite('desertCaveLumisFern.png', coord[0], coord[1]))

                    except (KeyError, IndexError):
                        pass

                # Add critters.
                for i in range(random.randint(0, 5)):
                    critter = random.choice(['desertCaveSlug', 'desertCaveButterfly', 'desertCaveAmphipod',
                                             'desertCaveCritterWithThreeLegs'])
                    critterRect = passiveCritter(critter, 0, 0, self).hitbox
                    self.passiveCritters.append(passiveCritter(critter,
                                                               random.randint(int(critterRect.width / 2),
                                                                              int(width - critterRect.width / 2)),
                                                               random.randint(int(critterRect.height / 2),
                                                                              int(height - critterRect.height / 2)),
                                                               self))
            case 'desertCaveLumisLake':
                self.yBoundaries = height * 0.17
                self.maxResources = 0
                self.standardRoomMaxDifficulty = 0
                self.foesUponRespawn = []
                # TODO Remove this line.
                self.calmSong = self.combatSong = 'Unknown3V6.mp3'

                match self.coordinate[2]:
                    case -1:
                        self.background = 'desertCaveLumisLake.bmp'
                        self.oxygenLoss = 0.02
                        self.locks = True
                        self.usuallyLocks = True
                        self.respawnsFoes = True
                        self.calmSong = 'desertCaveLumisLakeUnderwater.mp3'
                        self.combatSong = 'desertCaveLumisLakeUnderwater.mp3'

                    case 9:
                        self.background = 'desertCaveLumisLakeSurfaceRoom.bmp'
                        self.disconnected = True
                        self.calmSong = self.combatSong = 'desertCaveLumisLakeAboveWater.mp3'

                # TODO Remove this line.
                self.calmSong = self.combatSong = 'Unknown3V6.mp3'

            case 'desertCaveFlowerBiome':
                self.standardRoomMaxDifficulty = 10
                self.foeDifficulties = {'desertCaveLargeFly': (5, 50), 'desertCaveSmallFly': (1, 100)}
                self.maxResources = random.choice([1, 1, 1, 1, 2, 2, 2, 3])
                self.background = 'desertCaveTopLayerNew.bmp'
                self.yBoundaries = height * 125 / 900
                self.addsResources = True
                self.calmSong = self.combatSong = 'desertCaveCalm.mp3'
                self.locks = self.usuallyLocks = False
                # TODO Remove this line.
                self.calmSong = self.combatSong = 'Unknown3V6.mp3'

                # Add flowers.
                for i in range(random.choice([0, 0, 1, 1, 2])):
                    try:
                        newTreeType = f'desertCaveFlowerBiomeTree{random.randint(1, 2)}'
                        newTree = environmentObject(newTreeType, 0, 0)
                        pyRect = IMAGES[newTree.sprite].get_rect()
                        rectangle = newTree.hitbox
                        coord = self.getLocationInCell(pyRect, hitbox=rectangle)
                        self.environmentObjects.append(environmentObject(newTreeType, coord[0], coord[1]))

                    except (IndexError, KeyError):
                        pass

                for i in range(random.choice([2, 3, 3, 4, 4, 4, 5, 5, 6])):
                    try:
                        flowerSprite = f'desertCaveFlower{random.randint(1, 3)}.png'
                        coord = self.getLocationInCell(IMAGES[flowerSprite].get_rect())
                        self.plainSprites.append(plainSprite(flowerSprite, coord[0], coord[1]))

                    except KeyError:
                        pass

        try:
            self.action = roomActions[(self.biome, self.coordinate[2])]

        except KeyError:
            self.action = skip

        if self.addsResources:
            try:
                for i in range(random.choice([0, 0, 0, 0, 0, 1, 1, 1, 2])):
                    availablePlainSprites = plainSpritesPerBiome[(self.biome, self.coordinate[2])]
                    spriteUsed = random.choice(availablePlainSprites)
                    coord = self.getLocationInCell(IMAGES[spriteUsed].get_rect())
                    self.plainSprites.append(plainSprite(spriteUsed, coord[0], coord[1]))

            except KeyError:
                pass

            try:
                for i in range(random.choice([0, 0, 0, 0, 0, 1, 1, 1, 2])):
                    availableObjects = notRespawningEnvironmentObjectsPerBiome[(self.biome, self.coordinate[2])]
                    spriteUsed = random.choice(availableObjects)
                    coord = self.getLocationInCell(IMAGES[environmentObject(spriteUsed, 0, 0).sprite].get_rect())
                    self.environmentObjects.append(environmentObject(spriteUsed, coord[0], coord[1]))

            except KeyError:
                pass

            try:
                for i in range(random.choice([0, 0, 0, 1, 1, 2])):
                    availableTraps = randomDamagingTrapsPerBiome[(self.biome, self.coordinate[2])]
                    trapUsed = random.choice(availableTraps)
                    coord = self.getLocationInCell(IMAGES[damagingTrap(trapUsed, 0,
                                                                       0).sprite].get_rect())
                    self.damagingTraps.append(damagingTrap(trapUsed, coord[0], coord[1]))

            except KeyError:
                pass

        if not hasattr(self, 'maxResources'):
            self.maxResources = random.choice([0, 0, 0, 0, 1, 1, 1, 2])
            
        try:
            self.availableResources = environmentObjectsPerBiome[(self.biome, self.coordinate[2])]
            
        except KeyError:
            self.availableResources = None

        for stat in list(extra.keys()):
            exec(f'self.{stat} = extra[stat]')

        for enemy in self.foes:
            enemy.yBoundary = getYBoundary(enemy, self.yBoundaries)
            enemy.bottomYBoundary = self.bottomYBoundary
            enemy.leftXBoundary = self.leftXBoundary
            enemy.rightXBoundary = self.rightXBoundary

        self.wavesUponRespawn = []

        for i in self.waves.copy():
            for enemy in i:
                enemy.yBoundary = getYBoundary(enemy, self.yBoundaries)
                enemy.bottomYBoundary = self.bottomYBoundary
                enemy.leftXBoundary = self.leftXBoundary
                enemy.rightXBoundary = self.rightXBoundary

            waveAdded = []

            for j in i:
                waveAdded.append(copy.deepcopy(j))

            self.wavesUponRespawn.append(waveAdded)

        if not hasattr(self, 'foesUponRespawn'):
            self.getFoesUponRespawn()

        self.bulletsOnRespawn = copy.deepcopy(self.enemyBullets) if self.resetsBulletsOnRespawn else []
        self.damagingTrapsOnRespawn = copy.deepcopy(self.damagingTraps)
        self.specialRectsOnRespawn = copy.deepcopy(self.specialRects)

    def getFoesUponRespawn(self):
        self.foesUponRespawn = [copy.deepcopy(enemy) for enemy in self.foes]

    def getEnvironmentObjectsOnRespawn(self):
        self.environmentObjectsUponRespawn = [copy.deepcopy(envObject) for envObject in self.environmentObjects]

    def addFoes(self):
        # Adds foes based on self.difficulty.

        if self.difficulty > -1:
            if self.biome == 'desert' and self.coordinate[2] == -1:
                if self.difficulty == 5:
                    minX = int(width / 10)
                    maxX = int(width * 9 / 10)
                    minY = int(height / 4)
                    maxY = int(height * 9 / 10)
                    spiders = [foe('desertCaveSpider', random.randint(minX, maxX), random.randint(minY, maxY),
                                  self.coordinate, aggressionRadius=float('inf'), empowered=True) for i in range(2)]
                    smallFlies = [foe('desertCaveSmallFly', random.randint(minX, maxX),
                                      random.randint(minY, maxY), self.coordinate, unusualTargets=spiders,
                                      aggressionRadius=float('inf')) for i in range(5)]
                    largeFlies = [foe('desertCaveLargeFly', random.randint(minX, maxX),
                                      random.randint(minY, maxY), self.coordinate, unusualTargets=spiders,
                                      aggressionRadius=float('inf')) for i in range(5)]

                    for spider in spiders:
                        spider.unusualTargets = smallFlies + largeFlies
                        spider.unusualTarget = random.choice(spider.unusualTargets)

                    self.foes = spiders + smallFlies + largeFlies

                else:
                    self.foes = [foe('desertCaveJellyfish',
                                     random.randint(int(self.leftXBoundary), int(self.rightXBoundary)),
                                     random.randint(int(self.yBoundaries), height),
                                     self.coordinate) for i in range(5)]

                    if self.difficulty >= 1:
                        self.foes += [foe('desertCaveLargeFly', random.randint(int(width / 10), int(width * 9 / 10)),
                                          random.randint(int(height / 5), int(height * 9 / 10)), self.coordinate) for
                                      i in range(math.ceil((self.difficulty + 1) / 2))]

                    if self.difficulty >= 3:
                        self.foes += [foe('desertCaveMoth', random.randint(int(width / 10), int(width * 9 / 10)),
                                          random.randint(int(height / 5), int(height * 9 / 10)), self.coordinate)]

                    if self.difficulty >= 4:
                        self.foes += [foe('desertCaveSpider',
                                          random.randint(int(self.leftXBoundary), int(self.rightXBoundary)),
                                          random.randint(int(self.yBoundaries), height),
                                          self.coordinate)]

        for enemy in self.foes:
            enemy.yBoundary = getYBoundary(enemy, self.yBoundaries)
            enemy.bottomYBoundary = self.bottomYBoundary
            enemy.leftXBoundary = self.leftXBoundary
            enemy.rightXBoundary = self.rightXBoundary
            
    def becomeCombatRoom(self, difficulty):
        # Turns self into a combat room.

        self.difficulty = difficulty
        self.cleared = 0

        # Rooms with difficulty 5 are treated specially.
        if difficulty == 5:
            self.mapMarker = 'difficultyFiveMapImage.png'
            self.locks = self.usuallyLocks = True
            self.respawnsFoes = True
            
        self.addFoes()
        self.getFoesUponRespawn()

    def spawnFoesFromRoomSwitch(self):
        currentCumulativeDifficulty = 0

        for enemy in self.foes:
            try:
                currentCumulativeDifficulty += self.foeDifficulties[enemy.type][0]

            except KeyError:
                pass

        for enemy in self.foeDifficulties.keys():
            if random.randint(1, 100) <= self.foeDifficulties[enemy][1] and self.foeDifficulties[enemy][0] <= \
                    self.standardRoomMaxDifficulty - currentCumulativeDifficulty:
                self.foes.append(foe(enemy, random.randint(int(width / 16), int(width * 15 / 16)),
                                     random.randint(int(height / 16), int(height * 15 / 16)),
                                     self.coordinate))

        for enemy in self.foes:
            enemy.yBoundary = getYBoundary(enemy, self.yBoundaries)
            enemy.bottomYBoundary = self.bottomYBoundary
            enemy.leftXBoundary = self.leftXBoundary
            enemy.rightXBoundary = self.rightXBoundary

    def getUnavailableCells(self, place, hitbox):
        unavailableCells = []
        yBoundary = getYBoundaryFromPlace(place, self.yBoundaries, hitbox)

        for cell in self.cells:
            area = pygame.Rect(cell[0], cell[2], width / 11, height / 11)

            for thing in self.environmentObjects + self.plainSprites:
                if (abs(thing.place.centerx - (area.left + width / 22)) <= (width / 11 + thing.place.width) / 2) and \
                        (abs(thing.place.centery - (area.top + height / 22)) <= (height / 11 + thing.place.height) / 2):
                    unavailableCells.append(cell)
                    break

            if cell[2] < yBoundary:
                if cell[3] > yBoundary:
                    cell[2] = yBoundary

                else:
                    unavailableCells.append(cell)

            if cell[3] > self.bottomYBoundary:
                if cell[2] < self.bottomYBoundary:
                    cell[3] = self.bottomYBoundary

                else:
                    unavailableCells.append(cell)

        return unavailableCells

    def getLocationInCell(self, pyRect, hitbox=None):
        if hitbox is None:
            hitbox = rect(pyRect)

        unavailableCells = self.getUnavailableCells(pyRect, hitbox)
        yBoundary = getYBoundaryFromPlace(pyRect, self.yBoundaries, hitbox)
        cellUsed = random.choice([i for i in self.cells if i not in unavailableCells])
        minX = int(pyRect.width / 2 + cellUsed[0])
        maxX = int(cellUsed[1] - pyRect.width / 2)
        minY = int(cellUsed[2] + pyRect.height / 2)
        maxY = int(cellUsed[3] - pyRect.height / 2)

        try:
            xCoord = random.randint(minX, maxX)

        except ValueError:
            xCoord = lesser(greater(cellUsed[0] + width / 40, hitbox.width / 2),
                            width - hitbox.width / 2)


        try:
            yCoord = random.randint(minY, maxY)

        except ValueError:
            yCoord = lesser(greater(cellUsed[2] + height / 40, yBoundary + pyRect.height / 2),
                            height - hitbox.height / 2)

        area = pygame.Rect(xCoord - pyRect.width / 2, yCoord - pyRect.height / 2, pyRect.width, pyRect.height)

        for i in self.environmentObjects:
            otherRect = i.place

            if abs(area.centerx - otherRect.centerx) <= (area.width + otherRect.width) / 2 and \
                    abs(area.centery - otherRect.centery) <= (area.height + otherRect.height) / 2:
                # A KeyError will prevent the object that this function is called for from spawning.
                raise KeyError

        for i in self.plainSprites:
            otherRect = i.place

            if abs(area.centerx - otherRect.centerx) <= (area.width + otherRect.width) / 2 and \
                    abs(area.centery - otherRect.centery) <= (area.height + otherRect.height) / 2:
                # A KeyError will prevent the object that this function is called for from spawning.
                raise KeyError

        return [xCoord, yCoord]
            
    def spawnResourcesFromRoomSwitch(self):
        try:
            if self.availableResources is not None:
                currentResources = len(self.environmentObjects)

                for resource in self.availableResources:
                    if percentChance(resource[1]) and currentResources < self.maxResources:
                        coord = self.getLocationInCell(IMAGES[environmentObject(resource[0], 0,
                                                                                0).sprite].get_rect())
                        self.environmentObjects.append(environmentObject(resource[0], coord[0], coord[1]))
                        currentResources += 1

        except (IndexError, KeyError):
            pass

    def assignEnvironmentObjectsFromListOfLayouts(self):
        self.environmentObjects = eval(random.choice(environmentObjectLayoutsPerBiome[(self.biome,
                                                                                       self.coordinate[2])]))

    def actAsDesertCaveDepthThreeRoom(self):
        self.spawnCooldown -= GAMESPEED

        if self.spawnCooldown <= 0:
            self.foes.append(foe('antlionLarva', random.randint(int(width / 16), int(width * 15 / 16)),
                                 random.randint(int(height / 16), int(height * 15 / 16)), self.coordinate))
            self.spawnCooldown = 100

    def destroyFoes(self):
        """Set the hp of every foe in self to 0."""

        for i in self.foes:
            i.hp = 0

    def getUpdate(self):
        comparison = room(self.coordinate, self.biome)
        stats = vars(comparison)

        for key in stats.keys():
            if not hasattr(self, key):
                self.__setattr__(key, stats[key])
