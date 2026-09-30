from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

WINDOW_WIDTH = 500
WINDOW_HEIGHT = 600

score = 0
game_over = paused = cheat_mode = False
last_time = time.time()

diamond_x = 0.0
diamond_y = 230.0
diamond_speed = 100.0
diamond_size = 12
diamond_active = True
diamond_color = (1.0, 1.0, 0.0)

catcher_x = 0.0
catcher_y = -280.0
catcher_width = 60
catcher_height = 18
catcher_speed = 300.0
catcher_color = (1.0, 1.0, 1.0)  

button_left_x = -200   
button_pause_x = 0     
button_exit_x = 200    
button_y = 265
button_size = 14
button_hitbox = 25


def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    dx_prime = abs(dx)
    dy_prime = abs(dy)
    if dx_prime >= dy_prime:
        if dx >= 0 and dy >= 0: return 0
        elif dx < 0 and dy >= 0: return 3
        elif dx < 0 and dy < 0: return 4
        elif dx >= 0 and dy < 0: return 7
    else:
        if dx >= 0 and dy >= 0: return 1
        elif dx < 0 and dy >= 0: return 2
        elif dx < 0 and dy < 0: return 5
        elif dx >= 0 and dy < 0: return 6
    return 0


def convert_to_zone0(x, y, zone):
    if zone == 0: return x, y
    elif zone == 1: return y, x
    elif zone == 2: return y, -x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return -y, x
    elif zone == 7: return x, -y
    return x, y


def convert_from_zone0(x, y, zone):
    if zone == 2: return -y, x
    elif zone == 6: return y, -x
    else: return convert_to_zone0(x, y, zone)


def draw_midpoint_line(x1, y1, x2, y2):
    zone = find_zone(x1, y1, x2, y2)
    x1_zone0, y1_zone0 = convert_to_zone0(x1, y1, zone)
    x2_zone0, y2_zone0 = convert_to_zone0(x2, y2, zone)
    
    if x1_zone0 > x2_zone0:
        x1_zone0, x2_zone0 = x2_zone0, x1_zone0
        y1_zone0, y2_zone0 = y2_zone0, y1_zone0

    dx = x2_zone0 - x1_zone0
    dy = y2_zone0 - y1_zone0
    
    if dx == 0 and dy == 0:
        rx, ry = convert_from_zone0(x1_zone0, y1_zone0, zone)
        glBegin(GL_POINTS)
        glVertex2f(rx, ry)
        glEnd()
        return

    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    y = y1_zone0
    
    glBegin(GL_POINTS)
    for x in range(x1_zone0, x2_zone0 + 1):
        rx, ry = convert_from_zone0(x, y, zone)
        glVertex2f(rx, ry)
        if d > 0:
            d += incNE
            y += 1
        else:
            d += incE
    glEnd()

def reset_diamond():
    global diamond_x, diamond_y, diamond_color, diamond_active
    diamond_x = float(random.randint(-210, 210))
    diamond_y = 230.0
    colors_list = [
        (1.0, 0.5, 0.5),
        (0.5, 1.0, 0.5),
        (0.5, 0.5, 1.0),
        (1.0, 1.0, 0.5),
        (1.0, 0.0, 0.0),  
        (0.0, 1.0, 0.0),  
        (0.0, 0.0, 1.0),  
        (1.0, 1.0, 1.0),  
        (1.0, 1.0, 0.0),  
        (1.0, 0.0, 1.0)   
    ]
    diamond_color = random.choice(colors_list)
    diamond_active = True


def start_game():
    global score, game_over, paused, cheat_mode, diamond_speed, catcher_x, catcher_color, last_time
    game_over = paused =  cheat_mode = False
    score = 0
    diamond_speed = 100.0
    catcher_x = 0.0
    catcher_color = (1.0, 1.0, 1.0)
    last_time = time.time()
    reset_diamond()
    print("Game starting over!!")


