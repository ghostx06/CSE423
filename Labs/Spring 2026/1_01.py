from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
def draw_point(x,y,size=4) :
    glPointSize(size)
    glBegin(GL_POINTS)
    glVertex2f(x,y)
    glEnd()

def draw_line(x1,y1,x2, y2) :
    glBegin(GL_LINES)
    glVertex2f(x1,y1)
    glVertex2f(x2,y2)
    glEnd()

def draw_triangle(x1,y1, x2,y2,x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1,y1)
    glVertex2f(x2,y2)
    glVertex2f(x3,y3)
    glEnd()


#TASK 1

w1,h1=700,600
t1=None

rain_angle=0.0
RAIN_COUNT =200
rain_drops=[]

brightness=0.5

def t1_init_rain():
    global rain_drops
    rain_drops= []
    for _ in range(RAIN_COUNT):
        x=random.uniform(-350,350)
        y=random.uniform(-300,300)
        rain_drops.append([x ,y])


def sky_color():
    r=0.05+0.48*brightness
    g=0.05+0.71*brightness
    b=0.20+0.78* brightness
    return r, g, b


def draw_house():
    # Ground
    glColor3f(0.8,0.6,0.0)
    draw_triangle(-350,-300, 350,-300, 350,100)
    draw_triangle(-350,-300,  350,100, -350,100)

    # Walls
    glColor3f(1.0, 0.4, 0.7)
    draw_triangle(-180,-120,   180,-120,   180,60)
    draw_triangle(-180,-120,  180,60,   -180,60)

    # Roof
    glColor3f(0.75,0.18,0.10)
    draw_triangle(-210,60,  210,60,  0,200)

    # Door
    glColor3f(0.50,0.28,0.08)
    draw_triangle(-35,-120,  35,-120,  35,20)
    draw_triangle(-35,-120,  35,20, -35,20)

    # Door handle
    glColor3f(1.0,1.0,0.0)
    draw_point(25,-50, 8)

    # Left window
    glColor3f(0.65,0.88, 0.98)
    draw_triangle(-115,-30, -65,-30, -65, 40)
    draw_triangle(-115,-30, -65,  40,-115, 40)

    # Right window
    draw_triangle( 65,-30,  115,-30,  115,40)
    draw_triangle( 65,-30,  115,  40,   65, 40)

    # Window cross lines
    c=0.35
    glColor3f(c,c,c+0.15)
    glLineWidth(1.5)
    draw_line(-90,-30,-90, 40)
    draw_line(-115, 5,-65,  5)
    draw_line( 90,-30,90, 40)
    draw_line(65,5,115,5)
    glLineWidth(1.0)


def draw_rain():
    glColor3f(1.0, 1.0, 1.0)
    glLineWidth(1.0)
    rad=math.radians(rain_angle)
    drop_len=18
    dx=drop_len*math.sin(rad)
    dy=-drop_len* math.cos(rad)
    for drop in rain_drops:
        x, y = drop
        draw_line(x, y, x + dx, y + dy)


def t1_update_rain(value):
    global rain_drops
    rad= math.radians(rain_angle)
    speed=20.0
    sx=speed * math.sin(rad)
    sy=-speed
    for drop in rain_drops:
        drop[0]+=sx
        drop[1]+=sy
        if drop[1]<-310:
            drop[1]=310
            drop[0]= random.uniform(-350,350)
        if drop[0]>360: drop[0]-=720
        if drop[0]<-360: drop[0]+=720
    glutSetWindow(t1)
    glutPostRedisplay()
    glutTimerFunc(30,t1_update_rain,0)


def t1_display():
    r,g,b = sky_color()
    glClearColor(r, g, b, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    glViewport(0,0,w1,h1)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-350,350,-300,300,0,1)
    glMatrixMode(GL_MODELVIEW)

    draw_house()
    draw_rain()
    glutSwapBuffers()


def t1_keyboard(key,x,y):
    global brightness
    if key==b'd' or key==b'D':
        brightness= min(1.0,brightness+0.04)
    elif key==b'n' or key== b'N':
        brightness= max(0.0,brightness-0.04)
    glutPostRedisplay()


def t1_special_key(key,x,y):
    global rain_angle
    if key==GLUT_KEY_LEFT:
        rain_angle-=4.0
        if rain_angle<-50: rain_angle=-50
    elif key==GLUT_KEY_RIGHT:
        rain_angle+=4.0
        if rain_angle> 50: rain_angle=50
    glutSetWindow(t1)
    glutPostRedisplay()


