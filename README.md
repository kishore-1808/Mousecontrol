# Hand Gesture Mouse Controller - Easy 5 Features

This Python project lets you control your mouse using hand gestures detected through your webcam using MediaPipe, OpenCV, and PyAutoGUI.

## Top 5 Easy Features Implemented

| # | Feature | Gesture | Description |
|---|---------|---------|-------------|
| 1 | **Move Mouse** | ✌️ Index finger up | Point with index finger to move cursor |
| 2 | **Left Click** | 🖕 Middle finger up | Middle finger only |
| 3 | **Right Click** | ✌️👆 Index + Middle up | Peace sign |
| 4 | **Double Click** | ✌️👆🖕 Index + Middle + Ring up | Three fingers pointing up |
| 5 | **Screenshot** | 🤏 Thumb touching Index | Pinch thumb and index together |

## Installation

```bash
pip install opencv-python mediapipe pyautogui numpy pygame pynput
```

## Running the Program

```bash
cd gesture_mouse_controller
python hand.py
```

## Gesture Details

### 1. Move Mouse
- **Gesture**: Only index finger extended, others folded
- **Action**: Move cursor to finger position
- **Visual**: Green text "Move Mouse" appears

### 2. Left Click
- **Gesture**: Only middle finger extended (single finger up)
- **Action**: Performs left mouse click
- **Visual**: Green text "Left Click" appears

### 3. Right Click
- **Gesture**: Index + Middle fingers extended (peace sign)
- **Action**: Performs right mouse click
- **Visual**: Red text "Right Click" appears

### 4. Double Click
- **Gesture**: Index + Middle + Ring fingers extended
- **Action**: Double left click
- **Visual**: Yellow text "Double Click" appears

### 5. Screenshot
- **Gesture**: Thumb and index finger touching (pinch)
- **Action**: Saves screenshot to Downloads folder + plays sound
- **Visual**: Purple text "Screenshot Taken!" appears

## Exit Program
Press **q** to quit

## Requirements

- Webcam
- Python 3.x
- All dependencies installed
- `hand_landmarker.task` model file (included)
- `click_sound.mp3` sound file (included)

## Technical Info

- **Response Time**: Fast with MediaPipe optimization
- **Accuracy**: High with 21 hand landmarks
- **Stability**: Click cooldown prevents accidental double-clicks

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Camera not opening | Close other apps using webcam |
| Gestures not detected | Ensure good lighting |
| Multiple clicks | Gesture cooldown prevents this |
| No sound on screenshot | Check click_sound.mp3 exists |