def draw_diamond(x, y, size):
    glPointSize(2)
    top_x, top_y = int(x), int(y + size)
    right_x, right_y = int(x + size), int(y)
    bottom_x, bottom_y = int(x), int(y - size)
    left_x, left_y = int(x - size), int(y)

    draw_midpoint_line(top_x, top_y, right_x, right_y)
    draw_midpoint_line(right_x, right_y, bottom_x, bottom_y)
    draw_midpoint_line(bottom_x, bottom_y, left_x, left_y)
    draw_midpoint_line(left_x, left_y, top_x, top_y)

def draw_catcher(x, y, width, height):
    glPointSize(2)
    half_w = width // 2
    slant = 8

    bottom_left_x, bottom_left_y = int(x - half_w), int(y)
    bottom_right_x, bottom_right_y = int(x + half_w), int(y)
    top_left_x, top_left_y = int(x - half_w - slant), int(y + height)
    top_right_x, top_right_y = int(x + half_w + slant), int(y + height)

    draw_midpoint_line(bottom_left_x, bottom_left_y, bottom_right_x, bottom_right_y)
    draw_midpoint_line(bottom_left_x, bottom_left_y, top_left_x, top_left_y)
    draw_midpoint_line(bottom_right_x, bottom_right_y, top_right_x, top_right_y)
    draw_midpoint_line(top_left_x, top_left_y, top_right_x, top_right_y)

