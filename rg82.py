import time

print('\033[91m\033[1mTO END THE GAME, PLEASE DO NOT CLICK THE STOP BUTTON TWICE. '
      'THIS SEEMS TO BE THE CAUSE OF CORRUPTED SAVE FILES.')
time.sleep(1)
input('PRESS ENTER TO CONTINUE: ')

import math
import sys
import datetime
import pygame
import copy

from definitions import (draw, drawToFullScreen, lesser, checkMouseCollision, loadWithPickle, saveWithPickle,\
    greater, sign, pointDistance, percentChance, getPath, getDegrees, sqrt, blitWithOffset, playSoundEffect,
                         playAnimation)
from droppedItem import droppedItem
import random
from variables import display, IMAGES, width, height, GAMESPEED, diagonal, relatedSongsDict, displayVars
from button import button
from pro import player
from temporaryAnimation import temporaryAnimation
from bullets import bullet
from foe import foe
from displayInfo import displayInfo
from intermissionScreen import intermissionScreen
from damageMarker import damageMarker
from damagingTrap import damagingTrap
from teleporter import teleporter

pygame.mixer.init()
pygame.mixer.music.set_volume(1)
displayVars.screenShakeDuration = 0
displayVars.screenOffset = [0, 0]

# Frame is the number of the current frame. Some projectiles don't check collision every frame.
frame = 1


# Create some intermission screens.
introductoryIntermission = intermissionScreen('Your ship has crashed. You look around and notice that your ship is on '
                                              'fire and that its machines are malfunctioning and attacking '
                                              'you.', 'shipBackgroundWithDoor.bmp', 'intermission1.mp3')
shipClearedIntermission = intermissionScreen('You destroyed your ship\'s malfunctioning robots that attacked you. '
                                             'The fires in your ship have gone out. Your ship, unfortunately, no '
                                             'longer functions as an adequate means of transportation.',
                                             'shipBackgroundWithDoor.bmp','intermission1.mp3')


# Do other stuff.
def play(song, saveSong=True, volume=0.15):
    """Play song."""
    global positionInSong

    # TODO Remove this line.
    if song == 'Unknown3V6.mp3':
        volume *= 4

    pygame.mixer.music.set_volume(volume)

    if song != pro.song:
        pygame.mixer.music.load(f'music/{song}')
        positionInSong = positionInSong if pro.song in relatedSongsDict.keys() and \
                                           song in relatedSongsDict[pro.song] else 0
        pygame.mixer.music.play(loops=-1, start=positionInSong)

        if saveSong:
            pro.song = song


enemyBullets = []
positionInSong = 0
pro = player()
play('UnknownV1.mp3')
startButton = button('whiteStartButton.png', width * 41 / 50, height * 7 / 12,
                     spriteWhenTouchingMouse='redStartButton.png')
exitButton = button('whiteExitButton.png', width * 41 / 50, height * 17 / 24,
                    spriteWhenTouchingMouse='redExitButton.png')
save1Button = button('whiteSave1Button.png', width * 41 / 50, height * 9 / 16,
                     spriteWhenTouchingMouse='redSave1Button.png')
save2Button = button('whiteSave2Button.png', width * 41 / 50, height * 11 / 16,
                     spriteWhenTouchingMouse='redSave2Button.png')
save3Button = button('whiteSave3Button.png', width * 41 / 50, height * 13 / 16,
                     spriteWhenTouchingMouse='redSave3Button.png')
menu = 'title'

file = None

while file is None:
    drawToFullScreen('exocosmoNewTitleScreen.bmp')

    if menu == 'title':
        startButton.drawingMethod()
        exitButton.drawingMethod()

        if pygame.event.get(pygame.MOUSEBUTTONDOWN, pump=False):

            if checkMouseCollision(startButton.hitbox):
                menu = 'saveSelection'

            elif checkMouseCollision(exitButton.hitbox):
                assert False

    elif menu == 'saveSelection':
        save1Button.drawingMethod()
        save2Button.drawingMethod()
        save3Button.drawingMethod()

        if pygame.event.get(pygame.MOUSEBUTTONDOWN, pump=False):
            if checkMouseCollision(save1Button.hitbox):
                file = 1

            if checkMouseCollision(save2Button.hitbox):
                file = 2

            if checkMouseCollision(save3Button.hitbox):
                file = 3

    pygame.event.pump()
    pygame.display.flip()


