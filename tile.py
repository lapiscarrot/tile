import pygame, sys, numpy
from pygame.locals import *
pygame.init()
fpsClock = pygame.time.Clock()
FPS = 30

def replace(x,a,b):
    return x[:x.index(a)]+b+x[x.index(a)+len(a):]

def substitute(x,A,B):
    for n in range(len(A)):
        while A[n] in x:
            x = replace(x,A[n],B[n])
    return x

RIGHT = [1073741903,108]
LEFT = [1073741904,106]
DOWN = [1073741905,107]
UP = [1073741906,105]
directionKeys = [RIGHT,LEFT,DOWN,UP]

screenDimensions = (768,256+24)
window = pygame.display.set_mode(screenDimensions)
pygame.display.set_caption('tile')

oX = [1,-1,0,0]
oY = [0,0,1,-1]
def nextTo(level,x,y,criteria):
    (height,width) = level.shape
    for n in range(len(oX)):
        if y+oY[n] in range(height):
            if x+oX[n] in range(width):
                if level[y+oY[n]][x+oX[n]] in criteria:
                    return True
    return False

def flipDirection(x):
    return [1,0,3,2,-1][x]

previewNames = ['blank','pink','red','yellow','orange','purple','blue']
tileNames = previewNames + ['blue_electric','blue_fish']
TX_previews = [pygame.image.load('preview_'+c+'.png') for c in previewNames]
TX_tiles = [pygame.image.load('tile_'+c+'.png') for c in tileNames]

playerNames = ['lemon','orange']
TX_player = [pygame.image.load('player_'+c+'.png') for c in playerNames]

buttonNames = ['new','save','test','exit']
TX_buttons = [pygame.image.load('button_'+c+'.png') for c in buttonNames]
shadowNames = ['unpressed','pressed']
TX_shadows = [pygame.image.load('shadow_'+c+'.png') for c in shadowNames]
TX_palette_selection = pygame.image.load('palette_selection.png')

def getTexture(tileID,level,x,y,isPreview,delicious=False):
    if tileID == 6 and not isPreview:
        if nextTo(level,x,y,[3]):
            tileID = 7
        elif delicious:
            tileID = 8
    return tileID

def displayLevel(level,levelX,levelY,isPreview,delicious=False):
    if isPreview:
        gridSize = 1
        tileSet = TX_previews
    else:
        gridSize = 16
        tileSet = TX_tiles
    (height,width) = level.shape
    for y in range(height):
        for x in range(width):
            tileTextureID = getTexture(level[y][x],level,x,y,isPreview,delicious)
            try:        # if None, act like red but don't show
                window.blit(tileSet[tileTextureID],(gridSize*x+levelX,gridSize*y+levelY))
            except:
                pass
    return None

hotbarTuples = [(2,2,52,20),(56+2,2,52,20)]+[(2*56+n*20+2,4,16,16) for n in range(8)]
hotbarRects = [pygame.Rect(c) for c in hotbarTuples]

def button(levelNumber,selection,mouseX,mouseY):
    if levelNumber == -1:
        if mouseY%35 in range(7,7+20):
            if mouseX%96 in range(22,22+52):
                iY = int(mouseY/35)
                iX = int(mouseX/96)
                n = 8*iY+iX
                return n
    elif selection == -1:
        if hotbarRects[0].collidepoint((mouseX,mouseY)):
            return -2
    elif mouseY < 24:
        for n in range(10):
            if hotbarRects[n].collidepoint((mouseX,mouseY)):
                return n-2
    else:
        x = int(mouseX/16)
        y = int((mouseY-24)/16)
        if x in range(48) and y in range(16):
            return [x,y]
    return None

mouseX = None
mouseY = None
mouseCuedClick = None   # None if not held on same button continuously (list)
mouseLeftClicked = False
mouseLeftHeld = False
directionHeld = [0,0,0,0]

