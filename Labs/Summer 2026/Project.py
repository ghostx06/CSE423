# cse 423 final project: infinite rush
# group members:
# member 1 (rafa): game physics, movement and camera
# member 2 (sabbir): road track, scenery and spawning
# member 3 (sunehra): character model, collisions and hud

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

# window settings
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 750
WINDOW_TITLE = b"Infinite Rush - 3D Endless Runner"

# game states
STATE_MENU = 0
STATE_INSTRUCTIONS = 1
STATE_PLAYING = 2
STATE_PAUSED = 3
STATE_GAME_OVER = 4

# lane positions along x axis
LANE_WIDTH = 45.0
LANE_LEFT = -LANE_WIDTH     # -45.0
LANE_CENTER = 0.0           # 0.0
LANE_RIGHT = LANE_WIDTH     # 45.0
LANES = [LANE_LEFT, LANE_CENTER, LANE_RIGHT]
TRACK_HALF_WIDTH = 75.0

# track and environment colors
TRACK_COLOR = (0.12, 0.14, 0.18)
CURB_COLOR = (0.8, 0.2, 0.2)
LANE_MARKER_COLOR = (0.9, 0.9, 0.9)
GROUND_COLOR = (0.08, 0.10, 0.12)

# player physics and gameplay settings
MAX_LIVES = 3
INVULNERABLE_TIME = 2.0
GRAVITY = -200.0
JUMP_SPEED = 92.0
SLIDE_DURATION = 0.8
LANE_SWITCH_SPEED = 12.0
PLAYER_HEIGHT_STAND = 28.0
PLAYER_HEIGHT_SLIDE = 13.0

# player colors
PLAYER_SHIRT_COLOR = (0.1, 0.7, 0.9)
PLAYER_PANTS_COLOR = (0.15, 0.18, 0.22)
PLAYER_HEAD_COLOR = (0.2, 0.2, 0.25)
PLAYER_VISOR_COLOR = (1.0, 0.8, 0.0)

# speed settings
INITIAL_SPEED = 150.0
MAX_SPEED = 360.0
SPEED_INCREASE_RATE = 2.0
SLOWMO_FACTOR = 0.55

# obstacle types and dimensions
OBSTACLE_GROUND = 0      # jump over
OBSTACLE_OVERHEAD = 1    # slide under
OBSTACLE_BLOCK = 2       # switch lane

HURDLE_HEIGHT = 10.0
HURDLE_WIDTH = 34.0
HURDLE_DEPTH = 4.0
HURDLE_COLOR = (1.0, 0.75, 0.0)

OVERHEAD_HEIGHT = 26.0
OVERHEAD_WIDTH = 38.0
OVERHEAD_COLOR = (0.9, 0.2, 0.2)

BLOCK_HEIGHT = 44.0
BLOCK_WIDTH = 36.0
BLOCK_DEPTH = 16.0
BLOCK_COLOR = (0.8, 0.25, 0.1)

OBS_SPAWN_MIN_DIST = 140.0
OBS_SPAWN_MAX_DIST = 200.0

# collectible types and settings
COLLECTIBLE_COIN = 0
COLLECTIBLE_MAGNET = 1
COLLECTIBLE_SLOWMO = 2

COIN_SCORE = 10
COIN_COLOR = (1.0, 0.85, 0.1)
MAGNET_DURATION = 10.0
MAGNET_RADIUS = 160.0
MAGNET_COLOR = (0.2, 0.7, 1.0)
SLOWMO_DURATION = 8.0
SLOWMO_COLOR = (0.85, 0.2, 0.9)
POWERUP_SPAWN_CHANCE = 0.20

# camera settings
CAMERA_FOV = 65.0
CAMERA_NEAR = 1.0
CAMERA_FAR = 1200.0
CAM_3RD_HEIGHT = 50.0
CAM_3RD_DIST = 75.0
CAM_3RD_LOOK_AHEAD = -120.0

# game state variables
current_state = STATE_MENU
score = 0
coins_count = 0
distance_travelled = 0.0
lives = MAX_LIVES
game_over = False
paused = False
cheat_mode = False
first_person = False

# time and speed tracking
last_time = time.time()
current_speed = INITIAL_SPEED
speed_multiplier = 1.0

# player position and animation state
player_lane = 1          # 0: left, 1: center, 2: right
player_x = LANE_CENTER
player_y = 0.0
player_vy = 0.0
is_jumping = False
is_sliding = False
slide_timer = 0.0
invulnerable_timer = 0.0
run_animation_timer = 0.0

# active powerup timers
magnet_timer = 0.0
slowmo_timer = 0.0

# lists for scene objects
track_lines = []
obstacles = []
collectibles = []
scenery = []

# glu quadric object for drawing spheres and cylinders
quadric = None


# member 1 (rafa): game physics, movement and camera

# reset all game stats back to starting values
def reset_game():
    global score, coins_count, distance_travelled, lives, game_over, paused
    global current_speed, speed_multiplier, player_lane, player_x, player_y
    global player_vy, is_jumping, is_sliding, slide_timer, invulnerable_timer
    global magnet_timer, slowmo_timer, last_time, run_animation_timer, current_state

    score = 0
    coins_count = 0
    distance_travelled = 0.0
    lives = MAX_LIVES
    game_over = False
    paused = False
    current_state = STATE_PLAYING

    current_speed = INITIAL_SPEED
    speed_multiplier = 1.0

    player_lane = 1
    player_x = LANE_CENTER
    player_y = 0.0
    player_vy = 0.0
    is_jumping = False
    is_sliding = False
    slide_timer = 0.0
    invulnerable_timer = 0.0
    run_animation_timer = 0.0

    magnet_timer = 0.0
    slowmo_timer = 0.0

    last_time = time.time()
    init_entities()
    print("Game Reset! Starting new run...")