#  TASK 2

w2,h2= 600,600
t2=None
BOX=250

box_points= []
speed_mult=1.0
BASE_SPEED=2.0
blinking= False
blink_visible=True
blink_counter=0
frozen=False

DIAGONALS=[(1,1),(1,-1),(-1,1),(-1,-1)]


def t2_convert(mx, my):
    ox=mx-w2/2
    oy=h2/2-my
    return ox,oy


def t2_update(value):
    global blink_counter,blink_visible

    if not frozen:
        spd=BASE_SPEED*speed_mult
        for p in box_points:
            p[0]+= p[2] * spd
            p[1]+= p[3] * spd
            if p[0]>BOX: p[0]=BOX; p[2] = -p[2]
            if p[0]<-BOX: p[0]=-BOX; p[2] = -p[2]
            if p[1]>BOX: p[1]=BOX; p[3] = -p[3]
            if p[1] <-BOX: p[1]=-BOX; p[3] = -p[3]

        if blinking:
            blink_counter+=1
            if blink_counter>= 16:   # ~500ms per state
                blink_visible = not blink_visible
                blink_counter =0

    glutSetWindow(t2)
    glutPostRedisplay()
    glutTimerFunc(30,t2_update,0)


def t2_display():
    glClearColor(0.0,0.0,0.0,1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    glViewport(0,0, w2,h2)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-300,300,-300, 300,0,1)
    glMatrixMode(GL_MODELVIEW)

    # Boundary box
    glColor3f(0.5,0.5,0.5)
    glLineWidth(2.0)
    draw_line(-BOX,-BOX,BOX,-BOX)
    draw_line(BOX,-BOX,BOX,BOX)
    draw_line(BOX,BOX,-BOX,BOX)
    draw_line(-BOX,BOX,-BOX, -BOX)
    glLineWidth(1.0)

    for p in box_points:
        px, py, dx, dy,r,g,b = p
        if blinking and not blink_visible:
            glColor3f(0.0,0.0,0.0)
        else:
            glColor3f(r,g,b)
        draw_point(px,py, 7)

    glutSwapBuffers()


def t2_mouse(button,state,x,y):
    global blinking, blink_visible, blink_counter
    if frozen:
        return
    if state==GLUT_DOWN:
        ox, oy = t2_convert(x, y)
        ox =max(-BOX, min(BOX, ox))
        oy =max(-BOX, min(BOX, oy))
        if button==GLUT_RIGHT_BUTTON:
            dx, dy=random.choice(DIAGONALS)
            r, g, b=random.random(),random.random(),random.random()
            box_points.append([ox,oy,float(dx),float(dy),r,g,b])
        elif button==GLUT_LEFT_BUTTON:
            blinking = not blinking
            if blinking:
                blink_visible = True
                blink_counter = 0


def t2_keyboard(key, x, y):
    global frozen
    if key==b' ':
        frozen=not frozen


def t2_special_key(key, x, y):
    global speed_mult
    if frozen:
        return
    if key==GLUT_KEY_UP:
        speed_mult = min(speed_mult +0.5,10.0)
    elif key==GLUT_KEY_DOWN:
        speed_mult = max(speed_mult-0.5,0.1)


#  MAIN

def main():
    global t1,t2

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)

    #Task1 window
    glutInitWindowSize(w1,h1)
    glutInitWindowPosition(30,80)
    t1=glutCreateWindow(b"Task 1: House in Rainfall | Arrows=Rain D=Day N=Night")
    t1_init_rain()
    glutDisplayFunc(t1_display)
    glutKeyboardFunc(t1_keyboard)
    glutSpecialFunc(t1_special_key)
    glutTimerFunc(30,t1_update_rain,0)

    #Task2 window
    glutInitWindowSize(w2,h2)
    glutInitWindowPosition(780,80)
    t2=glutCreateWindow(b"Task 2: Amazing Box | RClick=Spawn LClick=Blink Arrows=Speed Space=Freeze")
    glutDisplayFunc(t2_display)
    glutMouseFunc(t2_mouse)
    glutKeyboardFunc(t2_keyboard)
    glutSpecialFunc(t2_special_key)
    glutTimerFunc(30,t2_update, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()