def load():
    """load() should load the player's saved data."""
    global pro, rooms

    try:
        newRooms = pro.loadRooms(file)

        if newRooms is not None:
            rooms = newRooms

        pro = loadWithPickle(f'playerSave{file}.pickle')
        pro.aggressiveFoes = []
        pro.hr = 0
        pro.vr = 0
        pro.bullets = []

        for room in rooms.rooms.values():
            #room.getUpdate()

            for enemy in room.foes:
                enemy.getUpdate()

        pro.getUpdate()

        for enemy in pro.aggressiveFoes:
            enemy.getUpdate()

    except FileNotFoundError or EOFError:
        rooms = pro.resetRooms()
        pro = player()
        introductoryIntermission.play()

load()
pygame.mixer.music.load(f'music/{pro.song}')
pygame.mixer.music.play(-1)


def proRoom():
    """proRoom() returns the room that the player is in."""
    return rooms.rooms[tuple(pro.room)]


currentRoom = proRoom()


def getNearbyFoes():
    foes = []

    for i in range(-3, 4):
        for j in range(-3, 4):
            try:
                foes += rooms.rooms[pro.room[0] + i, pro.room[1] + j, pro.room[2]].foes

            except KeyError:
                pass

    return foes


def save():
    """save() should save the game."""
    if True:
        saveWithPickle(f'playerSave{file}.pickle', pro)
        saveWithPickle(f'worldSave{file}.pickle', rooms)


def handleSpecialAreas():
    """Executes effects for special areas where the player is."""

    for i in proRoom().specialRects:
        if pro.hitbox.checkCollision(i):
            # Now, the values in specialRects are functions. I need an argument to access the player since
            # the world class is defined before the player class.
            proRoom().specialRects[i](pro)


def drawGame():
    """drawGame() draws most sprites."""
    if not pro.mapShown:
        drawToFullScreen(currentRoom.background, offset=displayVars.screenOffset)

        for door in currentRoom.doors:
            pass
            #draw(door, offset=displayVars.screenOffset)

        for sprite in currentRoom.plainSprites:
            draw(sprite, offset=displayVars.screenOffset)

        for member in currentRoom.teleporters:
            member.functionToGetSprite(pro, currentRoom.locks and currentRoom.foes)
            draw(member, offset=displayVars.screenOffset)

        for trap in currentRoom.damagingTraps:
            trap.drawingMethod(offset=displayVars.screenOffset)

        for item in currentRoom.droppedItems:
            draw(item, offset=displayVars.screenOffset)

        for critter in currentRoom.passiveCritters:
            draw(critter, offset=displayVars.screenOffset)

        for obj in currentRoom.environmentObjects:
            if obj.place.bottom <= pro.place.bottom:
                draw(obj, offset=displayVars.screenOffset)

        draw(pro, offset=displayVars.screenOffset)

        for enemy in currentRoom.foes:
            #enemy.hitbox.showCollision(pro.hitbox)

            if enemy.spawnDelay <= 0:
                if enemy.rotated:
                    draw(enemy, enemy.angle * -180 / math.pi, offset=displayVars.screenOffset,
                         flippedHorizontally=enemy.flippedHorizontally)

                else:
                    draw(enemy, offset=displayVars.screenOffset, flippedHorizontally=enemy.flippedHorizontally)

                for debuff in enemy.debuffs:
                    blitWithOffset(IMAGES[debuff.sprite], enemy.place, displayVars.screenOffset)

            else:
                if hasattr(enemy, 'delayAnimation'):
                    enemy.delayFrame += GAMESPEED

                    if int(enemy.delayFrame) > len(enemy.delayAnimation) - 1:
                        enemy.delayFrame = 0

                    enemy.delaySprite = enemy.delayAnimation[enemy.delayFrame]
                    enemy.place = IMAGES[enemy.delaySprite].get_rect(center=(enemy.x, enemy.y))

                blitWithOffset(IMAGES[enemy.delaySprite], enemy.place, displayVars.screenOffset)

        for projectile in pro.bullets + enemyBullets + [i for i in proRoom().enemyBullets if i.linger > 0]:
            if projectile.linger > 0 and projectile.delay <= 0:
               #projectile.hitbox.showCollision(pro.hitbox, length=10)
               pass

            if projectile.delay <= 0:
                draw(projectile, projectile.rotation, offset=displayVars.screenOffset)

            else:
                blitWithOffset(IMAGES[projectile.getSpriteWhenDelayed()], projectile.place, displayVars.screenOffset)

        for obj in currentRoom.environmentObjects:
            if obj.place.bottom > pro.place.bottom:
                draw(obj, offset=displayVars.screenOffset)

        for animation in currentRoom.temporaryAnimations:
            draw(animation, offset=displayVars.screenOffset)

            if animation.progressAnimation():
                currentRoom.temporaryAnimations.remove(animation)

        for enemy in currentRoom.foes:
            if enemy.showsHp:
                enemy.showHp(offset=displayVars.screenOffset)

        for marker in currentRoom.damageMarkers:
            marker.text.draw(offset=displayVars.screenOffset)

        if pro.inventoryShown:
            pro.showInventory(offset=displayVars.screenOffset)

        pro.showHotbar(offset=displayVars.screenOffset)

        pro.showInfo(offset=displayVars.screenOffset)

    else:
        pro.showMap(offset=displayVars.screenOffset)


