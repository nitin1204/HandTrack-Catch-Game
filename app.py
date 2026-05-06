import cv2
import mediapipe as mp
import pygame
import random
import sys

# ---------------- GAME SETUP ----------------
pygame.init()

WIDTH, HEIGHT = 1300, 670 
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hand Tracking Catch Game")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Basket
basket_width = 120
basket_height = 20
basket_x = WIDTH // 2
basket_y = HEIGHT - 50

score = 0
last_increase = 0
miss_ball = 0

# Ball
ball_x = random.randint(0, WIDTH)
ball_y = 0
ball_radius = 15
ball_speed = 5


# ---------------- HAND TRACKING ----------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# ---------------- GAME LOOP ----------------
running = True

while running:
    screen.fill(WHITE)
    if miss_ball >= 100:
        print("Game Over")
        running = False

    # -------- EVENTS --------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # -------- CAMERA FRAME --------
    ret, frame = cap.read()
    if not ret:
        continue
   

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    hand_x = basket_x  # default fallback

    # -------- HAND DETECTION --------
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lm = handLms.landmark[8]  # index finger tip
            hand_x = int(lm.x * WIDTH)

            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

    # -------- MOVE BASKET --------
    basket_x = hand_x
    basket_x = max(0, min(WIDTH - basket_width, basket_x))

    # -------- MOVE BALL --------
    ball_y += ball_speed

    if ball_y > HEIGHT:
        ball_y = 0
        ball_x = random.randint(0, WIDTH)
        miss_ball+=1
      

    # -------- COLLISION --------
    if (ball_y + ball_radius >= basket_y) and (ball_y - ball_radius <= basket_y + basket_height):
        if basket_x < ball_x < basket_x + basket_width:
            score += 1
            ball_y = 0
            ball_x = random.randint(0, WIDTH)

    # -------- SPEED INCREASE LOGIC --------
    if score - last_increase >= 10:
        ball_speed += 2
        last_increase = score    

    # -------- DRAW GAME --------
    pygame.draw.rect(screen, BLUE, (basket_x, basket_y, basket_width, basket_height))
    pygame.draw.circle(screen, RED, (ball_x, ball_y), ball_radius)

    # Score text
    font = pygame.font.SysFont(None, 25)
    b_speed = font.render(f"ball speed: {ball_speed}",True,(0,0,0))
    text = font.render(f"Score: {score}", True, (0, 0, 0))
    m_ball = font.render(f"Miss:{miss_ball}",True,(0,0,0))

    left_text = font.render("Hand left move = character left", True, (0, 0, 0))
    right_text = font.render("Hand right move = character right", True, (0, 0, 0))
    catch_text = font.render("Ball catch = score +1",True, (0, 0, 0))
    miss_ball_count = font.render("Ball miss = Miss +1",True, (0, 0, 0))
    miss = font.render("Miss = 100 (game end)",True, (0, 0, 0))
  

    screen.blit(b_speed,(600,10))
    screen.blit(text, (600, 30))
    screen.blit(m_ball,(600,50))
    screen.blit(left_text, (1000, 50))
    screen.blit(right_text, (1000, 70))
    screen.blit(catch_text,(1000,90))
    screen.blit(miss_ball_count,(1000,110))
    screen.blit(miss,(1000,130))
    
    

    pygame.display.update()
    clock.tick(30)

    # -------- SHOW CAMERA (optional debug) --------
    camera_frame_size = cv2.resize(frame, (160, 120))
    cv2.namedWindow("Camera", cv2.WINDOW_NORMAL)
    cv2.moveWindow("Camera", 0, 25)  
    cv2.imshow("Camera", camera_frame_size)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
pygame.quit()
sys.exit()