def draw_left_arrow(x, y, size):
    glPointSize(2)
    tip_x, tip_y = int(x - size), int(y)
    end_x, end_y = int(x + size), int(y)
    top_arm_x, top_arm_y = int(x - size + size // 2), int(y + size // 2)
    bottom_arm_x, bottom_arm_y = int(x - size + size // 2), int(y - size // 2)

    draw_midpoint_line(tip_x, tip_y, end_x, end_y)
    draw_midpoint_line(tip_x, tip_y, top_arm_x, top_arm_y)
    draw_midpoint_line(tip_x, tip_y, bottom_arm_x, bottom_arm_y)

def draw_pause(x, y, size):
    glPointSize(2)
    left_x = int(x - size // 2)
    right_x = int(x + size // 2)
    top_y = int(y + size)
    bottom_y = int(y - size)

    draw_midpoint_line(left_x, bottom_y, left_x, top_y)
    draw_midpoint_line(right_x, bottom_y, right_x, top_y)

def draw_play(x, y, size):
    glPointSize(2)
    top_left_x, top_left_y = int(x - size), int(y + size)
    right_x, right_y = int(x + size), int(y)
    bottom_left_x, bottom_left_y = int(x - size), int(y - size)

    draw_midpoint_line(top_left_x, top_left_y, right_x, right_y)
    draw_midpoint_line(right_x, right_y, bottom_left_x, bottom_left_y)
    draw_midpoint_line(bottom_left_x, bottom_left_y, top_left_x, top_left_y)

def draw_cross(x, y, size):
    glPointSize(2)
    top_left_x, top_left_y = int(x - size), int(y + size)
    top_right_x, top_right_y = int(x + size), int(y + size)
    bottom_left_x, bottom_left_y = int(x - size), int(y - size)
    bottom_right_x, bottom_right_y = int(x + size), int(y - size)

    draw_midpoint_line(bottom_left_x, bottom_left_y, top_right_x, top_right_y)
    draw_midpoint_line(bottom_right_x, bottom_right_y, top_left_x, top_left_y)

def convert_coordinate(x, y):
    a = x - (WINDOW_WIDTH / 2)
    b = (WINDOW_HEIGHT / 2) - y
    return a, b

def is_button_clicked(click_x, click_y, button_x, button_y):
    return abs(click_x - button_x) <= button_hitbox and abs(click_y - button_y) <= button_hitbox

def check_collision():
    diamond_boundary_left = diamond_x - diamond_size
    diamond_boundary_right = diamond_x + diamond_size
    diamond_boundary_top = diamond_y + diamond_size
    diamond_boundary_bottom = diamond_y - diamond_size

    catcher_boundary_left = catcher_x - (catcher_width // 2) - 8
    catcher_boundary_right = catcher_x + (catcher_width // 2) + 8
    catcher_boundary_top = catcher_y + catcher_height
    catcher_boundary_bottom = catcher_y

    return (diamond_boundary_left < catcher_boundary_right and
            diamond_boundary_right > catcher_boundary_left and
            diamond_boundary_bottom < catcher_boundary_top and
            diamond_boundary_top > catcher_boundary_bottom)

def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-WINDOW_WIDTH // 2, WINDOW_WIDTH // 2, -WINDOW_HEIGHT // 2, WINDOW_HEIGHT // 2, 0, 1)
    glMatrixMode(GL_MODELVIEW)


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    glColor3f(0.0, 0.9, 0.9) 
    draw_left_arrow(button_left_x, button_y, button_size)
    glColor3f(1.0, 0.8, 0.0)
    if paused:
        draw_play(button_pause_x, button_y, button_size)
    else:
        draw_pause(button_pause_x, button_y, button_size)

    glColor3f(1.0, 0.0, 0.0)
    draw_cross(button_exit_x, button_y, button_size)

    if diamond_active:
        glColor3f(*diamond_color)
        draw_diamond(int(diamond_x), int(diamond_y), diamond_size)

  
    glColor3f(*catcher_color)
    draw_catcher(int(catcher_x), int(catcher_y), catcher_width, catcher_height)

    glutSwapBuffers()



def animate():
    global diamond_y, diamond_speed, score, game_over, catcher_x, diamond_active, catcher_color, last_time

    current_time = time.time()
    dt = min(current_time - last_time, 0.05) 
    last_time = current_time

    if not game_over and not paused:
        if cheat_mode:
            speed = 350.0 * dt
            if catcher_x < diamond_x - 2:
                catcher_x = min(catcher_x + speed, diamond_x)
            elif catcher_x > diamond_x + 2:
                catcher_x = max(catcher_x - speed, diamond_x)

        diamond_y -= diamond_speed * dt

        
        if check_collision():
            score += 1
            print(f"Score: {score}")
            diamond_speed = min(diamond_speed + 15.0, 400.0) 
            reset_diamond()

        
        elif diamond_y < -WINDOW_HEIGHT // 2 - diamond_size:
            game_over = True
            diamond_active = False
            catcher_color = (1.0, 0.0, 0.0) 
            print(f"Game Over! Final Score: {score}")

    glutPostRedisplay()



def keyboard_listener(key, x, y):
    global cheat_mode
    if key == b'c' or key == b'C':
        if not game_over and not paused:
            cheat_mode = not cheat_mode


def special_key_listener(key, x, y):
    global catcher_x
    if not game_over and not paused and not cheat_mode:
        move_step = 25
        min_x = -WINDOW_WIDTH // 2 + catcher_width // 2 + 15
        max_x = WINDOW_WIDTH // 2 - catcher_width // 2 - 15

        if key == GLUT_KEY_LEFT:
            catcher_x = max(catcher_x - move_step, min_x)
        elif key == GLUT_KEY_RIGHT:
            catcher_x = min(catcher_x + move_step, max_x)

    glutPostRedisplay()


def mouse_listener(button, state, x, y):
    global paused
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        click_x, click_y = convert_coordinate(x, y)
        if is_button_clicked(click_x, click_y, button_left_x, button_y):
            start_game()
        elif is_button_clicked(click_x, click_y, button_pause_x, button_y):
            if not game_over:
                paused = not paused
        elif is_button_clicked(click_x, click_y, button_exit_x, button_y):
            print(f"Goodbye! Final Score: {score}")
            glutLeaveMainLoop()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Catch the Diamonds!")
    start_game()
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutMainLoop()


if __name__ == "__main__":
    main()
