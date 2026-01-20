import cv2
import mediapipe as mp
import pygame
import random
import math
import time
from pygame import mixer

# ────────────────────────────────────────────────
#  Initialize MediaPipe Hands
# ────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=2
)

# ────────────────────────────────────────────────
#  Pygame setup
# ────────────────────────────────────────────────
pygame.init()
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Gesture Christmas Decorations")
clock = pygame.time.Clock()

# Colors
BG_COLOR = (15, 12, 41)
WHITE = (255, 255, 255)
RED = (255, 107, 107)
CYAN = (78, 205, 196)
YELLOW = (255, 230, 109)
colors = [RED, CYAN, YELLOW, (149, 225, 211), (247, 215, 148), (212, 165, 165)]

# ────────────────────────────────────────────────
#  Game state
# ────────────────────────────────────────────────
lights_on = True
light_brightness = 1.0
current_color_idx = 0
snow_active = False
music_playing = False

# Load music (replace with your own short Christmas track)
# You can download a free jingle and name it christmas.mp3 in the same folder
try:
    mixer.music.load("christmas.mp3")
except:
    print("No christmas.mp3 found → music disabled")
    music_playing = False

# ────────────────────────────────────────────────
#  Snowflakes
# ────────────────────────────────────────────────
snowflakes = []

def create_snowflake():
    return {
        'x': random.randint(0, WIDTH),
        'y': random.randint(-100, -10),
        'size': random.randint(4, 12),
        'speed': random.uniform(1.5, 4.5),
        'wobble': random.uniform(-1.5, 1.5),
        'symbol': random.choice(['*', '❄', '✧', '❅'])
    }

# ────────────────────────────────────────────────
#  Christmas lights
# ────────────────────────────────────────────────
lights = []
for _ in range(40):
    lights.append({
        'x': random.randint(0, WIDTH),
        'y': random.randint(0, HEIGHT),
        'size': random.randint(12, 28),
        'color': random.choice(colors),
        'phase': random.uniform(0, 10)
    })

# ────────────────────────────────────────────────
#  Baubles (ornaments)
# ────────────────────────────────────────────────
baubles = [
    {'x': WIDTH * 0.2, 'y': HEIGHT * 0.35, 'size': 50},
    {'x': WIDTH * 0.5, 'y': HEIGHT * 0.45, 'size': 60},
    {'x': WIDTH * 0.8, 'y': HEIGHT * 0.30, 'size': 55},
]

# ────────────────────────────────────────────────
#  Main loop
# ────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # ── Read webcam ──
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)  # mirror
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    gesture = None
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks (optional – comment out if you don't want overlay)
            # mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get key landmarks
            landmarks = hand_landmarks.landmark
            thumb_tip   = landmarks[4]
            index_tip   = landmarks[8]
            middle_tip  = landmarks[12]
            ring_tip    = landmarks[16]
            pinky_tip   = landmarks[20]

            # ── Open palm ──
            if (index_tip.y < landmarks[6].y and
                middle_tip.y < landmarks[10].y and
                ring_tip.y   < landmarks[14].y and
                pinky_tip.y  < landmarks[18].y and
                thumb_tip.x  < landmarks[3].x):
                gesture = "open_palm"

            # ── Closed fist ──
            elif (index_tip.y > landmarks[7].y and
                  middle_tip.y > landmarks[11].y and
                  ring_tip.y   > landmarks[15].y and
                  pinky_tip.y  > landmarks[19].y):
                gesture = "fist"

            # ── Pointing (index up) ──
            elif (index_tip.y < landmarks[7].y and
                  middle_tip.y > landmarks[11].y and
                  ring_tip.y   > landmarks[15].y and
                  pinky_tip.y  > landmarks[19].y):
                gesture = "pointing"

            # ── Peace sign ──
            elif (index_tip.y  < landmarks[7].y and
                  middle_tip.y < landmarks[11].y and
                  ring_tip.y   > landmarks[15].y and
                  pinky_tip.y  > landmarks[19].y):
                gesture = "peace"

            # ── Thumbs up ──
            if thumb_tip.y < landmarks[2].y and index_tip.y > landmarks[7].y:
                gesture = "thumbs_up"

    # ── Apply gestures ──
    if gesture == "open_palm":
        lights_on = True
        light_brightness = min(1.0, light_brightness + 0.03)

    elif gesture == "fist":
        light_brightness = max(0.2, light_brightness - 0.03)
        if light_brightness <= 0.25:
            lights_on = False

    elif gesture == "pointing":
        current_color_idx = (current_color_idx + 1) % len(colors)
        time.sleep(0.3)  # debounce

    elif gesture == "peace":
        snow_active = not snow_active
        time.sleep(0.4)

    elif gesture == "thumbs_up":
        if music_playing:
            mixer.music.pause()
            music_playing = False
        else:
            try:
                mixer.music.play(-1)
                music_playing = True
            except:
                pass
        time.sleep(0.5)

    # ── Update snowflakes ──
    if snow_active:
        if random.random() < 0.4:
            snowflakes.append(create_snowflake())

    for flake in snowflakes[:]:
        flake['y'] += flake['speed']
        flake['x'] += math.sin(time.time() * 3 + flake['x']) * flake['wobble'] * 0.3

        if flake['y'] > HEIGHT + 20:
            snowflakes.remove(flake)

    # ── Drawing ──
    screen.fill(BG_COLOR)

    # Lights
    for light in lights:
        if lights_on:
            alpha = int(180 + 75 * math.sin(time.time() * 3 + light['phase']) * light_brightness)
            color = (*light['color'][:3], alpha)
            pygame.draw.circle(screen, color[:3], (int(light['x']), int(light['y'])), light['size'])
            # glow
            pygame.draw.circle(screen, color[:3], (int(light['x']), int(light['y'])), light['size']*2, 3)

    # Baubles
    for b in baubles:
        color = colors[current_color_idx]
        pygame.draw.ellipse(screen, color, (b['x']-b['size']//2, b['y']-b['size']//1.4, b['size'], b['size']*1.4))
        pygame.draw.circle(screen, (255,255,255), (int(b['x']-b['size']*0.3), int(b['y']-b['size']*0.4)), b['size']//6)

    # Snowflakes
    for flake in snowflakes:
        font = pygame.font.SysFont('arial', flake['size']*2)
        text = font.render(flake['symbol'], True, WHITE)
        screen.blit(text, (int(flake['x']), int(flake['y'])))

    # Title
    font = pygame.font.SysFont('arial', 48, bold=True)
    text = font.render("Gesture Christmas Magic 🎄", True, (255, 230, 109))
    screen.blit(text, (WIDTH//2 - text.get_width()//2, 30))

    pygame.display.flip()
    clock.tick(60)

    # Optional: show webcam feed in small window (comment out if not needed)
    # cv2.imshow("Hand Tracking", frame)
    # if cv2.waitKey(1) & 0xFF == ord('q'):
    #     break

cap.release()
# cv2.destroyAllWindows()
pygame.quit()
mixer.quit()