def foeActions():
    """foeActions() should make foes act."""
    global enemyBullets

    for enemy in currentRoom.foes:
        if enemy not in pro.aggressiveFoes:
            if enemy.spawnDelay <= 0:
                enemy.wanderingMethod(rooms)

                if (pointDistance((enemy.x, enemy.y), (pro.x, pro.y)) <= \
                        enemy.aggressionRadius * diagonal / 1836 or enemy.isAggressive):
                    pro.aggressiveFoes.append(enemy)

                    if enemy.locksRoomOnAggression:
                        proRoom().locks = True

            else:
                enemy.spawnDelay -= GAMESPEED

    for enemy in pro.aggressiveFoes:
        if enemy.room[2] == pro.room[2]:
            if enemy not in currentRoom.foes:
                axisChoices = ['x', 'y']

                if enemy.room[0] == pro.room[0] or (enemy.room[0] + sign(pro.room[0] - enemy.room[0]),
                                                    enemy.room[1], enemy.room[2]) not in rooms.rooms:
                    axisChoices.remove('x')

                if enemy.room[1] == pro.room[1] or (enemy.room[0], enemy.room[1] + sign(pro.room[1] - enemy.room[1]),
                                                    enemy.room[2]) not in rooms.rooms:
                    axisChoices.remove('y')

                if axisChoices:
                    try:
                        rooms.rooms[tuple(enemy.room)].foes.remove(enemy)

                    except ValueError:
                        pass

                    axis = random.choice(axisChoices)
                    enemy.chaseThroughRooms(pro, axis, rooms)
                    rooms.rooms[tuple(enemy.room)].foes.append(enemy)

            else:
                # Make enemy to attack pro if the enemy no longer has unusual targets.
                if enemy.unusualTarget is not None and enemy.unusualTarget.hp <= 0:
                    if enemy.unusualTargets:
                        newTarget = random.choice(enemy.unusualTargets)
                        enemy.unusualTarget = newTarget

                    else:
                        enemy.unusualTarget = None

                enemy.actAsFoe(pro, rooms, currentRoom, displayVars)
                enemyBullets += enemy.newBullets
                enemy.newBullets = []


    # Every enemy must update unusual targets before any enemy can have its newFoes reset.
    for enemy in proRoom().foes:
        enemy.updateUnusualTargets()

    for enemy in proRoom().foes:
        currentRoom.foes += enemy.newFoes
        enemy.newFoes = []


def passiveCritterActions():
    for critter in currentRoom.passiveCritters:
        critter.action()


def clearBullets():
    global enemyBullets
    enemyBullets = []
    pro.bullets = []


def moveBullets():
    """moveBullets() should move every bullet."""
    for projectile in pro.bullets:
        if projectile.delay <= 0:
            projectile.move()

            for key in projectile.conditionalEffects.keys():
                if eval(key):
                    exec(projectile.conditionalEffects[key])

        else:
            projectile.delay -= GAMESPEED

            if projectile.followsProWhenDelayed:
                projectile.x = pro.x
                projectile.y = pro.y
                projectile.place.move_ip(projectile.x - projectile.place.x, projectile.y - projectile.place.y)
                projectile.hitbox.move(projectile.x - projectile.hitbox.centerx,
                                       projectile.y - projectile.hitbox.centery)
                projectile.hitbox.updatePoints()

    for projectile in enemyBullets + [i for i in pro.proRoom().enemyBullets if i.linger > 0]:
        if projectile.delay <= 0:
            projectile.move()

            for key in projectile.conditionalEffects.keys():
                if eval(key):
                    exec(projectile.conditionalEffects[key])

        else:
            projectile.delay -= GAMESPEED