# autonomous cheat mode dodge logic
def update_cheat_mode(dt):
    global player_lane, is_jumping, player_vy, is_sliding, slide_timer

    # find obstacles close ahead of player
    approaching = []
    for obs in obstacles:
        if not obs['hit'] and (-160.0 <= obs['z'] <= -15.0):
            approaching.append(obs)

    hazard_in_lane = None
    for obs in approaching:
        if obs['lane'] == player_lane:
            hazard_in_lane = obs
            break

    if hazard_in_lane:
        h_type = hazard_in_lane['type']
        if h_type == OBSTACLE_GROUND:
            # jump over ground hurdle
            if not is_jumping:
                is_jumping = True
                player_vy = JUMP_SPEED
        elif h_type == OBSTACLE_OVERHEAD:
            # slide under overhead bar
            if not is_sliding and not is_jumping:
                is_sliding = True
                slide_timer = SLIDE_DURATION
        else:
            # find all lanes that have obstacles ahead
            blocked_lanes = []
            for obs in approaching:
                if obs['lane'] not in blocked_lanes:
                    blocked_lanes.append(obs['lane'])

            # find open lanes with no obstacles
            safe_lanes = []
            for l in [0, 1, 2]:
                if l not in blocked_lanes:
                    safe_lanes.append(l)

            if len(safe_lanes) > 0:
                # pick the closest open lane to switch to
                safe_lanes.sort(key=lambda l: abs(l - player_lane))
                player_lane = safe_lanes[0]
            else:
                for obs in approaching:
                    if obs['type'] == OBSTACLE_GROUND:
                        player_lane = obs['lane']
                        if not is_jumping:
                            is_jumping = True
                            player_vy = JUMP_SPEED
                        break
                    elif obs['type'] == OBSTACLE_OVERHEAD:
                        player_lane = obs['lane']
                        if not is_sliding:
                            is_sliding = True
                            slide_timer = SLIDE_DURATION
                        break


# setup camera view for 3d world
def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = float(WINDOW_WIDTH) / float(WINDOW_HEIGHT if WINDOW_HEIGHT > 0 else 1)
    gluPerspective(CAMERA_FOV, aspect, CAMERA_NEAR, CAMERA_FAR)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        # first person camera at player eye height
        eye_y = player_y + (PLAYER_HEIGHT_SLIDE if is_sliding else PLAYER_HEIGHT_STAND)
        gluLookAt(player_x, eye_y, -5.0,
                  player_x, eye_y, -250.0,
                  0.0, 1.0, 0.0)
    else:
        # third person follow camera
        eye_x = player_x * 0.4
        eye_y = CAM_3RD_HEIGHT + (player_y * 0.3)
        eye_z = CAM_3RD_DIST
        gluLookAt(eye_x, eye_y, eye_z,
                  player_x * 0.2, 18.0, CAM_3RD_LOOK_AHEAD,
                  0.0, 1.0, 0.0)


# main gameplay update loop
def update_game(dt):
    global score, distance_travelled, current_speed, speed_multiplier
    global player_x, player_y, player_vy, is_jumping, is_sliding, slide_timer
    global invulnerable_timer, magnet_timer, slowmo_timer, run_animation_timer

    if game_over or paused or current_state != STATE_PLAYING:
        return

    # calculate effective speed with slow motion powerup
    speed_factor = SLOWMO_FACTOR if (slowmo_timer > 0.0) else 1.0
    effective_speed = current_speed * speed_factor
    speed_multiplier = effective_speed / INITIAL_SPEED

    # gradually increase base speed over time
    current_speed = min(MAX_SPEED, current_speed + (SPEED_INCREASE_RATE * dt))

    # score based on distance run
    dist_step = (effective_speed * dt) * 0.1
    distance_travelled += dist_step
    score += int(dist_step * 0.5)

    # count down powerup and invulnerability timers
    if magnet_timer > 0.0:
        magnet_timer = max(0.0, magnet_timer - dt)
    if slowmo_timer > 0.0:
        slowmo_timer = max(0.0, slowmo_timer - dt)
    if invulnerable_timer > 0.0:
        invulnerable_timer = max(0.0, invulnerable_timer - dt)

    if cheat_mode:
        update_cheat_mode(dt)

    # smooth lane transition
    target_x = LANES[player_lane]
    player_x += (target_x - player_x) * min(1.0, LANE_SWITCH_SPEED * dt)

    # jump physics
    if is_jumping:
        player_y += player_vy * dt
        player_vy += GRAVITY * dt
        if player_y <= 0.0:
            player_y = 0.0
            player_vy = 0.0
            is_jumping = False

    # slide timer
    if is_sliding:
        slide_timer -= dt
        if slide_timer <= 0.0:
            is_sliding = False

    # running animation cycle
    run_animation_timer = (run_animation_timer + (effective_speed * 0.06 * dt)) % (2.0 * math.pi)

    # move and recycle world objects
    recycle_world(dt, effective_speed)

    # check collisions
    check_collisions()


# animation callback with delta time calculation
def animate():
    global last_time

    current_t = time.time()
    dt = current_t - last_time
    last_time = current_t
    dt = min(dt, 0.05)

    if current_state == STATE_PLAYING and not paused and not game_over:
        update_game(dt)

    glutPostRedisplay()


# keyboard callback for normal keys
def keyboard_listener(key, x, y):
    global current_state, paused, game_over, cheat_mode, first_person
    global player_lane, is_jumping, player_vy, is_sliding, slide_timer

    # restart game
    if key in (b'r', b'R'):
        if current_state in (STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER):
            reset_game()
            return

    # go back to main menu
    if key in (b'm', b'M'):
        current_state = STATE_MENU
        return

    # instructions toggle
    if key in (b'i', b'I'):
        if current_state == STATE_MENU:
            current_state = STATE_INSTRUCTIONS
        elif current_state == STATE_INSTRUCTIONS:
            current_state = STATE_MENU
        return

    # menu screen controls
    if current_state == STATE_MENU:
        if key in (b' ', b'\r', b'\n', b's', b'S'):
            reset_game()
            return
        elif key in (b'\x1b', b'q', b'Q'):
            glutLeaveMainLoop()
            return

    # instructions screen controls
    if current_state == STATE_INSTRUCTIONS:
        if key in (b'\x1b', b' ', b'\r', b'\n', b'b', b'B'):
            current_state = STATE_MENU
            return

    # restart from game over screen
    if current_state == STATE_GAME_OVER:
        if key in (b' ', b'\r', b'\n'):
            reset_game()
            return

    # playing controls
    if current_state == STATE_PLAYING:
        if key in (b'a', b'A'):
            if player_lane > 0:
                player_lane -= 1
        elif key in (b'd', b'D'):
            if player_lane < 2:
                player_lane += 1
        elif key in (b' ', b'w', b'W'):
            if not is_jumping and not is_sliding:
                is_jumping = True
                player_vy = JUMP_SPEED
        elif key in (b's', b'S'):
            if not is_sliding and not is_jumping:
                is_sliding = True
                slide_timer = SLIDE_DURATION
        elif key in (b'c', b'C'):
            cheat_mode = not cheat_mode
            print(f"Cheat Mode: {'ON' if cheat_mode else 'OFF'}")
        elif key in (b'f', b'F', b'v', b'V'):
            first_person = not first_person
            print(f"Camera: {'First Person' if first_person else 'Third Person'}")
        elif key in (b'p', b'P', b'\x1b'):
            paused = not paused
            current_state = STATE_PAUSED if paused else STATE_PLAYING

    elif current_state == STATE_PAUSED:
        if key in (b'p', b'P', b'\x1b', b' '):
            paused = False
            current_state = STATE_PLAYING

    glutPostRedisplay()


