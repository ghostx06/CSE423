from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time


W,H=700,600




def findZone(x1,y1,x2, y2):
    dx=x2-x1
    dy=y2-y1
   
    if abs(dx)>=abs(dy):
        if dx>=0 and dy>=0: return 0
        if dx<0 and dy>=0: return 3
        if dx<0 and dy<0 : return 4
        if dx>=0 and dy<0: return 7
    else:
        if dx>=0 and dy>=0 : return 1
        if dx<0 and dy>=0: return 2
        if dx<0 and dy<0: return 5
        if dx>=0 and dy<0: return 6
    return 0 

def toZone0(x ,y,zone):
    
    if zone==0: return x,y
    if zone==1: return y,x
    if zone==2: return y,-x
    if zone ==3: return -x,y
    if zone==4: return -x,-y
    if zone==5: return -y ,-x
    if zone==6: return -y,x
    if zone==7: return x,-y
    return x,y

def fromZone0(x,y ,zone):
    
    if zone==0: return x,y
    if zone==1: return y,x
    if zone ==2: return -y,x
    if zone==3: return -x,y
    if zone==4: return -x ,-y
    if zone==5: return -y,-x
    if zone==6: return y,-x
    if zone==7: return x,-y
    return x,y

def drawMidpointLine(x1,y1, x2, y2):
    zone=findZone(x1,y1, x2, y2)
    x1z,y1z=toZone0(x1 ,y1,zone)
    x2z,y2z= toZone0(x2,y2 ,zone)
    if x1z>x2z:
       
        x1z,x2z=x2z,x1z
        y1z,y2z=y2z,y1z
    dx=x2z-x1z
    dy=y2z-y1z
    if dx==0 and dy==0:
        glBegin(GL_POINTS)
        rx,ry=fromZone0(x1z,y1z ,zone)
        glVertex2f(rx,ry)
        glEnd()
        return
    d=2*dy-dx
    incE=2*dy
    incNE=2*(dy-dx)
    y=y1z
    glBegin(GL_POINTS)
    for x in range(x1z,x2z+1):
        rx,ry=fromZone0(x ,y,zone)
        glVertex2f(rx,ry)
        if d>0:
            d+=incNE
            y+=1
        else:
            d+= incE
    glEnd()


score=0
game_over=False
paused =False
cheat=False
last_time=time.time()

#diamond stuff
dia_x=0.0
dia_y =0.0
dia_speed= 80.0  #pixels per second
dia_color=(1.0,1.0,0.0)
dia_size=18
dia_active =True

#catcher stuff
cx=0.0  #catcherXposition
cat_y=-233.0
cat_w =58
cat_h=17
cat_speed=20.0
cat_col=(1.0,1.0 ,1.0)  #white normally, red on game over


blx=-213  # left arrow button x
bmx =0    # middle pause/play button x
brx=217   # right cross button x
by=259
bhit =38  # how big the click area is


def rand_bright_color():
    
    cols=[
        (1.0,0.2,0.2),(0.2,1.0,0.2),(0.2 ,0.2,1.0),
        (1.0,1.0,0.2),(1.0,0.2,1.0),(0.2,1.0,1.0),
        (1.0,0.6,0.0),(0.6,0.0,1.0),(0.0,1.0 ,0.6)
    ]
    return random.choice(cols)