# Separating checkCollision into the next two functions helps me prevent many things  from damaging the player in
# one tick. I do this by returning one in the next function when something hurts the player.


def checkCollisionWithPro(projectile):
    if eval(projectile.checksCollisionWhen) and \
            projectile.delay <= 0 and projectile.hitbox.checkCollision(pro.hitbox):
        damage = projectile.damage * (1 - pro.defense)

        for element in projectile.elementalDamages.keys():
            defense = pro.elementalResistances[element] if element in pro.elementalResistances.keys() else 0
            damage += projectile.elementalDamages[element] * (1 - defense)

        pro.hurt(damage)
        projectile.piercing -= 1
        exec(projectile.playerContactEffect)

        if projectile.piercing < 0:
            projectile.linger = 0

        if projectile.impactAnimation is not None:
            currentRoom.temporaryAnimations.append(temporaryAnimation(projectile.impactAnimation,
                                                                      projectile.x, projectile.y))

        return 1


def checkDamagingCollisionsToPro():
    # enemyBullets may exclude proRoom().enemyBullets.
    if pro.invincibility <= 0:
        for projectile in enemyBullets + proRoom().enemyBullets:
            if checkCollisionWithPro(projectile):
                return 1

        for foe in currentRoom.foes:
            if foe.spawnDelay <= 0 < foe.damage and foe.hitbox.checkCollision(pro.hitbox):
                damage = foe.damage * (1 - pro.defense)

                for element in foe.elementalDamages.keys():
                    defense = pro.elementalResistances[element] if element in pro.elementalResistances.keys() else 0
                    damage += foe.elementalDamages[element] * (1 - defense)

                pro.hurt(damage)

                return 1

        for trap in currentRoom.damagingTraps:
            if trap.hitbox.checkCollision(pro.hitbox):
                damage = trap.damage * (1 - pro.defense)

                for element in trap.elementalDamages.keys():
                    defense = pro.elementalResistances[element] if element in pro.elementalResistances.keys() else 0
                    damage += trap.elementalDamages[element] * (1 - defense)

                pro.hurt(damage)
                return 1

    else:
        for projectile in [i for i in enemyBullets if i.alwaysChecksCollisionWithPro]:
            checkCollisionWithPro(projectile)


def checkDroppedItemCollisionsWithPro():
    for droppedItem in currentRoom.droppedItems:
        if droppedItem.hitbox.checkCollision(pro.hitbox):
            try:
                droppedItem.item.qty = pro.gainItem(droppedItem.item)

                if droppedItem.item.qty == 0:
                    currentRoom.droppedItems.remove(droppedItem)

            except IndexError:
                pass


def checkTeleporterCollisionsWithPro():
    if not currentRoom.foes:
        for member in currentRoom.teleporters:
            if pro.hitbox.checkCollision(member.hitbox):
                pro.room = member.destination[:]
                pro.x = member.destinationX
                pro.y = member.destinationY
                pro.move()
                clearBullets()
                time.sleep(1)
                drawGame()
                time.sleep(1)
                roomSwitchingProcedure()


def checkCollisionsWithPro():
    """checkCollisionsWithPro() should check if things are colliding with the player."""
    checkDamagingCollisionsToPro()
    checkDroppedItemCollisionsWithPro()
    checkTeleporterCollisionsWithPro()