# keyboard callback for arrow keys
def special_key_listener(key, x, y):
    global player_lane, is_jumping, player_vy, is_sliding, slide_timer

    if current_state == STATE_PLAYING and not paused and not game_over:
        if key == GLUT_KEY_LEFT:
            if player_lane > 0:
                player_lane -= 1
        elif key == GLUT_KEY_RIGHT:
            if player_lane < 2:
                player_lane += 1
        elif key == GLUT_KEY_UP:
            if not is_jumping and not is_sliding:
                is_jumping = True
                player_vy = JUMP_SPEED
        elif key == GLUT_KEY_DOWN:
            if not is_sliding and not is_jumping:
                is_sliding = True
                slide_timer = SLIDE_DURATION

    glutPostRedisplay()


# member 2 (sabbir): road track, scenery and spawning

# setup all initial track markers, obstacles, and roadside scenery
def init_entities():
    global track_lines, obstacles, collectibles, scenery

    # dashed line markers along the road
    track_lines = []
    for z in range(-700, 100, 35):
        track_lines.append(float(z))

    # side buildings, lamps, and trees
    scenery = []
    for z in range(-700, 100, 50):
        # left side objects
        scenery.append({
            'x': -TRACK_HALF_WIDTH - random.uniform(25.0, 60.0),
            'z': float(z) + random.uniform(-10.0, 10.0),
            'type': random.choice(['tree', 'lamp', 'building']),
            'height': random.uniform(40.0, 100.0),
            'color': random.choice([(0.18, 0.22, 0.30), (0.12, 0.18, 0.25), (0.22, 0.18, 0.28)])
        })
        # right side objects
        scenery.append({
            'x': TRACK_HALF_WIDTH + random.uniform(25.0, 60.0),
            'z': float(z) + random.uniform(-10.0, 10.0),
            'type': random.choice(['tree', 'lamp', 'building']),
            'height': random.uniform(40.0, 100.0),
            'color': random.choice([(0.18, 0.22, 0.30), (0.12, 0.18, 0.25), (0.22, 0.18, 0.28)])
        })

    # spawn initial obstacles ahead
    obstacles = []
    next_z = -180.0
    for _ in range(5):
        spawn_obstacle(next_z)
        next_z -= random.uniform(OBS_SPAWN_MIN_DIST, OBS_SPAWN_MAX_DIST)

    # spawn initial coins and powerups
    collectibles = []
    next_coin_z = -100.0
    for _ in range(7):
        spawn_collectible(next_coin_z)
        next_coin_z -= random.uniform(90.0, 150.0)


# generate obstacle layouts ensuring at least one lane is passable
def spawn_obstacle(z_pos):
    pattern = random.choice(['single', 'single', 'double_jump', 'double_slide', 'double_switch'])
    lanes = [0, 1, 2]
    random.shuffle(lanes)

    if pattern == 'single':
        lane = lanes[0]
        obs_type = random.choice([OBSTACLE_GROUND, OBSTACLE_OVERHEAD, OBSTACLE_BLOCK])
        obstacles.append({'lane': lane, 'x': LANES[lane], 'z': z_pos, 'type': obs_type, 'hit': False})
    elif pattern == 'double_switch':
        obstacles.append({'lane': lanes[0], 'x': LANES[lanes[0]], 'z': z_pos, 'type': OBSTACLE_BLOCK, 'hit': False})
        obstacles.append({'lane': lanes[1], 'x': LANES[lanes[1]], 'z': z_pos, 'type': random.choice([OBSTACLE_GROUND, OBSTACLE_OVERHEAD]), 'hit': False})
    elif pattern == 'double_jump':
        obstacles.append({'lane': lanes[0], 'x': LANES[lanes[0]], 'z': z_pos, 'type': OBSTACLE_GROUND, 'hit': False})
        obstacles.append({'lane': lanes[1], 'x': LANES[lanes[1]], 'z': z_pos, 'type': OBSTACLE_GROUND, 'hit': False})
    elif pattern == 'double_slide':
        obstacles.append({'lane': lanes[0], 'x': LANES[lanes[0]], 'z': z_pos, 'type': OBSTACLE_OVERHEAD, 'hit': False})
        obstacles.append({'lane': lanes[1], 'x': LANES[lanes[1]], 'z': z_pos, 'type': OBSTACLE_OVERHEAD, 'hit': False})


# spawn coins or powerup orbs
def spawn_collectible(z_pos):
    # chance to spawn a powerup instead of regular coins
    if random.random() < POWERUP_SPAWN_CHANCE:
        p_type = random.choice([COLLECTIBLE_MAGNET, COLLECTIBLE_SLOWMO])
        lane = random.choice([0, 1, 2])
        collectibles.append({
            'lane': lane,
            'x': LANES[lane],
            'y': 14.0,
            'z': z_pos,
            'type': p_type,
            'rot': 0.0,
            'collected': False
        })
        return

    # spawn a line of 3 coins in one lane
    lane = random.choice([0, 1, 2])
    for i in range(3):
        collectibles.append({
            'lane': lane,
            'x': LANES[lane],
            'y': 12.0,
            'z': z_pos - (i * 20.0),
            'type': COLLECTIBLE_COIN,
            'rot': random.uniform(0.0, 360.0),
            'collected': False
        })