saves = eval(open('saves.txt',encoding='UTF-8').read())
levelNumber = -1        # 0 to n-1, -1 if on menu
levelHeight = 0
levelWidth = 0
selection  = -1         # 0 to 6, 7 if player, -1 if not editing
motionDirection = -1    # 0 to 3 for directions, -1 if not moving
motionFrame = -1        # 0 to 7, -1 if not moving
playerX = 0
playerY = 0
playerOffsetX = 0
playerOffsetY = 0
delicious = False
force = -1          # 0 to 3 for directions, -1 if able to move
frameCounter = 0
while True:
    window.fill((240,240,240))
    if not pygame.mouse.get_focused():
        mouseX = None
        mouseY = None
        mouseCuedClick = None
    mouseLeftClicked = False
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == MOUSEMOTION:
            mouseX, mouseY = event.pos
        elif event.type == MOUSEBUTTONDOWN:
            if event.button == 1:
                mouseLeftHeld = True
                mouseCuedClick = button(levelNumber,selection,mouseX,mouseY)
        elif event.type == MOUSEBUTTONUP:
            if event.button == 1:
                mouseLeftHeld = False
                if mouseCuedClick != None:
                    mouseLeftClicked = True #execute button; reset cue and boolean
        elif event.type == KEYDOWN:
            for k in range(4):
                if event.key in directionKeys[k]:
                    directionHeld[k] = 1
        elif event.type == KEYUP:
            for k in range(4):
                if event.key in directionKeys[k]:
                    directionHeld[k] = 0
    if mouseCuedClick != None:
        if mouseCuedClick != button(levelNumber,selection,mouseX,mouseY):
            mouseCuedClick = None
    if levelNumber == -1:
        L = len(saves)
        for iY in range(8):
            for iX in range(8):
                n = 8*iY+iX
                pX = 96*iX + 22
                pY = 35*iY + 7
                if n < L:
                    displayLevel(saves[n][1],pX+2,pY+2,True)
                if n == L:
                    window.blit(TX_buttons[0],(pX+2,pY+2))
                if n <= L:
                    window.blit(TX_shadows[mouseCuedClick == n],(pX,pY))
        if mouseLeftClicked:
            if mouseCuedClick <= L:
                levelNumber = mouseCuedClick
                selection = 0
                mouseCuedClick = None
                if levelNumber == L:
                    saves += [[[0,0],numpy.array([[0]*48]*16)]]
                [playerX,playerY] = saves[levelNumber][0]
                (height,width) = saves[levelNumber][1].shape
    else:
        displayLevel(saves[levelNumber][1],0,24,False,delicious)
        window.blit(TX_player[delicious],(16*playerX+playerOffsetX,24+16*playerY+playerOffsetY))
        if selection != -1:
            window.blit(TX_buttons[2],(4,4))
            window.blit(TX_shadows[mouseCuedClick == -2],(2,2))
            window.blit(TX_buttons[1],(56+4,4))
            window.blit(TX_shadows[mouseCuedClick == -1],(56+2,2))
            for n in range(7):
                window.blit(TX_tiles[n],(2*56+n*20+2,4))
            window.blit(TX_tiles[0],(2*56+7*20+2,4))
            window.blit(TX_player[0],(2*56+7*20+2,4))
            if frameCounter < 15:
                window.blit(TX_palette_selection,(2*56+selection*20+2,4))
            if mouseLeftClicked:
                if isinstance(mouseCuedClick,int):
                    if mouseCuedClick == -2:
                        selection = -1
                    elif mouseCuedClick == -1:
                        with open('saves.txt','w',encoding='UTF-8') as f:
                            A = ['array','#','\n',' ',',,']
                            B = ['#','numpy.array',',',',',',']
                            f.write(substitute(str(saves),A,B))
                        selection = -1
                        levelNumber = -1
                        (levelHeight,levelWidth) = (0,0)
                    else:
                        selection = mouseCuedClick
                        frameCounter = 0
                mouseCuedClick = None
            if mouseLeftHeld:
                B = button(levelNumber,selection,mouseX,mouseY)
                if isinstance(B,list):
                    if selection == 7:
                        saves[levelNumber][0] = B
                    else:
                        saves[levelNumber][1][B[1]][B[0]] = selection
        else:
            window.blit(TX_buttons[3],(4,4))
            window.blit(TX_shadows[mouseCuedClick == -2],(2,2))
            if mouseLeftClicked:
                if mouseCuedClick == -2:
                    selection = 0
                    [playerX,playerY] = saves[levelNumber][0]
                    playerOffsetX = 0
                    playerOffsetY = 0
                    delicious = False
            if motionFrame != -1:
                if motionFrame != 7:
                    playerOffsetX += 2*oX[motionDirection]
                    playerOffsetY += 2*oY[motionDirection]
                    motionFrame += 1
                else:       #you just moved !!!1
                    playerOffsetX = 0
                    playerOffsetY = 0
                    playerX += oX[motionDirection]
                    playerY += oY[motionDirection]
                    force = -1
                    match saves[levelNumber][1][playerY][playerX]:
                        case 3:
                            force = flipDirection(motionDirection)
                        case 4:
                            delicious = True
                        case 5:
                            force = motionDirection
                            delicious = False
                        case 6:
                            if nextTo(saves[levelNumber][1],playerX,playerY,[3]) or delicious:
                                force = flipDirection(motionDirection)
                    motionFrame = -1
                    motionDirection = -1
            else:
                motionDirection = -1
                if force != -1:
                    motionDirection = force
                else:
                    for k in range(4):
                        if directionHeld[k]:
                            motionDirection = k
                x = playerX + oX[motionDirection]
                y = playerY + oY[motionDirection]
                if x not in range(width):
                    motionDirection = -1
                if y not in range(height):
                    motionDirection = -1
                if saves[levelNumber][1][y][x] in [0,2]:
                    motionDirection = -1
                if motionDirection != -1:
                    motionFrame = 0
                else:
                    force = -1
    pygame.display.update()
    fpsClock.tick(FPS)
    frameCounter = (frameCounter+1)%30