def checkCollisionWithFoe(projectile, foe):
    """Checks collision with projectile and foe and deals with consequences."""

    # For collision to count, the projectile must be meant to check collisions, the foe must be spawned and alive,
    # the foe cannot be shielded, and the projectile must not currently have a cooldown to hurt the foe.
    if frame % projectile.collisionCheckSpacing == projectile.collisionCheckRemainder and \
            eval(projectile.checksCollisionWhen) and foe.spawnDelay <= 0 and foe.hp > 0 and \
            projectile.hitbox.checkCollision(foe.hitbox):
        if foe.shieldedBy not in currentRoom.foes and not \
                (foe in projectile.damageCooldowns.keys() and projectile.damageCooldowns[foe] > 0):
            # Calculate the damage inflicted
            damage = projectile.damage if projectile.firer == pro else projectile.damage / 140
            damage *= (100 - foe.percentDR) / 100

            # Add elemental damage.
            for element in projectile.elementalDamages.keys():
                resistance = foe.elementalResistances[element] if element in foe.elementalResistances.keys() else 0
                damage += projectile.elementalDamages[element] * (1 - resistance)

            # Do effects of the collision.
            foe.hp -= damage
            currentRoom.damageMarkers.append(damageMarker(damage, foe.x, foe.y))
            exec(projectile.foeContactEffect)
            foe.stun = greater(foe.stun, projectile.stun)

            # Give desired debuffs to foe.
            for debuff in projectile.debuffInflictions:
                foe.debuffs.append(copy.copy(debuff))

            if projectile.knockback is not None:
                foe.movementModifiers.append(projectile.knockback)

            # Set the cooldown for projectile to hurt foe again.
            projectile.damageCooldowns[foe] = projectile.damageSpacing

            # Recharge potions.
            if projectile.firer == pro:
                pro.potionRechargeProgress += damage

                if pro.potionRechargeProgress >= 40 and pro.potions < pro.maxPotions:
                    pro.potionRechargeProgress = 0
                    pro.getPotion()

        projectile.piercing -= 1

        if projectile.piercing < 0:
            projectile.linger = 0

            if projectile.impactAnimation is not None:
                currentRoom.temporaryAnimations.append(temporaryAnimation(projectile.impactAnimation,
                                                                          projectile.x, projectile.y))


def checkCollisionsToFoes():
    """checkCollisionsToFoes() should check if player projectiles are colliding with foes."""
    for projectile in pro.bullets:
        for foe in currentRoom.foes:
            checkCollisionWithFoe(projectile, foe)

            if projectile.linger <= 0:
                break


def checkCollisionsToEnvironmentObjects():
    for thing in currentRoom.environmentObjects:
        for projectile in pro.bullets + enemyBullets:
            if frame % projectile.collisionCheckSpacing == projectile.collisionCheckRemainder and \
                    projectile.hitbox.checkCollision(thing.hitbox):
                projectile.piercing -= 1
                thing.hp -= projectile.damage + sum(projectile.elementalDamages.values())

                if thing.hp <= 0 and thing in currentRoom.environmentObjects:
                    currentRoom.environmentObjects.remove(thing)

                    try:
                        currentRoom.droppedItems.append(thing.drops)

                    except AttributeError:
                        pass

                if projectile.piercing < 0:
                    projectile.linger = 0

                    if projectile.impactAnimation is not None:
                        currentRoom.temporaryAnimations.append(temporaryAnimation(projectile.impactAnimation,
                                                                                  projectile.x, projectile.y))


def checkExplosiveBulletCollisionsWithFire():
    """I am trying to avoid exec and eval here. This function handles collision with explosive projectiles and fire."""

    allBullets = enemyBullets + pro.bullets + proRoom().enemyBullets

    # Of course, not every bullet that explodes on contact with fire checks collision here every frame.
    combustibleBullets = [i for i in allBullets if i.explodesOnFireContact \
                          and frame % i.collisionCheckSpacing == i.collisionCheckRemainder]
    foesTrapsAndBullets = proRoom().foes + allBullets + proRoom().damagingTraps
    fieryThings = [i for i in foesTrapsAndBullets if 'fire' in i.elementalDamages]
    explosionAnimation = [f'explosion{i}.png' for i in range(1, 8) for j in range(36)]

    # Make bullets explode from touching fire as needed.
    for bullet in combustibleBullets:
        # This will be true iff bullet collides with something that has fire damage.
        explodes = bool([other for other in fieryThings if bullet.hitbox.checkCollision(other.hitbox)])

        # If explodes, then make bullet explode.
        if explodes:
            bullet.damage = 0
            bullet.elementalDamages = {'fire': bullet.explosionDamageOnFireContact}
            bullet.explodesOnFireContact = False
            bullet.sprite = 'explosion1.png'
            bullet.rotation = 0
            bullet.damageSpacing = float('inf')
            bullet.animation = explosionAnimation.copy()
            bullet.linger = 240
            bullet.animated = True
            bullet.piercing = float('inf')


