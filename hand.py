import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import pygame
import random
import os
import time
import threading
from collections import deque

screen_width, screen_height = pyautogui.size()

BaseOptions = python.BaseOptions
HandLandmarkerOptions = vision.HandLandmarkerOptions
HandLandmarker = vision.HandLandmarker
ImageFormat = mp.ImageFormat
Image = mp.Image

base_options = BaseOptions(model_asset_path='hand_landmarker.task')
options = HandLandmarkerOptions(
    base_options=base_options, 
    num_hands=1,
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,
    min_tracking_confidence=0.3
)
hand_landmarker = HandLandmarker.create_from_options(options)

pygame.init()

click_cooldown = 0.15
last_click_time = 0
screenshot_cooldown = 2.0
last_screenshot_time = 0

smooth_x, smooth_y = screen_width // 2, screen_height // 2
smoothing = 0.5

screenshot_folder = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
os.makedirs(screenshot_folder, exist_ok=True)

script_dir = os.path.dirname(os.path.abspath(__file__))
sound_path = os.path.join(script_dir, "click_sound.mp3")

position_history = deque(maxlen=5)
pinch_start_time = None
pinch_required_time = 1.0
screenshot_taken_this_pinched = False

scroll_cooldown = 0.12
last_scroll_time = 0

volume_cooldown = 0.2
last_volume_time = 0

prev_scroll_y = None

def smooth_move(new_x, new_y):
    global smooth_x, smooth_y, position_history
    position_history.append((new_x, new_y))
    
    avg_x = sum(p[0] for p in position_history) / len(position_history)
    avg_y = sum(p[1] for p in position_history) / len(position_history)
    
    smooth_x = smooth_x + (avg_x - smooth_x) * smoothing
    smooth_y = smooth_y + (avg_y - smooth_y) * smoothing
    
    return int(smooth_x), int(smooth_y)

def check_finger_up(landmarks, tip_idx, pip_idx):
    tip = landmarks[tip_idx]
    pip = landmarks[pip_idx]
    return tip.y < pip.y