# move world objects toward player and recycle when they pass behind
def recycle_world(dt, effective_speed):
    # move and recycle track lines
    for i in range(len(track_lines)):
        track_lines[i] += effective_speed * dt
        if track_lines[i] > 80.0:
            min_z = min(track_lines)
            track_lines[i] = min_z - 35.0

    # move and recycle obstacles
    min_obs_z = -200.0
    for obs in obstacles:
        obs['z'] += effective_speed * dt
        if obs['z'] < min_obs_z:
            min_obs_z = obs['z']

    for obs in obstacles:
        if obs['z'] > 50.0:
            obs['z'] = min_obs_z - random.uniform(OBS_SPAWN_MIN_DIST, OBS_SPAWN_MAX_DIST)
            obs['lane'] = random.choice([0, 1, 2])
            obs['x'] = LANES[obs['lane']]
            obs['type'] = random.choice([OBSTACLE_GROUND, OBSTACLE_OVERHEAD, OBSTACLE_BLOCK])
            obs['hit'] = False
            min_obs_z = obs['z']

    # move and recycle collectibles
    min_coin_z = -150.0
    for c in collectibles:
        c['z'] += effective_speed * dt
        c['rot'] = (c['rot'] + 150.0 * dt) % 360.0
        if c['z'] < min_coin_z:
            min_coin_z = c['z']

    for c in collectibles:
        if c['z'] > 50.0 or (c['collected'] and c['z'] > 15.0):
            c['z'] = min_coin_z - random.uniform(50.0, 110.0)
            c['lane'] = random.choice([0, 1, 2])
            c['x'] = LANES[c['lane']]
            if random.random() < POWERUP_SPAWN_CHANCE:
                c['type'] = random.choice([COLLECTIBLE_MAGNET, COLLECTIBLE_SLOWMO])
            else:
                c['type'] = COLLECTIBLE_COIN
            c['collected'] = False
            min_coin_z = c['z']

    # move and recycle roadside scenery
    min_scenery_z = -300.0
    for sc in scenery:
        sc['z'] += effective_speed * dt
        if sc['z'] < min_scenery_z:
            min_scenery_z = sc['z']

    for sc in scenery:
        if sc['z'] > 70.0:
            sc['z'] = min_scenery_z - random.uniform(40.0, 70.0)
            min_scenery_z = sc['z']


# draw road floor, curbs, and dashed lane dividers
def draw_track():
    # road floor
    glColor3f(*TRACK_COLOR)
    glBegin(GL_QUADS)
    glVertex3f(-TRACK_HALF_WIDTH, 0.0, -800.0)
    glVertex3f(TRACK_HALF_WIDTH, 0.0, -800.0)
    glVertex3f(TRACK_HALF_WIDTH, 0.0, 60.0)
    glVertex3f(-TRACK_HALF_WIDTH, 0.0, 60.0)
    glEnd()

    # red curb borders
    glLineWidth(3.0)
    glColor3f(*CURB_COLOR)
    glBegin(GL_LINES)
    glVertex3f(-TRACK_HALF_WIDTH, 1.0, -800.0)
    glVertex3f(-TRACK_HALF_WIDTH, 1.0, 60.0)
    glVertex3f(TRACK_HALF_WIDTH, 1.0, -800.0)
    glVertex3f(TRACK_HALF_WIDTH, 1.0, 60.0)
    glEnd()

    # white lane dash lines
    divider_x1 = -LANE_WIDTH / 2.0  # -22.5
    divider_x2 = LANE_WIDTH / 2.0   # 22.5

    glColor3f(*LANE_MARKER_COLOR)
    glBegin(GL_QUADS)
    for z in track_lines:
        glVertex3f(divider_x1 - 1.0, 0.2, z - 10.0)
        glVertex3f(divider_x1 + 1.0, 0.2, z - 10.0)
        glVertex3f(divider_x1 + 1.0, 0.2, z + 10.0)
        glVertex3f(divider_x1 - 1.0, 0.2, z + 10.0)

        glVertex3f(divider_x2 - 1.0, 0.2, z - 10.0)
        glVertex3f(divider_x2 + 1.0, 0.2, z - 10.0)
        glVertex3f(divider_x2 + 1.0, 0.2, z + 10.0)
        glVertex3f(divider_x2 - 1.0, 0.2, z + 10.0)
    glEnd()


# draw terrain and background roadside props
def draw_environment():
    global quadric
    if quadric is None:
        quadric = gluNewQuadric()

    # ground plane
    glColor3f(*GROUND_COLOR)
    glBegin(GL_QUADS)
    glVertex3f(-500.0, -1.0, -850.0)
    glVertex3f(500.0, -1.0, -850.0)
    glVertex3f(500.0, -1.0, 80.0)
    glVertex3f(-500.0, -1.0, 80.0)
    glEnd()

    # roadside trees, lamp posts, and buildings
    for sc in scenery:
        glPushMatrix()
        glTranslatef(sc['x'], 0.0, sc['z'])

        if sc['type'] == 'tree':
            # trunk
            glColor3f(0.4, 0.25, 0.15)
            glPushMatrix()
            glRotatef(-90.0, 1.0, 0.0, 0.0)
            gluCylinder(quadric, 3.0, 2.5, 20.0, 8, 2)
            glPopMatrix()

            # leaves sphere
            glColor3f(0.15, 0.55, 0.25)
            glPushMatrix()
            glTranslatef(0.0, 20.0, 0.0)
            gluSphere(quadric, 12.0, 10, 10)
            glPopMatrix()

        elif sc['type'] == 'lamp':
            # post
            glColor3f(0.4, 0.45, 0.5)
            glPushMatrix()
            glRotatef(-90.0, 1.0, 0.0, 0.0)
            gluCylinder(quadric, 1.5, 1.2, 45.0, 6, 2)
            glPopMatrix()

            # glowing bulb
            glColor3f(1.0, 0.9, 0.2)
            glPushMatrix()
            glTranslatef(0.0, 46.0, 0.0)
            gluSphere(quadric, 4.0, 8, 8)
            glPopMatrix()

        elif sc['type'] == 'building':
            glColor3f(*sc['color'])
            glPushMatrix()
            glTranslatef(0.0, sc['height'] / 2.0, 0.0)
            glScalef(35.0, sc['height'], 35.0)
            glutSolidCube(1.0)
            glPopMatrix()

        glPopMatrix()


# member 3 (sunehra): character model, collisions and hud