def checkUnusualCollisions():
    """Check collisions that are not checked by any other function. This can be necessary if projectiles check
    collision with unusual targets, for example, when foes fire at each other. This is also where flammable projectiles
    check collision with fire."""

    checkExplosiveBulletCollisionsWithFire()

    for bullet in enemyBullets + pro.bullets + proRoom().enemyBullets:
        if frame % bullet.collisionCheckSpacing == bullet.collisionCheckRemainder:
            # Execute projectiles' effects for collision with other projectiles. This lets the alt lumis flamethrower
            # attack catch fire upon hitting a fire projectile.
            if bullet.bulletCollisionEffect[0] != 'False':
                for other in enemyBullets + pro.bullets + proRoom().enemyBullets:
                    if eval(bullet.bulletCollisionEffect[0]) and bullet.hitbox.checkCollision(other.hitbox):
                        exec(bullet.bulletCollisionEffect[1])

            # Check collisions with foes and pro.
            for target in bullet.unusualTargets:
                if target == pro and pro.invincibility <= 0:
                    checkCollisionWithPro(bullet)

                elif type(target) is foe:
                    checkCollisionWithFoe(bullet, target)

            # Execute projectiles' effects for collision with traps. This lets the alt lumis flamethrower
            # attack catch fire upon hitting a fire trap.
            # TODO Try removing this following block now. Its role should be carried out by
            # TODO checkExplosiveBulletCollisionsWithFire
            if bullet.damagingTrapCollisionEffect[0] != 'False' and False:
                for other in proRoom().damagingTraps:
                    if eval(bullet.damagingTrapCollisionEffect[0]) and bullet.hitbox.checkCollision(other.hitbox):
                        exec(bullet.damagingTrapCollisionEffect[1])


def checkCollisions():
    """checkCollisions() checks collision for every case where collision needs to be checked."""
    checkCollisionsWithPro()
    checkCollisionsToFoes()
    checkCollisionsToEnvironmentObjects()
    checkUnusualCollisions()


def handleDamageMarkers():
    """Update and remove damage markers."""

    for marker in currentRoom.damageMarkers:
        marker.update()

        if marker.duration <= 0:
            currentRoom.damageMarkers.remove(marker)


def removeFoes():
    """removeFoes() gets rid of foes that have no hp left and handles other procedures for when
    foes are gotten rid of."""

    for enemy in currentRoom.foes:
        if enemy.hp <= 0:
            if enemy.temporaryRevivalDuration is None:
                for debuff in enemy.debuffs:
                    exec(debuff.effectUponEnding)

                while enemy in currentRoom.foes:
                    currentRoom.foes.remove(enemy)

                while enemy in pro.aggressiveFoes:
                    pro.aggressiveFoes.remove(enemy)

                if enemy.deathAnimation is not None:
                    currentRoom.temporaryAnimations.append(temporaryAnimation(enemy.deathAnimation, enemy.x, enemy.y))

                if enemy.spawnsOnDefeat is not None:

                    for otherEnemy in enemy.spawnsOnDefeat:
                        otherEnemy.spawnDelay = otherEnemy.spawnDelay if otherEnemy.spawnDelay else 1000
                        otherEnemy.yBoundary = enemy.yBoundary

                    currentRoom.foes += enemy.spawnsOnDefeat

                for thing in enemy.loot:
                    if percentChance(thing[1]):
                        currentRoom.droppedItems.append(droppedItem(enemy.x, enemy.y, thing[0].sprite, thing[0].item))

                if enemy.specialSong is not None:
                    playSpecialSong = False

                    for enemy in proRoom().foes:
                        if enemy.specialSong is not None:
                            play(enemy.specialSong, volume=0.15 * enemy.specialSongVolumeMultiplier)
                            playSpecialSong = True
                            break

                    if not playSpecialSong:
                        play(proRoom().combatSong if proRoom().foes else proRoom().calmSong)

                enemy.deathEffect(enemy, pro, displayVars, enemyBullets, rooms)

                if not currentRoom.foes:
                    roomClearingProcedure()

            else:
                # Revive enemy temporarily.
                enemy.duration = enemy.temporaryRevivalDuration
                enemy.temporaryRevivalDuration = None
                enemy.percentDR = 100
                enemy.hp = 1

