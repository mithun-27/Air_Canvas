"""
Air Canvas - Draw in the air using hand gestures
Uses OpenCV and MediaPipe for hand tracking
Single window with split view: Camera + Canvas side by side
"""

import cv2
import numpy as np
from collections import deque

# Try importing mediapipe with proper error handling
try:
    import mediapipe as mp
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5
    )
    mp_draw = mp.solutions.drawing_utils
    USE_MEDIAPIPE = True
    print("MediaPipe loaded successfully!")
except Exception as e:
    print(f"MediaPipe not available: {e}")
    USE_MEDIAPIPE = False


COLORS = [
    ("BLUE", (255, 0, 0)),
    ("GREEN", (0, 255, 0)),
    ("RED", (0, 0, 255)),
    ("YELLOW", (0, 255, 255)),
    ("ERASER", (255, 255, 255))
]

all_points = [deque(maxlen=1024) for _ in range(len(COLORS))]

# Current color index
color_idx = 0

# Drawing state
is_drawing = False

def create_header(frame, width):
    """Create color selection header"""
    global color_idx
    
    header_height = 60
    button_width = width // (len(COLORS) + 1)
    
    # Draw header background
    cv2.rectangle(frame, (0, 0), (width, header_height), (50, 50, 50), -1)
    
    # CLEAR button
    cv2.rectangle(frame, (5, 5), (button_width - 5, header_height - 5), (100, 100, 100), -1)
    cv2.rectangle(frame, (5, 5), (button_width - 5, header_height - 5), (255, 255, 255), 2)
    cv2.putText(frame, "CLEAR", (15, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Color buttons
    for i, (name, bgr) in enumerate(COLORS):
        x1 = (i + 1) * button_width + 5
        x2 = (i + 2) * button_width - 5
        
        cv2.rectangle(frame, (x1, 5), (x2, header_height - 5), bgr, -1)
        
        # Border
        border_color = (255, 255, 255) if i == color_idx else (100, 100, 100)
        border_thickness = 3 if i == color_idx else 1
        cv2.rectangle(frame, (x1, 5), (x2, header_height - 5), border_color, border_thickness)
        
        # Text
        text_color = (0, 0, 0) if name in ["GREEN", "YELLOW", "ERASER"] else (255, 255, 255)
        cv2.putText(frame, name, (x1 + 5, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.45, text_color, 1)
    
    return header_height

def check_header_click(x, y, width):
    """Check if a header button was clicked"""
    global color_idx
    
    if y > 60:
        return None
    
    button_width = width // (len(COLORS) + 1)
    
    if x < button_width:
        return "CLEAR"
    
    for i in range(len(COLORS)):
        x1 = (i + 1) * button_width
        x2 = (i + 2) * button_width
        if x1 <= x < x2:
            color_idx = i
            return COLORS[i][0]
    
    return None

def fingers_up(landmarks):
    """
    Detect which fingers are up
    Returns: [thumb, index, middle, ring, pinky]
    """
    tips = [4, 8, 12, 16, 20]  # Fingertip landmarks
    pips = [3, 6, 10, 14, 18]  # Finger PIP joints
    
    fingers = []
    
    # Thumb (compare x position)
    if landmarks[tips[0]].x < landmarks[pips[0]].x:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Other fingers (compare y position - lower y means higher on screen)
    for i in range(1, 5):
        if landmarks[tips[i]].y < landmarks[pips[i]].y:
            fingers.append(1)
        else:
            fingers.append(0)
    
    return fingers

def draw_all_lines(frame, offset_x=0, offset_y=0, thickness=3):
    """Draw all stored lines on the frame"""
    for points, (_, bgr) in zip(all_points, COLORS):
        for i in range(1, len(points)):
            if points[i - 1] is None or points[i] is None:
                continue
            pt1 = (points[i - 1][0] + offset_x, points[i - 1][1] + offset_y)
            pt2 = (points[i][0] + offset_x, points[i][1] + offset_y)
            cv2.line(frame, pt1, pt2, bgr, thickness)

def main():
    global color_idx
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Window dimensions
    cam_width, cam_height = 640, 480
    canvas_width = cam_width  # Same size for canvas
    total_width = cam_width + canvas_width
    
    print("=" * 60)
    print("        AIR CANVAS - Draw with your hand!")
    print("=" * 60)
    print("\n  GESTURES:")
    print("    ☝️  Index finger UP only = DRAW")
    print("    ✌️  Index + Middle fingers UP = MOVE (no drawing)")
    print("    ✊  Closed fist = STOP drawing")
    print("\n  Point at buttons to select colors or clear canvas")
    print("  Press 'Q' to quit")
    print("=" * 60)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read from camera")
            break
        
        # Flip for mirror effect
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (cam_width, cam_height))
        
        # Create canvas (white background)
        canvas = np.ones((cam_height, canvas_width, 3), dtype=np.uint8) * 255
        
        if USE_MEDIAPIPE:
            # Convert to RGB for MediaPipe
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)
            
            if results.multi_hand_landmarks:
                for hand_lm in results.multi_hand_landmarks:
                    # Draw hand landmarks
                    mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)
                    
                    # Get index finger tip position
                    h, w = frame.shape[:2]
                    index_tip = hand_lm.landmark[8]
                    x, y = int(index_tip.x * w), int(index_tip.y * h)
                    
                    # Check finger states
                    fingers = fingers_up(hand_lm.landmark)
                    index_up = fingers[1] == 1
                    middle_up = fingers[2] == 1
                    
                    # Check header button click
                    action = check_header_click(x, y, cam_width)
                    
                    if action == "CLEAR":
                        for pts in all_points:
                            pts.clear()
                    elif action is not None:
                        # Color selected, break stroke
                        for pts in all_points:
                            pts.append(None)
                    elif y > 65:  # Below header
                        if index_up and not middle_up:
                            # DRAW mode - only index finger up
                            cv2.circle(frame, (x, y), 12, COLORS[color_idx][1], cv2.FILLED)
                            all_points[color_idx].append((x, y))
                        elif index_up and middle_up:
                            # SELECTION mode - two fingers up
                            cv2.circle(frame, (x, y), 15, (150, 150, 150), 3)
                            for pts in all_points:
                                pts.append(None)
                        else:
                            # Fist or other gesture - stop drawing
                            for pts in all_points:
                                pts.append(None)
            else:
                # No hand detected
                for pts in all_points:
                    pts.append(None)
        
        # Add header to both views
        header_h = create_header(frame, cam_width)
        create_header(canvas, canvas_width)
        
        # Draw lines on camera view
        draw_all_lines(frame)
        
        # Draw lines on canvas (with offset for header)
        draw_all_lines(canvas, thickness=4)
        
        # Combine camera and canvas side by side
        combined = np.hstack([frame, canvas])
        
        # Add separator line
        cv2.line(combined, (cam_width, 0), (cam_width, cam_height), (100, 100, 100), 2)
        
        # Add labels
        cv2.putText(combined, "CAMERA (Your Hand)", (10, cam_height - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(combined, "CANVAS (Your Drawing)", (cam_width + 10, cam_height - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Show combined window
        cv2.imshow("Air Canvas", combined)
        
        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    if USE_MEDIAPIPE:
        hands.close()

if __name__ == "__main__":
    main()
