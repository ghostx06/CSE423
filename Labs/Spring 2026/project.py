from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

p1_score = 0
p2_score = 0
current_turn = 1  # 1 for Player 1, 2 for Player 2
round_number = 1
bridge_pairs = 4  # Starts at 4, scales up after each round
cheat_mode = False
dance_timer = 0 #victory dance
trap_message = ""
powerup_message = ""

# Each dictionary represents one row of glass panes.
bridge_data = []

# Players will be stored in a list of dictionaries to manage their states easily
# Added 'y' coordinate, 'current_row', and 'state' to track if they are alive/dead
players = [
    {'id': 1, 'x': -20, 'y': 1, 'z': 0, 'current_row': -1, 'state': 'active', 'color': (1.0, 0.5, 0.0)},
    {'id': 2, 'x': 20, 'y': 1, 'z': 0, 'current_row': -1, 'state': 'idle', 'color': (1.0, 1.0, 1.0)}
]
MAX_ROUNDS = 3
# --- Camera State ---
fovY = 60
cam_h = 150
cam_rad = 350
camera_angle = 0.0

def draw_text(x, y, text, color=(1.0, 1.0, 1.0), font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(color[0], color[1], color[2]) # change color to red
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
        
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def generate_bridge():
    """Populates the bridge_data with safe/broken logic for the current round."""
    global bridge_data, bridge_pairs
    bridge_data.clear()
    
    start_z = -150 # Start placing glass slightly ahead of the starting platform
    gap = 80       # Distance between each row of glass
    
    for i in range(bridge_pairs):
        # 50/50 chance for the left pane to be the safe one
        safe_left = random.choice([True, False])

        powerup = None
        if i < bridge_pairs -1 and random.random() < 0.3: # 30% chance for a powerup to spawn on this row, but never on the last row
            powerup = random.choice(['jump', 'rock'])

        bridge_data.append({
            'z': start_z - (i * gap),
            'left_safe': safe_left,
            'left_broken': False,
            'right_broken': False,
            "powerup": powerup
        })

def trigger_powerup(player, powerup_type, row_idx):
    global powerup_message, bridge_pairs
    
    if powerup_type == 'jump':
        powerup_message = "Super Jump! You skipped a row safely!"
        next_row = row_idx + 1
        
        if next_row < bridge_pairs:
            player['current_row'] = next_row
            player['z'] = -150 - (next_row * 80)
            # Automatically land them on the safe glass of the skipped row
            if bridge_data[next_row]['left_safe']:
                player['x'] = -40
            else:
                player['x'] = 40
                
    elif powerup_type == 'rock':
        next_row = row_idx + 1
        if next_row < bridge_pairs:
            # Randomly pick the left or right glass of the NEXT row to test
            target_left = random.choice([True, False])
            
            if target_left: # Throw at left
                if not bridge_data[next_row]['left_safe']:
                    bridge_data[next_row]['left_broken'] = True
                    powerup_message = "Rock thrown! The LEFT glass ahead shattered!"
                else:
                    powerup_message = "Rock thrown! The LEFT glass ahead is safe!"
            else: # Throw at right
                if bridge_data[next_row]['left_safe']: # Meaning right is unsafe
                    bridge_data[next_row]['right_broken'] = True
                    powerup_message = "Rock thrown! The RIGHT glass ahead shattered!"
                else:
                    powerup_message = "Rock thrown! The RIGHT glass ahead is safe!"


def draw_starting_platform():
    """Draws a safe zone for the players to stand on before the glass bridge."""
    glBegin(GL_QUADS)
    glColor3f(0.3, 0.3, 0.3) # Dark grey
    glVertex3f(-100, 0, 50)
    glVertex3f(100, 0, 50)
    glVertex3f(100, 0, -100)
    glVertex3f(-100, 0, -100)
    glEnd()

def draw_lava():
    global dance_timer
    
    glPushMatrix()
    
    # The lava slowly bobs up and down at y = -250
    lava_y = -250 + math.sin(dance_timer * 0.05) * 5.0
    
    # Color pulses between deep red (1.0, 0.1, 0.0) and bright orange (1.0, 0.4, 0.0)
    pulse = (math.sin(dance_timer * 0.05) + 1) / 2.0  # Scales sine wave to go from 0.0 to 1.0
    green_channel = 0.1 + (pulse * 0.3)
    
    glBegin(GL_QUADS)
    glColor3f(1.0, green_channel, 0.0)
    
    size = 2000 
    glVertex3f(-size, lava_y, size)
    glVertex3f(size, lava_y, size)
    glVertex3f(size, lava_y, -size)
    glVertex3f(-size, lava_y, -size)
    glEnd()
    
    glPopMatrix()

def draw_ending_platform(z_pos):
    """Draws the goal platform at the calculated end of the bridge."""
    glPushMatrix()
    glTranslatef(0, 0, z_pos) # Slide it down to the end of the bridge
    
    glBegin(GL_QUADS)
    glColor3f(0.3, 0.3, 0.3)
    glVertex3f(-100, 0, 50)
    glVertex3f(100, 0, 50)
    glVertex3f(100, 0, -100)
    glVertex3f(-100, 0, -100)
    glEnd()
    
    glPopMatrix()

def draw_admin_eye():
    global dance_timer
    active_player_x = players[current_turn - 1]['x']
    pupil_shift_x = active_player_x * 0.5 

    glPushMatrix()
    
    # MENACING HOVER
    # The entire eye entity slowly floats up and down
    hover_y = math.sin(dance_timer * 0.05) * 10.0
    glTranslatef(0, 180 + hover_y, -1800)
    
    # BIBLICALLY ACCURATE CLAW-WINGS
    glColor3f(1.0, 0.96, 0.85) # Cream Color
    wing_breathe = math.sin(dance_timer * 0.2) * 8.0 
    
    # Create the quadric object needed for gluCylinder
    q = gluNewQuadric()
    
    # Left Claws/Wings (Top, Middle, Bottom)
    for y_offset, tilt in [(80, -35), (0, 0), (-80, 35)]:
        glPushMatrix()
        x_shift = -150 if y_offset == 0 else -110 
        glTranslatef(x_shift, y_offset, 0)
        
        glRotatef(-90, 0, 1, 0) 
        glRotatef(tilt + wing_breathe, 1, 0, 0) 
        
        # gluCylinder(quadric, base_radius, top_radius, height, slices, stacks)
        # Tapering from 35 down to 0 makes a sharp claw!
        gluCylinder(q, 35, 0, 240, 15, 15) 
        glPopMatrix()

    # Right Claws/Wings (Top, Middle, Bottom)
    for y_offset, tilt in [(80, -35), (0, 0), (-80, 35)]:
        glPushMatrix()
        x_shift = 150 if y_offset == 0 else 110 
        glTranslatef(x_shift, y_offset, 0)
        
        glRotatef(90, 0, 1, 0) 
        glRotatef(tilt + wing_breathe, 1, 0, 0) 
        
        gluCylinder(q, 35, 0, 240, 15, 15)
        glPopMatrix()

    # 1. Sclera
    glColor3f(0.95, 0.95, 0.95)
    glutSolidSphere(130, 30, 30)
    
    # 2. Iris
    glPushMatrix()
    glTranslatef(pupil_shift_x, 0, 136) 
    glScalef(1.0, 1.0, 0.1) 
    glColor3f(0.8, 0.1, 0.4) # Dark red/magenta iris
    glutSolidSphere(50, 20, 20)
    glPopMatrix()
    
    # 3. Pupil
    glPushMatrix()
    glTranslatef(pupil_shift_x, 0, 145) 
    glScalef(1.0, 1.0, 0.1)
    glColor3f(0.0, 0.0, 0.0)
    glutSolidSphere(25, 15, 15)
    glPopMatrix()
    
    # 4. Catchlight
    glPushMatrix()
    glTranslatef(pupil_shift_x + 12, 12, 150) 
    glScalef(1.0, 1.0, 0.2)
    glColor3f(1.0, 1.0, 1.0)
    glutSolidSphere(5, 10, 10) 
    glPopMatrix()
    
    glPopMatrix()

def draw_cylinder_wire_cube(size):
    q = gluNewQuadric()
    r = 0.02  # Thickness of the wire
    s = size / 2.0
    
    # 4 edges along Z-axis
    for x in [-s, s]:
        for y in [-s, s]:
            glPushMatrix()
            glTranslatef(x, y, -s)
            gluCylinder(q, r, r, size, 5, 1)
            glPopMatrix()
            
    # 4 edges along X-axis
    for y in [-s, s]:
        for z in [-s, s]:
            glPushMatrix()
            glTranslatef(-s, y, z)
            glRotatef(90, 0, 1, 0)
            gluCylinder(q, r, r, size, 5, 1)
            glPopMatrix()
            
    # 4 edges along Y-axis
    for x in [-s, s]:
        for z in [-s, s]:
            glPushMatrix()
            glTranslatef(x, -s, z)
            glRotatef(-90, 1, 0, 0)
            gluCylinder(q, r, r, size, 5, 1)
            glPopMatrix()

# Drawing glass pane
def draw_glass_pane(x, z, is_broken, is_safe):
    if is_broken:
        return 
    
    glPushMatrix()
    glTranslatef(x, 0, z)
    
    if not is_safe and cheat_mode:
        glColor3f(1.0, 0.0, 0.0)
    else:
        glColor3f(0.5, 0.8, 1.0)
    
    glScalef(50, 2, 50) 
    glutSolidCube(1) 
    
    glColor3f(1.0, 1.0, 1.0)
    draw_cylinder_wire_cube(1.01) # Draws the thin cylinder borders
    
    glPopMatrix()

def draw_cat(color):
    """
    Draws a compact 'loaf' cat model using inline gluNewQuadric() 
    to strictly match the course template.
    """
    r, g, b = color

    # --- ENTIRE LOAF ASSEMBLY ---
    glPushMatrix()
    glTranslatef(0, 8, 0) 

    # 1. Body
    glColor3f(r, g, b)
    glPushMatrix()
    glScalef(1.0, 0.65, 1.4) 
    gluSphere(gluNewQuadric(), 12, 20, 20) 
    glPopMatrix()

    # 2. Tail 
    glPushMatrix()
    glTranslatef(9, -3, -5) 
    glScalef(0.3, 0.3, 1.0) 
    gluSphere(gluNewQuadric(), 10, 15, 15) 
    glPopMatrix()

    # --- HEAD ASSEMBLY ---
    glPushMatrix()
    glTranslatef(0, 7, 14) 

    # Main Head Sphere
    glColor3f(r, g, b)
    gluSphere(gluNewQuadric(), 8, 20, 20) 
    
    # Left Ear 
    glPushMatrix()
    glTranslatef(-4, 5, 0) 
    glRotatef(-90, 1, 0, 0) 
    glRotatef(-15, 0, 1, 0) 
    gluCylinder(gluNewQuadric(), 3, 0, 7, 10, 5) 
    glPopMatrix()

    # Right Ear 
    glPushMatrix()
    glTranslatef(4, 5, 0) 
    glRotatef(-90, 1, 0, 0)
    glRotatef(15, 0, 1, 0) 
    gluCylinder(gluNewQuadric(), 3, 0, 7, 10, 5) 
    glPopMatrix()

    # Eyes 
    glColor3f(0.0, 1.0, 0.0)
    for dx in [-3.5, 3.5]:
        glPushMatrix()
        glTranslatef(dx, 1, 7.5) 
        gluSphere(gluNewQuadric(), 1.5, 10, 10) 
        glPopMatrix()

    # Nose 
    glColor3f(1.0, 0.6, 0.6)
    glPushMatrix()
    glTranslatef(0, -1.5, 8) 
    gluSphere(gluNewQuadric(), 1.0, 10, 10) 
    glPopMatrix()
    
    glPopMatrix() # End Head Assembly
    glPopMatrix() # End Entire Loaf Assembly

def draw_players():
    """Loops through the players list and draws them at their current coordinates."""
    global dance_timer

    for p in players:
        glPushMatrix()
        
        # CHANGED: Now strictly checks if they won the entire game
        if p['state'] == 'game_won':
            # Victory Dance Math
            bob_offset = math.sin(dance_timer * 0.3) * 3.0
            spin_angle = dance_timer * 50.0 
            
            glTranslatef(p['x'], p['y'] + bob_offset, p['z'])
            glRotatef(spin_angle, 0, 1, 0) 
        else:
            # Normal static placement
            glTranslatef(p['x'], p['y'], p['z'])
            glRotatef(180, 0, 1, 0)
        
        draw_cat(p['color'])
        
        glPopMatrix()

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # Calculate orbiting camera using trigonometry
    x = cam_rad * math.sin(camera_angle)
    z = cam_rad * math.cos(camera_angle)
    
    # We look down the negative Z-axis, which is where our bridge will stretch
    gluLookAt(x, cam_h, z + 100,  # Eye Position
              0, 0, -400,         # Look-at Target (Deep down the bridge)
              0, 1, 0)            # Up vector

def end_turn():
    global current_turn, p1_score, p2_score, round_number, bridge_pairs, cheat_mode, trap_message
    
    if current_turn == 1:
        # Player 1 finished (won or fell), now it's Player 2's turn
        cheat_mode = False
        current_turn = 2
        players[1]['state'] = 'active'
    else:
        # Player 2 finished. Round over! Calculate points.
        p1 = players[0]
        p2 = players[1]
        
        if p1['state'] == 'won' and p2['state'] != 'won':
            p1_score += 1
        elif p2['state'] == 'won' and p1['state'] != 'won':
            p2_score += 1
            
        # Prepare for the next round
        round_number += 1

        trap_message = '' # Clear trap message at the end of round

        if round_number > MAX_ROUNDS:
            # Move both cats back to the starting platform for the finale
            players[0].update({'x': -20, 'y': 1, 'z': 0})
            players[1].update({'x': 20, 'y': 1, 'z': 0})

            # Crown the overall winner
            if p1_score > p2_score:
                players[0]['state'] = 'game_won'
                players[1]['state'] = 'idle'
            elif p2_score > p1_score:
                players[0]['state'] = 'idle'
                players[1]['state'] = 'game_won'
            else: # Draw
                players[0]['state'] = 'idle'
                players[1]['state'] = 'idle'
            return

        if bridge_pairs < 14:
            bridge_pairs += 1
        
        # Reset players back to the starting platform
        current_turn = 1
        players[0]['x'] = -20
        players[1]['x'] = 20
        for p in players:
            p['y'] = 1
            p['z'] = 0
            p['current_row'] = -1
        players[0]['state'] = 'active'
        players[1]['state'] = 'idle'
        
        # Generate a new, longer bridge
        generate_bridge()

def process_jump(player, direction):
    global bridge_pairs, powerup_message, trap_message
    powerup_message = ""
    trap_message = ""

    # Prevent using A/D if they are already on the last glass tile
    if player['current_row'] >= bridge_pairs - 1:
        return 

    # Move forward one row
    player['current_row'] += 1
    row_idx = player['current_row']
    
    start_z = -150
    gap = 80
    player['z'] = start_z - (row_idx * gap)
    
    # Normal Glass Tile Logic
    is_safe = False
    if direction == 'left':
        player['x'] = -40
        is_safe = bridge_data[row_idx]['left_safe']
        if not is_safe:
            bridge_data[row_idx]['left_broken'] = True
    else: # right
        player['x'] = 40
        is_safe = not bridge_data[row_idx]['left_safe'] 
        if not is_safe:
            bridge_data[row_idx]['right_broken'] = True

    if not is_safe:
        player['state'] = 'dead'
        player['y'] = -500 
        
        # {TRAP LOGIC}
        valid_trap_rows = []
        
        # Find all rows where BOTH glass panes are unbroken
        for i, row in enumerate(bridge_data):
            if not row['left_broken'] and not row['right_broken']:
                valid_trap_rows.append(i)
        
        # If there is at least one untouched row, pick one at random and swap 
        if valid_trap_rows:
            trap_idx = random.choice(valid_trap_rows)
            # Swap the safe path
            bridge_data[trap_idx]['left_safe'] = not bridge_data[trap_idx]['left_safe'] 
            # Set the warning message
            trap_message = f"Warning: Player {current_turn} has swapped one of the tiles before dying!"

        end_turn()
    else:
        # powerup trigger only if alive and landed on a safe tile
        powerup = bridge_data[row_idx]['powerup']
        if powerup:
            trigger_powerup(player, powerup, row_idx)
            bridge_data[row_idx]['powerup'] = None # Remove it so it disappears
        

def process_win_jump(player):
    global bridge_pairs
    
    # ONLY allow W jump if they are on the very last glass tile
    if player['current_row'] == bridge_pairs - 1:
        player['current_row'] += 1
        player['x'] = 0 # Snap to center of ending platform
        player['z'] = -150 - (player['current_row'] * 80)
        player['state'] = 'won'
        if current_turn == 1:
            generate_bridge() # Generate new bridge immediately if Player 1 wins to keep the game flowing
        end_turn()

def do_restart():
    global p1_score, p2_score, round_number, bridge_pairs, current_turn, cheat_mode, trap_message
    trap_message = ""
    powerup_message = ""
    p1_score = 0
    p2_score = 0
    round_number = 1
    bridge_pairs = 4
    current_turn = 1
    cheat_mode = False
    players[0].update({'x': -20, 'y': 1, 'z': 0, 'current_row': -1, 'state': 'active'})
    players[1].update({'x': 20,  'y': 1, 'z': 0, 'current_row': -1, 'state': 'idle'})
    generate_bridge()

def keyboardListener(key, x, y):
    global cheat_mode
    if key == b'r':
        if round_number > MAX_ROUNDS:
            do_restart()
        return

    # cheater :3
    if key == b'c' or key == b'C':
        cheat_mode = not cheat_mode
        return

    active_p = players[current_turn - 1]
    
    if active_p['state'] != 'active':
        return

    if key == b'a' or key == b'A':
        process_jump(active_p, 'left')
    elif key == b'd' or key == b'D':
        process_jump(active_p, 'right')
    elif key == b'w' or key == b'W':
        process_win_jump(active_p)


def specialKeyListener(key, x, y):
    global camera_angle, cam_h
    if key == GLUT_KEY_LEFT: camera_angle -= 0.05
    if key == GLUT_KEY_RIGHT: camera_angle += 0.05
    if key == GLUT_KEY_UP: cam_h += 10
    if key == GLUT_KEY_DOWN: cam_h -= 10

def idle():
    global dance_timer
    dance_timer += 0.05  # This number controls the speed of the animation
    glutPostRedisplay()

def showScreen():
    # GL_DEPTH_BUFFER_BIT to clear the memory every frame
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setupCamera()

    draw_lava()
    draw_starting_platform()
    end_platform_z = -150 - (bridge_pairs * 80)
    draw_ending_platform(end_platform_z)
    draw_players()
    draw_admin_eye()
    
    for row in bridge_data:
        z_pos = row['z']
        
        # Left Pane: Pass row['left_safe']
        draw_glass_pane(-40, z_pos, row['left_broken'], row['left_safe']) 
        
        # Right Pane: Right is safe if left is NOT safe (not row['left_safe'])
        draw_glass_pane(40, z_pos, row['right_broken'], not row['left_safe'])

        # Draw Powerup Orbs
        if row['powerup']:
            glPushMatrix()
            # Make it hover smoothly in the center
            hover_y = 5 + math.sin(dance_timer * 0.02) * 2.0
            glTranslatef(0, hover_y, z_pos)
            
            if row['powerup'] == 'jump':
                glColor3f(0.0, 1.0, 0.0) # Green orb for Jump
            elif row['powerup'] == 'rock':
                glColor3f(0.6, 0.6, 0.6) # Grey orb for Rock
                
            glutSolidSphere(4, 15, 15)
            glPopMatrix()

    # HUD 
    draw_text(10, 770, f"Turn: Player {current_turn} | Round: {round_number} | Tiles: {bridge_pairs}")
    draw_text(10, 740, f"Score -> P1 (Orange): {p1_score}  |  P2 (White): {p2_score}")

    if powerup_message:
        draw_text(10, 650, powerup_message, color=(0.2, 1.0, 0.2)) # Green text for powerup messages

    # Draw the Trap Warning in Red
    if trap_message:
        draw_text(10, 680, trap_message, color=(1.0, 0.2, 0.2)) # Red text for trap warnings

    if round_number > MAX_ROUNDS:
        if p1_score > p2_score:
            msg = f"Game Over! Player 1 Wins!  {p1_score} - {p2_score}"
        elif p2_score > p1_score:
            msg = f"Game Over! Player 2 Wins!  {p2_score} - {p1_score}"
        else:
            msg = f"Game Over! Draw!  {p1_score} - {p2_score}"
        draw_text(10, 710, msg)

    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Squid Game: Glass Bridge")
    glEnable(GL_DEPTH_TEST)

    generate_bridge() # Generate the logic for round 1

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()