def roomClearingProcedure():
    """roomClearingProcedure() should add more enemies to the player's room or heal the player as is wanted."""
    currentRoom.wave += 1

    if currentRoom.locks:
        try:
            currentRoom.foes = currentRoom.waves[currentRoom.wave].copy()

            for foe in currentRoom.foes:
                foe.spawnDelay = 250

        except IndexError:
            play(proRoom().calmSong)
            pro.hp = lesser(130, pro.hp + 40)
            currentRoom.foes = []

            match currentRoom.coordinate:
                case [0, 4, 10]:
                    pro.startingRoom = [0, 4, 10]
                    rooms.rooms[(0, 4, 10)].foesUponRespawn = []

                case [0, 5, 10]:
                    pro.startingRoom = [0, 5, 10]
                    pro.startingCoord = [width / 2, 3 * height / 4]
                    rooms.rooms[(0, 1, 10)].damagingTraps = []
                    currentRoom.damagingTraps = []

                    for i in range(6):
                        rooms.rooms[(0, i, 10)].foesUponRespawn = []

                    shipClearedIntermission.play(initialMusic='Crashed.mp3')

            save()

    else:
        play(proRoom().calmSong)
        save()

    if (currentRoom.isBossRoom or currentRoom.difficulty == 5) and not currentRoom.foes:
        currentRoom.respawnsFoes = False


def removeBullets():
    """removeBullets() should get rid of projectiles as appropriate."""
    for projectile in enemyBullets:
        if projectile.linger <= 0:
            enemyBullets.remove(projectile)
            exec(projectile.endEffect)

    for projectile in pro.bullets:
        if projectile.linger <= 0:
            pro.bullets.remove(projectile)
            exec(projectile.endEffect)


def removeEnvironmentObjects():
    for obj in currentRoom.environmentObjects:
        if obj.hp <= 0:
            currentRoom.environmentObjects.remove(obj)


def handleScaryCooldownAndSpawningScary():
    global currentRoom

    if currentRoom.background == 'desertCaveLumisLake.bmp':
        pro.scaryCooldown -= 1

    if pro.scaryCooldown <= 0:
        currentRoom.foes.append(foe('scary', width / 2, height / 2, currentRoom.coordinate, spawnDelay=770))
        pro.scaryCooldown = 2


def roomSwitchingProcedure():
    #switchMusic()
    global currentRoom

    # Get rid of projectiles and animations.
    # TODO see if you can stop using the currentRoom variable.
    clearBullets()
    currentRoom.temporaryAnimations = []
    currentRoom = proRoom()
    pro.bullets = []
    currentRoom.damageMarkers = []

    # Give some invincibility.
    pro.invincibility = 200

    # Make the scary work right if you are in the lumis lake.
    handleScaryCooldownAndSpawningScary()

    # Execute one time effects, such as creating teleporters in the ship, for entering the new room.
    if proRoom().oneTimeEntranceEffect is not None:
        exec(proRoom().oneTimeEntranceEffect)
        proRoom().oneTimeEntranceEffect = None

    # Add enemies and resources to rooms as desired.
    for spot in rooms.rooms.values():
        # Only sufficiently distant rooms can respawn enemies here.
        xDistance = abs(spot.coordinate[0] - pro.room[0])
        yDistance = abs(spot.coordinate[1] - pro.room[1])
        zDistance = abs(spot.coordinate[2] - pro.room[2])

        # Spawn enemies if needed.
        if spot.difficulty == -1 and (xDistance > 2 or yDistance > 2 or zDistance > 0):
            try:
                spot.spawnFoesFromRoomSwitch()

            except AttributeError or IndexError:
                pass

        # Spawn resources if needed.
        spot.spawnResourcesFromRoomSwitch()

    # Switch between calm and combat music if appropriate.
    if currentRoom.foes:
        play(currentRoom.combatSong)

    else:
        play(currentRoom.calmSong)

    # If any enemies are supposed to play special music, then play that. This is mainly for bosses.
    for enemy in currentRoom.foes:
        if enemy.specialSong is not None:
            play(enemy.specialSong, volume=0.15 * enemy.specialSongVolumeMultiplier)
            break

    # Save the game.
    save()