# aabb 3d bounding box collision check
def check_collisions():
    global lives, score, coins_count, invulnerable_timer, game_over, current_state
    global magnet_timer, slowmo_timer

    # player bounding box bounds
    p_min_x = player_x - 12.0
    p_max_x = player_x + 12.0
    p_min_y = player_y
    p_max_y = player_y + (PLAYER_HEIGHT_SLIDE if is_sliding else PLAYER_HEIGHT_STAND)
    p_min_z = -6.0
    p_max_z = 6.0

    # check obstacle collisions if player is not currently invulnerable
    if invulnerable_timer <= 0.0 and not game_over:
        for obs in obstacles:
            if obs['hit']:
                continue

            # bounding box based on obstacle type
            if obs['type'] == OBSTACLE_GROUND:
                o_min_x = obs['x'] - (HURDLE_WIDTH / 2.0)
                o_max_x = obs['x'] + (HURDLE_WIDTH / 2.0)
                o_min_y = 0.0
                o_max_y = HURDLE_HEIGHT
                o_min_z = obs['z'] - (HURDLE_DEPTH / 2.0)
                o_max_z = obs['z'] + (HURDLE_DEPTH / 2.0)
            elif obs['type'] == OBSTACLE_OVERHEAD:
                o_min_x = obs['x'] - (OVERHEAD_WIDTH / 2.0)
                o_max_x = obs['x'] + (OVERHEAD_WIDTH / 2.0)
                o_min_y = 14.0
                o_max_y = 35.0
                o_min_z = obs['z'] - 6.0
                o_max_z = obs['z'] + 6.0
            else:  # full block
                o_min_x = obs['x'] - (BLOCK_WIDTH / 2.0)
                o_max_x = obs['x'] + (BLOCK_WIDTH / 2.0)
                o_min_y = 0.0
                o_max_y = BLOCK_HEIGHT
                o_min_z = obs['z'] - (BLOCK_DEPTH / 2.0)
                o_max_z = obs['z'] + (BLOCK_DEPTH / 2.0)

            # overlap check across all 3 axes
            if (p_min_x <= o_max_x and p_max_x >= o_min_x and
                p_min_y <= o_max_y and p_max_y >= o_min_y and
                p_min_z <= o_max_z and p_max_z >= o_min_z):
                
                obs['hit'] = True
                lives -= 1
                invulnerable_timer = INVULNERABLE_TIME
                print(f"Hit obstacle! Lives remaining: {lives}")
                if lives <= 0:
                    lives = 0
                    game_over = True
                    current_state = STATE_GAME_OVER
                    print("Game Over!")
                break

    # check collectible items
    for c in collectibles:
        if c['collected']:
            continue

        # magnet attracts coins toward the player
        if magnet_timer > 0.0 and c['type'] == COLLECTIBLE_COIN:
            dist = math.hypot(player_x - c['x'], c['z'])
            if dist < MAGNET_RADIUS:
                c['x'] += (player_x - c['x']) * 0.18
                c['z'] += (0.0 - c['z']) * 0.18

        c_min_x, c_max_x = c['x'] - 12.0, c['x'] + 12.0
        c_min_y, c_max_y = c['y'] - 12.0, c['y'] + 12.0
        c_min_z, c_max_z = c['z'] - 12.0, c['z'] + 12.0

        if (p_min_x <= c_max_x and p_max_x >= c_min_x and
            p_min_y <= c_max_y and p_max_y >= c_min_y and
            p_min_z <= c_max_z and p_max_z >= c_min_z):

            c['collected'] = True
            if c['type'] == COLLECTIBLE_COIN:
                score += COIN_SCORE
                coins_count += 1
            elif c['type'] == COLLECTIBLE_MAGNET:
                magnet_timer = MAGNET_DURATION
                score += 30
                print("Magnet activated!")
            elif c['type'] == COLLECTIBLE_SLOWMO:
                slowmo_timer = SLOWMO_DURATION
                score += 30
                print("Slow Motion activated!")


# draw animated 3d player model
def draw_player():
    global quadric
    if quadric is None:
        quadric = gluNewQuadric()

    # blink when invulnerable after taking damage
    if invulnerable_timer > 0.0 and int(time.time() * 12) % 2 == 0:
        return

    glPushMatrix()
    glTranslatef(player_x, player_y, 0.0)

    # limb swing angles
    leg_angle = math.sin(run_animation_timer) * 35.0
    arm_angle = math.cos(run_animation_timer) * 35.0

    if is_sliding:
        # tilted low sliding pose
        glTranslatef(0.0, 5.0, 0.0)
        glRotatef(30.0, 1.0, 0.0, 0.0)

        glColor3f(*PLAYER_SHIRT_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 4.0, 0.0)
        glScalef(14.0, 10.0, 12.0)
        glutSolidCube(1.0)
        glPopMatrix()

        glColor3f(*PLAYER_HEAD_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 12.0, 2.0)
        gluSphere(quadric, 5.5, 10, 10)
        glColor3f(*PLAYER_VISOR_COLOR)
        glTranslatef(0.0, 1.0, -4.5)
        glScalef(7.0, 2.5, 2.0)
        glutSolidCube(1.0)
        glPopMatrix()

    elif is_jumping:
        # torso
        glColor3f(*PLAYER_SHIRT_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 18.0, 0.0)
        glScalef(14.0, 16.0, 10.0)
        glutSolidCube(1.0)
        glPopMatrix()

        # head and visor
        glColor3f(*PLAYER_HEAD_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 29.0, 0.0)
        gluSphere(quadric, 6.0, 12, 12)
        glColor3f(*PLAYER_VISOR_COLOR)
        glTranslatef(0.0, 1.0, -5.0)
        glScalef(8.0, 3.0, 2.0)
        glutSolidCube(1.0)
        glPopMatrix()

        # tucked legs for jump
        glColor3f(*PLAYER_PANTS_COLOR)
        # left leg
        glPushMatrix()
        glTranslatef(-4.5, 12.0, 0.0)
        glRotatef(25.0, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 3.0, 2.0, 10.0, 6, 2)
        glPopMatrix()

        # right leg
        glPushMatrix()
        glTranslatef(4.5, 12.0, 0.0)
        glRotatef(25.0, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 3.0, 2.0, 10.0, 6, 2)
        glPopMatrix()

        # raised arms for jump
        glColor3f(*PLAYER_SHIRT_COLOR)
        # left arm
        glPushMatrix()
        glTranslatef(-9.0, 23.0, 0.0)
        glRotatef(-40.0, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 2.2, 1.8, 10.0, 6, 2)
        glPopMatrix()

        # right arm
        glPushMatrix()
        glTranslatef(9.0, 23.0, 0.0)
        glRotatef(-40.0, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 2.2, 1.8, 10.0, 6, 2)
        glPopMatrix()

    else:
        # torso
        glColor3f(*PLAYER_SHIRT_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 18.0, 0.0)
        glScalef(14.0, 16.0, 10.0)
        glutSolidCube(1.0)
        glPopMatrix()

        # head and visor
        glColor3f(*PLAYER_HEAD_COLOR)
        glPushMatrix()
        glTranslatef(0.0, 29.0, 0.0)
        gluSphere(quadric, 6.0, 12, 12)
        glColor3f(*PLAYER_VISOR_COLOR)
        glTranslatef(0.0, 1.0, -5.0)
        glScalef(8.0, 3.0, 2.0)
        glutSolidCube(1.0)
        glPopMatrix()

        # left leg
        glColor3f(*PLAYER_PANTS_COLOR)
        glPushMatrix()
        glTranslatef(-4.5, 10.0, 0.0)
        glRotatef(leg_angle, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 3.0, 2.0, 12.0, 6, 2)
        glPopMatrix()

        # right leg
        glPushMatrix()
        glTranslatef(4.5, 10.0, 0.0)
        glRotatef(-leg_angle, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 3.0, 2.0, 12.0, 6, 2)
        glPopMatrix()

        # left arm
        glColor3f(*PLAYER_SHIRT_COLOR)
        glPushMatrix()
        glTranslatef(-9.0, 23.0, 0.0)
        glRotatef(-arm_angle, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 2.2, 1.8, 10.0, 6, 2)
        glPopMatrix()

        # right arm
        glPushMatrix()
        glTranslatef(9.0, 23.0, 0.0)
        glRotatef(arm_angle, 1.0, 0.0, 0.0)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        gluCylinder(quadric, 2.2, 1.8, 10.0, 6, 2)
        glPopMatrix()

    glPopMatrix()