def reset_diamond():
    global dia_x,dia_y,dia_color ,dia_active
    dia_x=float(random.randint(-277,277))
    dia_y=float(H//2 -57)
    dia_color=rand_bright_color()
    dia_active=True

def start_game():
    global score,game_over,paused,cheat,dia_speed ,cx,cat_col,last_time
    score=0
    game_over =False
    paused=False
    cheat=False
    dia_speed =80.0
    cx =0.0
    cat_col=(1.0,1.0,1.0)
    last_time=time.time()
    reset_diamond()
    print("Starting Over!")


def draw_diamond(x,y,sz):
    glPointSize(2)
    drawMidpointLine(int(x),int(y+sz),int(x+sz),int(y))
    drawMidpointLine(int(x+sz) ,int(y),int(x),int(y-sz))
    drawMidpointLine(int(x),int(y-sz),int(x-sz) ,int(y))
    drawMidpointLine(int(x-sz),int(y),int(x),int(y+sz))

def draw_catcher(x,y,w,h):
    glPointSize(2)
    half=w//2
    tip =9
    drawMidpointLine(int(x-half),int(y),int(x+half),int(y))
    drawMidpointLine(int(x-half) ,int(y),int(x-half-tip),int(y+h))
    drawMidpointLine(int(x+half),int(y),int(x+half+tip) ,int(y+h))
    drawMidpointLine(int(x-half-tip),int(y+h),int(x+half+tip),int(y+h))

def draw_left_arrow(x ,y,sz):
    glPointSize(2)
  
    drawMidpointLine(int(x-sz),int(y), int(x+sz),int(y))
    drawMidpointLine(int(x-sz),int(y), int(x-sz+sz//2),int(y+sz//2))
    drawMidpointLine(int(x-sz),int(y), int(x-sz+sz//2),int(y-sz//2))

def draw_pause(x,y ,sz):
    glPointSize(2)
    drawMidpointLine(int(x-sz//2),int(y-sz),int(x-sz//2) ,int(y+sz))
    drawMidpointLine(int(x+sz//2) ,int(y-sz),int(x+sz//2),int(y+sz))

def draw_play(x,y,sz):
    glPointSize(2)
    drawMidpointLine(int(x-sz) ,int(y+sz), int(x+sz),int(y))
    drawMidpointLine(int(x+sz),int(y),int(x-sz) ,int(y-sz))
    drawMidpointLine(int(x-sz),int(y-sz),  int(x-sz),int(y+sz))

def draw_cross(x ,y,sz):
    glPointSize(2)
    drawMidpointLine(int(x-sz),int(y-sz), int(x+sz) ,int(y+sz))
    drawMidpointLine(int(x+sz) ,int(y-sz),int(x-sz),int(y+sz))


def convert_coordinate(x,y):
    
    a=x - W//2
    b =H//2 - y
    return a,b

def in_btn(gx,gy,bx ,by):
    return abs(gx-bx)<bhit and abs(gy -by)<bhit


def check_coll():
 
    d_left =dia_x - dia_size
    d_right= dia_x+dia_size
    d_top=dia_y +dia_size
    d_bot=dia_y- dia_size
    c_left=cx -cat_w//2 -9
    c_right =cx+cat_w//2 +9
    c_top=cat_y +cat_h
    c_bot =cat_y
    return (d_left<c_right and d_right>c_left and
            d_bot<c_top and d_top >c_bot)


def display():
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0,0,W,H)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-W//2,W//2,-H//2,H//2,0,1)
    glMatrixMode(GL_MODELVIEW)

    glColor3f(0.0,0.9,0.8)
    draw_left_arrow(blx ,by,17)

    glColor3f(1.0,0.75,0.0)
    if paused:
        draw_play(bmx,by ,17)
    else:
        draw_pause(bmx ,by,17)

    glColor3f(1.0,0.0,0.0)
    draw_cross(brx,by ,17)

    if dia_active:
        glColor3f(*dia_color)
        draw_diamond(int(dia_x) ,int(dia_y),dia_size)

    glColor3f(*cat_col)
    draw_catcher(int(cx),int(cat_y) ,cat_w,cat_h)

    glutSwapBuffers()


def animate():
    global dia_y,dia_speed,score,game_over ,cx,dia_active,cat_col,last_time

    now=time.time()
    dt=min(now -last_time, 0.05)
    last_time=now

    if not game_over and not paused:

        if cheat:
            if cx<dia_x -2:
                cx=min(cx +300*dt,dia_x)
            elif cx>dia_x+ 2:
                cx=max(cx- 300*dt,dia_x)

        #moving diamond up
        dia_y -=dia_speed*dt

        if check_coll():
            score +=1
            print("Score:" ,score)
            dia_speed=min(dia_speed +5,300)  #speeding up a little each catch
            reset_diamond()

        elif dia_y< -H//2 -dia_size:
            game_over =True
            dia_active=False
            cat_col=(1.0,0.0 ,0.0)  #turning catcher red
            print("Game Over! Score:" ,score)

    glutPostRedisplay()


def keyboard_listener(key,x,y):
    global cheat
    # c key double press cheat mode
    if key==b'c' or key ==b'C':
        if not game_over and not paused:
            cheat=not cheat

def special_key_listener(key ,x,y):
    global cx
    if not game_over and not paused and not cheat:
        if key==GLUT_KEY_LEFT:
            cx=max(cx -cat_speed, -W//2+cat_w//2 +15)
        if key ==GLUT_KEY_RIGHT:
            cx=min(cx+ cat_speed, W//2 -cat_w//2-15)
    glutPostRedisplay()

def mouse_listener(button,state ,x,y):
    global paused
    if button==GLUT_LEFT_BUTTON and state ==GLUT_DOWN:
        gx,gy=convert_coordinate(x,y)
        if in_btn(gx ,gy,blx,by):
            start_game()
        elif in_btn(gx,gy ,bmx,by):
            if not game_over:
                paused=not paused
        elif in_btn(gx,gy,brx ,by):
            print("Goodbye" ,score)
            glutLeaveMainLoop()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(W,H)
    glutInitWindowPosition(100 ,100)
    glutCreateWindow(b"Catch the Diamonds!Press c to cheat and press it again to undo")
    start_game()
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutMainLoop()

if __name__=="__main__":
    main()