def check_pinched(landmarks):
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    dist = ((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)**0.5
    return dist < 0.07

def move_mouse(landmarks):
    global smooth_x, smooth_y
    if landmarks:
        index_tip = landmarks[8]
        x = int(index_tip.x * screen_width)
        y = int(index_tip.y * screen_height)
        x, y = smooth_move(x, y)
        pyautogui.moveTo(x, y)

def do_click(click_type):
    global last_click_time
    current_time = time.time()
    if current_time - last_click_time > click_cooldown:
        if click_type == "left":
            pyautogui.click()
        elif click_type == "right":
            pyautogui.rightClick()
        elif click_type == "double":
            pyautogui.doubleClick()
        last_click_time = current_time
        return True
    return False

def play_sound():
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(sound_path)
        pygame.mixer.music.play()
    except:
        pass

def do_screenshot():
    global last_screenshot_time
    current_time = time.time()
    if current_time - last_screenshot_time > screenshot_cooldown:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        label = random.randint(1, 100000)
        path = os.path.join(screenshot_folder, f"screenshot_{timestamp}_{label}.png")
        
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        print(f"Screenshot saved: {path}")
        
        threading.Thread(target=play_sound, daemon=True).start()
        
        last_screenshot_time = current_time
        return True
    return False

def volume_control(action):
    global last_volume_time
    current_time = time.time()
    if current_time - last_volume_time > volume_cooldown:
        if action == "up":
            pyautogui.press('volumeup')
        elif action == "down":
            pyautogui.press('volumedown')
        elif action == "mute":
            pyautogui.press('volumemute')
        last_volume_time = current_time
        return True
    return False

def do_scroll(direction):
    global last_scroll_time
    current_time = time.time()
    if current_time - last_scroll_time > scroll_cooldown:
        if direction == "up":
            pyautogui.scroll(500)
        elif direction == "down":
            pyautogui.scroll(-500)
        last_scroll_time = current_time
        return True
    return False

def process_gestures(landmarks, frame):
    global pinch_start_time, screenshot_taken_this_pinched, prev_scroll_y
    
    if not landmarks:
        return None
    
    index_up = check_finger_up(landmarks, 8, 6)
    middle_up = check_finger_up(landmarks, 12, 10)
    ring_up = check_finger_up(landmarks, 16, 14)
    pinky_up = check_finger_up(landmarks, 20, 18)
    is_pinched = check_pinched(landmarks)
    
    action = None
    
    if is_pinched:
        current_time = time.time()
        
        if pinch_start_time is None:
            pinch_start_time = current_time
            screenshot_taken_this_pinched = False
        
        elapsed_time = current_time - pinch_start_time
        remaining_time = max(0, pinch_required_time - elapsed_time)
        
        cv2.rectangle(frame, (400, 100), (600, 140), (0, 0, 0), -1)
        cv2.putText(frame, f"Hold: {remaining_time:.1f}s", (410, 125), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        if elapsed_time >= pinch_required_time and not screenshot_taken_this_pinched:
            if do_screenshot():
                action = "SCREENSHOT"
                screenshot_taken_this_pinched = True
    
    elif index_up and ring_up and not middle_up and not pinky_up:
        current_y = landmarks[8].y
        
        if prev_scroll_y is not None:
            diff = prev_scroll_y - current_y
            
            if diff > 0.012:
                if do_scroll("up"):
                    action = "SCROLL UP"
            elif diff < -0.012:
                if do_scroll("down"):
                    action = "SCROLL DOWN"
        
        prev_scroll_y = current_y
            
    elif pinky_up and not index_up and not middle_up and not ring_up:
        if volume_control("down"):
            action = "VOLUME DOWN"
            
    elif index_up and middle_up and ring_up and pinky_up and not is_pinched:
        if volume_control("up"):
            action = "VOLUME UP"
            
    elif middle_up and ring_up and pinky_up and not index_up:
        if volume_control("mute"):
            action = "MUTE"
            
    elif index_up and middle_up and not ring_up and not pinky_up:
        if do_click("right"):
            action = "RIGHT CLICK"
            
    elif index_up and not middle_up and not ring_up and not pinky_up and not is_pinched:
        prev_scroll_y = None
        move_mouse(landmarks)
        action = "MOVE"
        
    elif middle_up and not index_up and not ring_up and not pinky_up:
        prev_scroll_y = None
        if do_click("left"):
            action = "LEFT CLICK"
            
    elif index_up and middle_up and ring_up and not pinky_up:
        prev_scroll_y = None
        if do_click("double"):
            action = "DOUBLE CLICK"

    else:
        prev_scroll_y = None
        
    return action

def draw_hand(frame, landmarks):
    if landmarks:
        h, w = frame.shape[:2]
        
        connections = [
            (0,1),(1,2),(2,3),(3,4),
            (0,5),(5,6),(6,7),(7,8),
            (5,9),(9,10),(10,11),(11,12),
            (9,13),(13,14),(14,15),(15,16),
            (13,17),(0,17),(17,18),(18,19),(19,20)
        ]
        
        for start, end in connections:
            pt1 = landmarks[start]
            pt2 = landmarks[end]
            x1, y1 = int(pt1.x * w), int(pt1.y * h)
            x2, y2 = int(pt2.x * w), int(pt2.y * h)
            cv2.line(frame, (x1,y1), (x2,y2), (0,255,0), 2)
        
        for lm in landmarks:
            x = int(lm.x * w)
            y = int(lm.y * h)
            cv2.circle(frame, (x,y), 6, (0,0,255), -1)

def main():
    global prev_scroll_y
    
    cap = cv2.VideoCapture(0)
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 60)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    pyautogui.FAILSAFE = False
    
    print("=" * 75)
    print("HAND GESTURE MOUSE CONTROLLER - FINAL VERSION")
    print("=" * 75)
    print(f"Screenshots: {screenshot_folder}")
    print("-" * 75)
    print("GESTURES:")
    print("  Index only            -> Move mouse")
    print("  Middle only           -> Left click")
    print("  Index + Middle        -> Right click")
    print("  Index + Middle + Ring -> Double click")
    print("  Index + Ring          -> Scroll (move up/down)")
    print("  Pinky only           -> Volume DOWN")
    print("  All 4 fingers        -> Volume UP")
    print("  Middle + Ring + Pinky -> MUTE")
    print("  Pinch (hold 1 sec)   -> Screenshot")
    print("-" * 75)
    print("Press 'q' to EXIT")
    print("=" * 75)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        
        frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = Image(image_format=ImageFormat.SRGB, data=frameRGB)
        
        result = hand_landmarker.detect(mp_image)
        
        action = None
        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            draw_hand(frame, landmarks)
            action = process_gestures(landmarks, frame)
        else:
            pinch_start_time = None
            screenshot_taken_this_pinched = False
            prev_scroll_y = None

        cv2.rectangle(frame, (0, 0), (700, 120), (0, 0, 0), -1)
        cv2.putText(frame, "Press 'q' to EXIT", 
                    (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
        cv2.putText(frame, "Move=Index | Left=Middle | Right=Idx+Mid | Double=Idx+Mid+Ring", 
                    (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200,200,200), 1)
        cv2.putText(frame, "Scroll=Idx+Ring (move up/down) | VolDown=Pinky | VolUp=All4 | Mute=3", 
                    (10, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180,180,180), 1)
        cv2.putText(frame, "Pinch=Screen (hold 1s)", 
                    (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (160,160,160), 1)

        if action:
            color = (0, 255, 0)
            if action == "RIGHT CLICK":
                color = (0, 0, 255)
            elif action == "SCREENSHOT":
                color = (255, 0, 255)
            elif action == "DOUBLE CLICK":
                color = (0, 255, 255)
            elif action in ["VOLUME UP", "VOLUME DOWN", "MUTE"]:
                color = (255, 255, 0)
            elif action in ["SCROLL UP", "SCROLL DOWN"]:
                color = (0, 255, 255)
            cv2.putText(frame, action, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

        cv2.imshow('Hand Gesture Controller', frame)
        
        if cv2.waitKey(1) & 0xFF in [ord('q'), ord('Q')]:
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Program exited.")

if __name__ == '__main__':
    main()