# draw hurdles, overhead barriers, and blockades
def draw_obstacles():
    global quadric
    if quadric is None:
        quadric = gluNewQuadric()

    for obs in obstacles:
        glPushMatrix()
        glTranslatef(obs['x'], 0.0, obs['z'])

        if obs['type'] == OBSTACLE_GROUND:
            # low ground hurdle
            glColor3f(*HURDLE_COLOR)
            glPushMatrix()
            glTranslatef(0.0, HURDLE_HEIGHT / 2.0, 0.0)
            glScalef(HURDLE_WIDTH, HURDLE_HEIGHT, HURDLE_DEPTH)
            glutSolidCube(1.0)
            glPopMatrix()

        elif obs['type'] == OBSTACLE_OVERHEAD:
            # overhead barrier with side posts
            glColor3f(0.4, 0.45, 0.5)
            glPushMatrix()
            glTranslatef(-18.0, 0.0, 0.0)
            glRotatef(-90.0, 1.0, 0.0, 0.0)
            gluCylinder(quadric, 2.0, 2.0, 34.0, 6, 2)
            glPopMatrix()

            glPushMatrix()
            glTranslatef(18.0, 0.0, 0.0)
            glRotatef(-90.0, 1.0, 0.0, 0.0)
            gluCylinder(quadric, 2.0, 2.0, 34.0, 6, 2)
            glPopMatrix()

            # top crossbar
            glColor3f(*OVERHEAD_COLOR)
            glPushMatrix()
            glTranslatef(0.0, OVERHEAD_HEIGHT, 0.0)
            glScalef(OVERHEAD_WIDTH, 8.0, 6.0)
            glutSolidCube(1.0)
            glPopMatrix()

        else:
            # tall full lane blockade
            glColor3f(*BLOCK_COLOR)
            glPushMatrix()
            glTranslatef(0.0, BLOCK_HEIGHT / 2.0, 0.0)
            glScalef(BLOCK_WIDTH, BLOCK_HEIGHT, BLOCK_DEPTH)
            glutSolidCube(1.0)
            glPopMatrix()

        glPopMatrix()


# draw spinning coins and powerups
def draw_collectibles():
    global quadric
    if quadric is None:
        quadric = gluNewQuadric()

    for c in collectibles:
        if c['collected']:
            continue

        glPushMatrix()
        glTranslatef(c['x'], c['y'], c['z'])
        glRotatef(c['rot'], 0.0, 1.0, 0.0)

        if c['type'] == COLLECTIBLE_COIN:
            # gold coin disc
            glColor3f(*COIN_COLOR)
            glPushMatrix()
            glRotatef(90.0, 1.0, 0.0, 0.0)
            gluCylinder(quadric, 6.0, 6.0, 2.0, 10, 1)
            gluDisk(quadric, 0.0, 6.0, 10, 1)
            glTranslatef(0.0, 0.0, 2.0)
            gluDisk(quadric, 0.0, 6.0, 10, 1)
            glPopMatrix()

        elif c['type'] == COLLECTIBLE_MAGNET:
            # blue magnet orb
            glColor3f(*MAGNET_COLOR)
            gluSphere(quadric, 7.5, 10, 10)

        elif c['type'] == COLLECTIBLE_SLOWMO:
            # purple slowmo orb
            glColor3f(*SLOWMO_COLOR)
            gluSphere(quadric, 7.5, 10, 10)

        glPopMatrix()


# switch to 2d orthographic view for drawing ui and hud
def set_ortho():
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()


# restore 3d perspective projection
def restore_perspective():
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)


# draw text strings using glut bitmap fonts
def draw_text(x, y, text_string, font=GLUT_BITMAP_HELVETICA_18):
    glRasterPos2f(x, y)
    for ch in text_string:
        glutBitmapCharacter(font, ord(ch))


# helper to draw filled rectangle with outline border
def draw_button_box(x1, y1, x2, y2, fill_color, border_color):
    glColor3f(*fill_color)
    glBegin(GL_QUADS)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()

    glLineWidth(2.0)
    glColor3f(*border_color)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()