def handleScreenShake():
    """Handle screen shake and reduce its duration."""
    # Reduce the duration of screen shake.
    displayVars.screenShakeDuration -= GAMESPEED

    # TODO Let there be multiple screen shake sources with different durations.
    # Shake the screen if there is screen shake.
    if displayVars.screenShakeDuration > 0:
        for i in range(2):
            # Modify the screen's offset.
            displayVars.screenOffset[i] += random.randint(-2, 2) * GAMESPEED / 4

            # Make sure that the screen's offset is not too large.
            displayVars.screenOffset[i] = greater(lesser(displayVars.screenOffset[i], [width, height][i] / 5),
                                                  -[width, height][i] / 5)

    # If needed, move the screen towards its normal position.
    elif displayVars.screenOffset != [0, 0]:
        # If the screen is close enough, move it back to its normal position.
        if sqrt(displayVars.screenOffset[1] ** 2 + displayVars.screenOffset[0] ** 2) < GAMESPEED:
            screenOffset = [0, 0]

        # Otherwise, move the screen towards its normal position.
        else:
            # Find the horizontal and vertical movement that the screen should have.
            path = getPath(GAMESPEED, displayVars.screenOffset, [0, 0])

            # Move the screen.
            for i in range(2):
                displayVars.screenOffset[i] += path[i]


# def switchMusic():
#     global song
#     depth = currentRoom.coordinate[2]
#     initialSong = song
#
#     if currentRoom.biome == 'ship':
#         song = 'shelter.mp3'
#
#     elif currentRoom.biome == 'desert':
#         if depth == -1:
#             song = 'fantasyInDMinorByMozart.mp3'
#
#         elif depth == -2:
#             song = 'PreludeNo8Book1.mp3'
#
#         elif depth == -3:
#             song = 'little_fugue.mp3'
#
#     if initialSong != song:
#         play(song)


def runGame():
    global screenShakeDuration, currentRoom
    initialTime = datetime.datetime.now()
    initialRoom = proRoom()
    drawGame()
    handleScreenShake()
    event = pro.actions(offset=displayVars.screenOffset)
    handleSpecialAreas()
    handleDamageMarkers()

    if event:
        # TODO make this block's work be done in pro.py.
        for enemy in proRoom().foes:
            if enemy not in pro.aggressiveFoes:
                pro.aggressiveFoes.append(enemy)

                if enemy.locksRoomOnAggression:
                    proRoom().locks = True

    currentRoom = proRoom()
    foeActions()
    moveBullets()
    checkCollisions()
    removeBullets()
    removeFoes()
    passiveCritterActions()
    currentRoom.action()

    if pro.song == proRoom().calmSong and proRoom().foes:
        play(proRoom().combatSong)

    if initialRoom != currentRoom:
        roomSwitchingProcedure()

    pygame.display.flip()
    return datetime.datetime.now() - initialTime


def respawn():
    global enemyBullets

    for room in rooms.rooms.values():
        if room.environmentObjectsUponRespawn is not None:
            room.environmentObjects = room.environmentObjectsUponRespawn.copy()

        room.enemyBullets = copy.deepcopy(room.bulletsOnRespawn)
        room.specialRects = copy.deepcopy(room.specialRectsOnRespawn)

        if room.respawnsFoes:
            room.foes = [copy.deepcopy(enemy) for enemy in room.foesUponRespawn]
            room.wave = -1
            room.waves = []

            for i in room.wavesUponRespawn.copy():
                waveAdded = []

                for j in i:
                    waveAdded.append(copy.deepcopy(j))

                room.waves.append(waveAdded)

        if room.resetsDamagingTrapsOnRespawn:
            room.damagingTraps = copy.deepcopy(room.damagingTrapsOnRespawn)

        for enemy in room.foes:
            enemy.hp = enemy.initialHp

        room.locks = room.usuallyLocks

    pro.room = pro.startingRoom.copy()
    pro.x = pro.startingCoord[0]
    pro.y = pro.startingCoord[1]
    pro.hp = pro.maxHp
    pro.temporaryHpBonuses = []
    pro.potions = pro.maxPotions
    pro.aggressiveFoes = []
    enemyBullets = []
    pro.bullets = []

    for i in pro.inventory:
        i.cooldown = i.altCooldown = i.standardCooldown = 0

    play('Crashed.mp3')

# TODO Figure out why the following line is there.
pro.destroyFoes()
while True:
    while pro.hp > -float('0'):
        try:
            timeTaken = runGame().seconds
            positionInSong += greater(timeTaken, 1 / 36)
            time.sleep(greater(1 / 36 - timeTaken, 0))
            frame += 1

        except KeyboardInterrupt:
            pro.hr = 0
            pro.vr = 0
            save()
            sys.exit(0)

    # The following code is executed when the player dies.
    playSoundEffect('death.wav', volume=0.2)
    playAnimation([f'death{i}.png' for i in range(1, 15)])
    respawn()