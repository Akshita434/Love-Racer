import cv2
import mediapipe as mp
import random
import time
import numpy as np

# =====================================
# CAMERA
# =====================================

cap = cv2.VideoCapture(0)

# =====================================
# MEDIAPIPE
# =====================================

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# =====================================
# GAME VARIABLES
# =====================================

WIDTH = 640
HEIGHT = 480

lanes = [180, 320, 460]

player_lane = 1

enemy_cars = []
hearts = []

score = 0

spawn_timer = time.time()
heart_timer = time.time()

road_offset = 0

game_over = False

# =====================================
# CREATE ENEMY CAR
# =====================================

def create_enemy():

    enemy_cars.append({
        "lane": random.randint(0, 2),
        "y": -120,
        "speed": random.randint(8, 12)
    })

# =====================================
# CREATE HEART
# =====================================

def create_heart():

    hearts.append({
        "lane": random.randint(0, 2),
        "y": -50,
        "speed": 6
    })

# =====================================
# DRAW CAR
# =====================================

def draw_car(frame, x, y, color):

    # Main body
    cv2.rectangle(frame,
                  (x - 30, y),
                  (x + 30, y + 80),
                  color, -1)

    # Glass
    cv2.rectangle(frame,
                  (x - 18, y + 15),
                  (x + 18, y + 45),
                  (255, 255, 255), -1)

    # Wheels
    cv2.circle(frame, (x - 25, y + 15), 8, (0, 0, 0), -1)
    cv2.circle(frame, (x + 25, y + 15), 8, (0, 0, 0), -1)

    cv2.circle(frame, (x - 25, y + 65), 8, (0, 0, 0), -1)
    cv2.circle(frame, (x + 25, y + 65), 8, (0, 0, 0), -1)

# =====================================
# DRAW HEART
# =====================================

# =====================================
# DRAW HEART
# =====================================

def draw_heart(frame, x, y):

    # Top circles
    cv2.circle(frame, (x - 10, y), 10, (0, 0, 255), -1)
    cv2.circle(frame, (x + 10, y), 10, (0, 0, 255), -1)

    # Bottom triangle
    points = np.array([
        [x - 22, y],
        [x + 22, y],
        [x, y + 30]
    ], np.int32)

    cv2.fillPoly(frame, [points], (0, 0, 255))
# =====================================
# MAIN LOOP
# =====================================

while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    frame = cv2.resize(frame, (WIDTH, HEIGHT))

    # =====================================
    # HAND TRACKING
    # =====================================

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            # Draw hand landmarks
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
                mp_draw.DrawingSpec(
                    color=(255, 255, 255),
                    thickness=2,
                    circle_radius=3
                ),
                mp_draw.DrawingSpec(
                    color=(255, 0, 255),
                    thickness=2
                )
            )

            # Index finger tip
            index_tip = hand_landmarks.landmark[8]

            x = int(index_tip.x * WIDTH)

            # Draw tracking point
            cv2.circle(frame,
                       (x, 50),
                       15,
                       (0, 255, 255),
                       -1)

            # Lane detection
            if x < WIDTH // 3:
                player_lane = 0

            elif x < 2 * WIDTH // 3:
                player_lane = 1

            else:
                player_lane = 2

    player_x = lanes[player_lane]

    # =====================================
    # ROAD OVERLAY
    # =====================================

    overlay = frame.copy()

    # Transparent road
    cv2.rectangle(overlay,
                  (100, 0),
                  (540, HEIGHT),
                  (50, 50, 50),
                  -1)

    alpha = 0.45

    frame = cv2.addWeighted(
        overlay,
        alpha,
        frame,
        1 - alpha,
        0
    )

    # =====================================
    # ROAD LINES
    # =====================================

    road_offset += 20

    if road_offset > 80:
        road_offset = 0

    for i in range(-80, HEIGHT, 80):

        cv2.rectangle(frame,
                      (250, i + road_offset),
                      (260, i + 40 + road_offset),
                      (255, 255, 255),
                      -1)

        cv2.rectangle(frame,
                      (380, i + road_offset),
                      (390, i + 40 + road_offset),
                      (255, 255, 255),
                      -1)

    # =====================================
    # SPAWN ENEMY CARS
    # =====================================

    if time.time() - spawn_timer > 1:

        create_enemy()

        spawn_timer = time.time()

    # =====================================
    # SPAWN HEARTS
    # =====================================

    if time.time() - heart_timer > 2:

        create_heart()

        heart_timer = time.time()

    # =====================================
    # ENEMY CARS
    # =====================================

    for enemy in enemy_cars[:]:

        enemy["y"] += enemy["speed"]

        enemy_x = lanes[enemy["lane"]]

        draw_car(frame,
                 enemy_x,
                 enemy["y"],
                 (0, 255, 255))

        # Collision
        if (
            enemy["lane"] == player_lane
            and 300 < enemy["y"] < 430
        ):

            game_over = True

        if enemy["y"] > HEIGHT:
            enemy_cars.remove(enemy)

    # =====================================
    # HEARTS
    # =====================================

    for heart in hearts[:]:

        heart["y"] += heart["speed"]

        heart_x = lanes[heart["lane"]]

        draw_heart(frame,
                   heart_x,
                   heart["y"])

        # Collect
        if (
            heart["lane"] == player_lane
            and 300 < heart["y"] < 430
        ):

            score += 1

            hearts.remove(heart)

        elif heart["y"] > HEIGHT:
            hearts.remove(heart)

    # =====================================
    # PLAYER CAR
    # =====================================

    draw_car(frame,
             player_x,
             350,
             (255, 105, 180))

    # =====================================
    # TEXT
    # =====================================

    cv2.putText(frame,
                "LOVE RACER",
                (20, 40),
                cv2.FONT_HERSHEY_DUPLEX,
                1.2,
                (255, 255, 255),
                3)

    cv2.putText(frame,
                f"Score: {score}",
                (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                3)

    cv2.putText(frame,
                "Move Hand Left/Right",
                (20, 130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2)

    # =====================================
    # WIN
    # =====================================

    if score >= 15:

        cv2.putText(frame,
                    "YOU WIN!",
                    (180, 240),
                    cv2.FONT_HERSHEY_DUPLEX,
                    2,
                    (0, 255, 0),
                    5)

    # =====================================
    # GAME OVER
    # =====================================

    if game_over:

        cv2.putText(frame,
                    "GAME OVER",
                    (140, 240),
                    cv2.FONT_HERSHEY_DUPLEX,
                    2,
                    (0, 0, 255),
                    5)

        cv2.imshow("Love Racer", frame)

        cv2.waitKey(3000)

        break

    # =====================================
    # SHOW GAME
    # =====================================

    cv2.imshow("Love Racer", frame)

    key = cv2.waitKey(1)

    if key == 27:
        break

# =====================================
# CLEANUP
# =====================================

cap.release()

cv2.destroyAllWindows()