# in-game hud display
def draw_hud():
    # top banner bar
    draw_button_box(10, WINDOW_HEIGHT - 65, WINDOW_WIDTH - 10, WINDOW_HEIGHT - 10,
                    (0.08, 0.10, 0.15), (0.2, 0.6, 0.9))

    # player lives
    glColor3f(1.0, 0.3, 0.3)
    draw_text(25, WINDOW_HEIGHT - 35, f"LIVES: {lives} / {MAX_LIVES}", GLUT_BITMAP_HELVETICA_18)

    # score and coins
    glColor3f(1.0, 0.85, 0.1)
    draw_text(25, WINDOW_HEIGHT - 55, f"SCORE: {score:05d}   COINS: {coins_count:02d}", GLUT_BITMAP_HELVETICA_12)

    # distance travelled and current speed
    glColor3f(0.2, 0.9, 1.0)
    draw_text(WINDOW_WIDTH // 2 - 120, WINDOW_HEIGHT - 35, f"DISTANCE: {int(distance_travelled):04d} m", GLUT_BITMAP_HELVETICA_18)
    glColor3f(0.8, 0.8, 0.8)
    draw_text(WINDOW_WIDTH // 2 - 120, WINDOW_HEIGHT - 55, f"SPEED: {speed_multiplier:.1f}x", GLUT_BITMAP_HELVETICA_12)

    # active powerup status
    ind_y = WINDOW_HEIGHT - 90
    if magnet_timer > 0.0:
        glColor3f(*MAGNET_COLOR)
        draw_text(25, ind_y, f"MAGNET: {magnet_timer:.1f}s", GLUT_BITMAP_HELVETICA_12)
        ind_y -= 20
    if slowmo_timer > 0.0:
        glColor3f(*SLOWMO_COLOR)
        draw_text(25, ind_y, f"SLOW-MO: {slowmo_timer:.1f}s", GLUT_BITMAP_HELVETICA_12)
        ind_y -= 20

    # cheat mode status
    if cheat_mode:
        glColor3f(1.0, 0.2, 0.2)
        draw_text(WINDOW_WIDTH - 200, WINDOW_HEIGHT - 90, "CHEAT MODE: ON", GLUT_BITMAP_HELVETICA_12)

    # pause button
    btn_pause_color = (0.2, 0.8, 0.3) if paused else (0.2, 0.6, 0.9)
    draw_button_box(WINDOW_WIDTH - 110, WINDOW_HEIGHT - 55, WINDOW_WIDTH - 65, WINDOW_HEIGHT - 20,
                    (0.12, 0.15, 0.20), btn_pause_color)
    glColor3f(*btn_pause_color)
    pause_text = "> PLAY" if paused else "|| PAUSE"
    draw_text(WINDOW_WIDTH - 105, WINDOW_HEIGHT - 42, pause_text, GLUT_BITMAP_HELVETICA_10)

    # exit button
    draw_button_box(WINDOW_WIDTH - 55, WINDOW_HEIGHT - 55, WINDOW_WIDTH - 20, WINDOW_HEIGHT - 20,
                    (0.25, 0.1, 0.1), (0.9, 0.2, 0.2))
    glColor3f(1.0, 0.3, 0.3)
    draw_text(WINDOW_WIDTH - 42, WINDOW_HEIGHT - 42, "X", GLUT_BITMAP_HELVETICA_18)


# main menu ui
def draw_menu():
    glColor3f(0.06, 0.08, 0.12)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_WIDTH, 0)
    glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
    glVertex2f(0, WINDOW_HEIGHT)
    glEnd()

    glColor3f(0.1, 0.8, 1.0)
    draw_text(WINDOW_WIDTH // 2 - 70, WINDOW_HEIGHT - 160, "INFINITE RUSH", GLUT_BITMAP_HELVETICA_18)
    glColor3f(0.7, 0.7, 0.8)
    draw_text(WINDOW_WIDTH // 2 - 110, WINDOW_HEIGHT - 195, "CSE 423 FINAL PROJECT", GLUT_BITMAP_HELVETICA_18)

    cx = WINDOW_WIDTH // 2
    btn_w, btn_h = 240, 45

    # start button
    b1_y = WINDOW_HEIGHT // 2 + 30
    draw_button_box(cx - btn_w // 2, b1_y - btn_h // 2, cx + btn_w // 2, b1_y + btn_h // 2,
                    (0.1, 0.25, 0.15), (0.2, 0.85, 0.4))
    glColor3f(0.3, 1.0, 0.5)
    draw_text(cx - 55, b1_y - 6, "START GAME", GLUT_BITMAP_HELVETICA_18)

    # instructions button
    b2_y = WINDOW_HEIGHT // 2 - 40
    draw_button_box(cx - btn_w // 2, b2_y - btn_h // 2, cx + btn_w // 2, b2_y + btn_h // 2,
                    (0.1, 0.18, 0.28), (0.2, 0.7, 1.0))
    glColor3f(0.3, 0.8, 1.0)
    draw_text(cx - 65, b2_y - 6, "INSTRUCTIONS", GLUT_BITMAP_HELVETICA_18)

    # exit button
    b3_y = WINDOW_HEIGHT // 2 - 110
    draw_button_box(cx - btn_w // 2, b3_y - btn_h // 2, cx + btn_w // 2, b3_y + btn_h // 2,
                    (0.28, 0.1, 0.1), (0.9, 0.25, 0.3))
    glColor3f(1.0, 0.35, 0.4)
    draw_text(cx - 20, b3_y - 6, "EXIT", GLUT_BITMAP_HELVETICA_18)


# instructions screen
def draw_instructions():
    glColor3f(0.06, 0.08, 0.12)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_WIDTH, 0)
    glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
    glVertex2f(0, WINDOW_HEIGHT)
    glEnd()

    glColor3f(0.1, 0.8, 1.0)
    draw_text(WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT - 90, "CONTROLS GUIDE", GLUT_BITMAP_HELVETICA_18)

    draw_button_box(100, 110, WINDOW_WIDTH - 100, WINDOW_HEIGHT - 120,
                    (0.09, 0.12, 0.18), (0.2, 0.5, 0.8))

    controls = [
        "A / LEFT ARROW     : Move Left Lane",
        "D / RIGHT ARROW    : Move Right Lane",
        "SPACE / UP / W     : Jump (Clear Ground Hurdles)",
        "S / DOWN ARROW     : Slide (Clear Overhead Clearance Bars)",
        "C                  : Toggle Cheat Mode (Auto-Avoid Obstacles)",
        "F / V              : Toggle Third-Person / First-Person Camera",
        "I                  : Open / Close Instructions (from Menu)",
        "P / ESC            : Pause / Resume Game",
        "R                  : Restart Game (After Game Over)",
        "M                  : Return to Main Menu",
        "",
        "POWER-UPS:",
        "  Magnet (Blue)    : Attracts nearby coins",
        "  Slow-Mo (Purple) : Slows world speed for easier dodging",
    ]

    cur_y = WINDOW_HEIGHT - 160
    for line in controls:
        if line.startswith("POWER-UPS"):
            glColor3f(1.0, 0.85, 0.1)
        elif line.startswith("  "):
            glColor3f(0.8, 0.8, 0.9)
        else:
            glColor3f(0.9, 0.9, 0.9)
        draw_text(130, cur_y, line, GLUT_BITMAP_HELVETICA_12)
        cur_y -= 25

    # back button
    cx, cy = WINDOW_WIDTH // 2, 60
    btn_w, btn_h = 160, 40
    draw_button_box(cx - btn_w // 2, cy - btn_h // 2, cx + btn_w // 2, cy + btn_h // 2,
                    (0.1, 0.25, 0.15), (0.2, 0.85, 0.4))
    glColor3f(0.3, 1.0, 0.5)
    draw_text(cx - 25, cy - 6, "< BACK", GLUT_BITMAP_HELVETICA_18)


# pause overlay
def draw_paused_screen():
    cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
    draw_button_box(cx - 160, cy - 80, cx + 160, cy + 80,
                    (0.08, 0.10, 0.16), (0.1, 0.8, 1.0))

    glColor3f(0.1, 0.8, 1.0)
    draw_text(cx - 50, cy + 30, "PAUSED", GLUT_BITMAP_HELVETICA_18)
    glColor3f(0.9, 0.9, 0.9)
    draw_text(cx - 105, cy - 5, "Press 'P' or Click [> PLAY] to Resume", GLUT_BITMAP_HELVETICA_12)
    draw_text(cx - 85, cy - 35, "Press 'M' for Main Menu", GLUT_BITMAP_HELVETICA_12)
    draw_text(cx - 75, cy - 60, "Press 'R' to Restart", GLUT_BITMAP_HELVETICA_12)


# game over screen with score summary and restart button
def draw_game_over_screen():
    cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
    draw_button_box(cx - 220, cy - 160, cx + 220, cy + 160,
                    (0.10, 0.04, 0.06), (0.9, 0.2, 0.25))

    # title
    glColor3f(1.0, 0.15, 0.2)
    draw_text(cx - 80, cy + 115, "GAME OVER", GLUT_BITMAP_HELVETICA_18)

    # stats
    glColor3f(1.0, 0.85, 0.1)
    draw_text(cx - 110, cy + 65, f"FINAL SCORE    : {score:05d}", GLUT_BITMAP_HELVETICA_18)
    glColor3f(0.2, 0.9, 1.0)
    draw_text(cx - 110, cy + 35, f"DISTANCE RUN   : {int(distance_travelled):04d} m", GLUT_BITMAP_HELVETICA_18)
    glColor3f(1.0, 0.85, 0.1)
    draw_text(cx - 110, cy + 5, f"COINS COLLECTED: {coins_count:02d}", GLUT_BITMAP_HELVETICA_18)

    # restart button
    btn_w, btn_h = 240, 42
    b1_y = cy - 50
    draw_button_box(cx - btn_w // 2, b1_y - btn_h // 2, cx + btn_w // 2, b1_y + btn_h // 2,
                    (0.10, 0.28, 0.15), (0.2, 0.9, 0.4))
    glColor3f(0.3, 1.0, 0.5)
    draw_text(cx - 95, b1_y - 6, "RESTART GAME (R)", GLUT_BITMAP_HELVETICA_18)

    # main menu button
    b2_y = cy - 105
    draw_button_box(cx - btn_w // 2, b2_y - btn_h // 2, cx + btn_w // 2, b2_y + btn_h // 2,
                    (0.12, 0.16, 0.24), (0.3, 0.7, 1.0))
    glColor3f(0.3, 0.8, 1.0)
    draw_text(cx - 75, b2_y - 6, "MAIN MENU (M)", GLUT_BITMAP_HELVETICA_18)


# mouse click callback for menu buttons and hud buttons
def mouse_listener(button, state, x, y):
    global current_state, paused

    if state == GLUT_DOWN and button == GLUT_LEFT_BUTTON:
        gl_x = x
        gl_y = WINDOW_HEIGHT - y

        # menu clicks
        if current_state == STATE_MENU:
            cx = WINDOW_WIDTH // 2
            btn_w, btn_h = 240, 45

            # start game button
            b1_y = WINDOW_HEIGHT // 2 + 30
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (b1_y - btn_h // 2 <= gl_y <= b1_y + btn_h // 2):
                reset_game()
                return

            # instructions button
            b2_y = WINDOW_HEIGHT // 2 - 40
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (b2_y - btn_h // 2 <= gl_y <= b2_y + btn_h // 2):
                current_state = STATE_INSTRUCTIONS
                return

            # exit button
            b3_y = WINDOW_HEIGHT // 2 - 110
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (b3_y - btn_h // 2 <= gl_y <= b3_y + btn_h // 2):
                glutLeaveMainLoop()
                return

        # instructions back button
        elif current_state == STATE_INSTRUCTIONS:
            cx, cy = WINDOW_WIDTH // 2, 60
            btn_w, btn_h = 160, 40
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (cy - btn_h // 2 <= gl_y <= cy + btn_h // 2):
                current_state = STATE_MENU
                return

        # game over buttons
        elif current_state == STATE_GAME_OVER:
            cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
            btn_w, btn_h = 240, 42

            # restart button
            b1_y = cy - 50
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (b1_y - btn_h // 2 <= gl_y <= b1_y + btn_h // 2):
                reset_game()
                return

            # menu button
            b2_y = cy - 105
            if (cx - btn_w // 2 <= gl_x <= cx + btn_w // 2) and (b2_y - btn_h // 2 <= gl_y <= b2_y + btn_h // 2):
                current_state = STATE_MENU
                return

        # in-game hud clicks
        elif current_state in (STATE_PLAYING, STATE_PAUSED):
            # pause button
            if (WINDOW_WIDTH - 110 <= gl_x <= WINDOW_WIDTH - 65) and (WINDOW_HEIGHT - 55 <= gl_y <= WINDOW_HEIGHT - 20):
                paused = not paused
                current_state = STATE_PAUSED if paused else STATE_PLAYING
                return

            # exit button
            if (WINDOW_WIDTH - 55 <= gl_x <= WINDOW_WIDTH - 20) and (WINDOW_HEIGHT - 55 <= gl_y <= WINDOW_HEIGHT - 20):
                glutLeaveMainLoop()
                return

    glutPostRedisplay()


# main display callback
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glEnable(GL_DEPTH_TEST)

    if current_state in (STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER):
        # render 3d world
        setup_camera()
        draw_track()
        draw_environment()
        draw_obstacles()
        draw_collectibles()
        draw_player()

        # render 2d hud overlays
        set_ortho()
        draw_hud()
        if current_state == STATE_PAUSED:
            draw_paused_screen()
        elif current_state == STATE_GAME_OVER:
            draw_game_over_screen()
        restore_perspective()

    elif current_state == STATE_MENU:
        set_ortho()
        draw_menu()
        restore_perspective()

    elif current_state == STATE_INSTRUCTIONS:
        set_ortho()
        draw_instructions()
        restore_perspective()

    glutSwapBuffers()


# window resize callback
def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT
    WINDOW_WIDTH = width
    WINDOW_HEIGHT = max(height, 1)
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)


# main program entry
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 50)
    glutCreateWindow(WINDOW_TITLE)

    glClearColor(0.06, 0.08, 0.12, 1.0)

    glutReshapeFunc(reshape)
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)

    print("3D Endless Runner started. Click START GAME to begin.")

    glutMainLoop()


if __name__ == "__main__":
    main()
