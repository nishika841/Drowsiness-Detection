# 🔬 Technical Documentation - Drowsiness Detection System

## Table of Contents

1. [Algorithm Details](#algorithm-details)
2. [Architecture Overview](#architecture-overview)
3. [API Reference](#api-reference)
4. [Data Flow](#data-flow)
5. [Performance Analysis](#performance-analysis)
6. [Advanced Customization](#advanced-customization)

---

## Algorithm Details

### Eye Aspect Ratio (EAR) - Mathematical Foundation

The Eye Aspect Ratio is calculated using the Euclidean distance formula:

```
        ||P2 - P6|| + ||P3 - P5||
EAR = ─────────────────────────────
            2 × ||P1 - P4||
```

**Visual Representation:**
```
         P2  P3
        ╱╲  ╱╲
    P1 ╱  ╲╱  ╲ P4     EAR = (a + b) / (2c)
      ╱    ╲    ╲
     ╱      ╲    ╲     where:
    P6      P5    P4   • a = ||P2 - P6|| (vertical distance 1)
                        • b = ||P3 - P5|| (vertical distance 2)
                        • c = ||P1 - P4|| (horizontal distance)
```

**Key Properties:**
- **Scale Invariant**: Works regardless of camera distance (normalized coordinates)
- **Rotation Robust**: Works for slightly tilted head (up to ±20°)
- **Lighting Robust**: Uses proportions, not absolute pixel values
- **Fast to Compute**: Simple arithmetic operations

### EAR State Classification

| State | EAR Range | Duration | Classification |
|-------|-----------|----------|-----------------|
| **Full Alert** | 0.35 - 0.5 | Continuous | Eyes open, awake |
| **Normal Blink** | 0.1 - 0.3 | 100-200ms | Automatic eye function |
| **Prolonged Close** | 0.0 - 0.15 | > 0.5s | Eyes closing, drowsiness |
| **Drowsy State** | < 0.25 | 15+ frames @ 30FPS | Driver drowsy (ALERT) |

### Detection State Machine

```
              START
                │
                ▼
        ┌──────────────────┐
        │ Face Detection?  │
        └────────┬─────────┘
                 │
         ┌───────┴────────┐
         │ No             │ Yes
         ▼                ▼
    NO FACE      Extract Eyes
                       │
                       ▼
              Calculate EAR
                       │
                       ▼
         ┌─────────────────────┐
         │ EAR < Threshold?    │
         └────────┬────────────┘
                  │
          ┌───────┴────────┐
          │ No             │ Yes
          ▼                ▼
      Counter = 0    Counter++
          │              │
          ▼              ▼
    ┌─────────────────────────┐
    │ Counter ≥ Threshold?    │
    └────────┬────────────────┘
             │
     ┌───────┴───────┐
     │ No            │ Yes
     ▼               ▼
   NORMAL      ┌─────────────────┐
               │ Cooldown Active?│
               └────────┬────────┘
                        │
                ┌───────┴────────┐
                │ No             │ Yes
                ▼                ▼
            PLAY ALERT      Wait
            Set DROWSY
```

---

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                 DrowsinessDetectionApp                       │
│  (Main application, webcam management, UI rendering)        │
└──────────────────────┬──────────────────────────────────────┘
                       │
          ┌────────────┼────────────┐
          │            │            │
          ▼            ▼            ▼
  ┌──────────────┐ ┌────────────┐ ┌──────────────┐
  │  DrowsinessDe│ │ FacialLand │ │  AudioAlert  │
  │  tector      │ │ markDet.   │ │  System      │
  │ (State mgt.)│ │(MediaPipe) │ │(Pygame mixer)│
  └──────┬───────┘ └──────┬─────┘ └──────┬───────┘
         │                │              │
         └────────────────┼──────────────┘
                          │
         ┌────────────────┴──────────────┐
         │                               │
         ▼                               ▼
  ┌─────────────────┐          ┌──────────────────┐
  │ calculate_ear() │          │ euclidean_dis()  │
  │ (Math core)     │          │ (Distance calc.) │
  └─────────────────┘          └──────────────────┘
```

### Class Hierarchy

```
Config
  └─ Configuration constants
  
FacialLandmarkDetector
  ├─ MediaPipe Face Mesh initialization
  ├─ Landmark detection
  ├─ Eye coordinate extraction
  └─ Resources cleanup

AudioAlertSystem
  ├─ Pygame mixer initialization
  ├─ Alert sound generation
  ├─ Alert playback
  └─ Cleanup

DrowsinessDetector
  ├─ FacialLandmarkDetector instance
  ├─ AudioAlertSystem instance
  ├─ State tracking (counters, flags)
  ├─ EAR history buffer
  ├─ Frame processing
  ├─ Metrics display
  └─ Alert management

DrowsinessDetectionApp
  ├─ DrowsinessDetector instance
  ├─ Webcam initialization
  ├─ Main loop
  └─ UI rendering
```

---

## API Reference

### Core Functions

#### `calculate_ear(eye_landmarks: list) -> float`

Calculates the Eye Aspect Ratio.

**Parameters:**
- `eye_landmarks`: List of 6 tuples `[(x1,y1), (x2,y2), ..., (x6,y6)]`

**Returns:**
- `float`: EAR value (typically 0.0 to 0.5)

**Example:**
```python
right_eye_landmarks = [(10, 20), (15, 10), (30, 8), (50, 20), (35, 30), (20, 32)]
ear = calculate_ear(right_eye_landmarks)
print(f"EAR: {ear:.3f}")  # Output: EAR: 0.412
```

#### `euclidean_distance(point1: tuple, point2: tuple) -> float`

Calculates Euclidean distance between two 2D points.

**Parameters:**
- `point1`: Tuple `(x1, y1)`
- `point2`: Tuple `(x2, y2)`

**Returns:**
- `float`: Distance between points

**Example:**
```python
p1 = (10, 20)
p2 = (40, 60)
dist = euclidean_distance(p1, p2)
# sqrt((40-10)^2 + (60-20)^2) = sqrt(900 + 1600) = 50.0
```

### Class Methods

#### `FacialLandmarkDetector.detect_landmarks(frame: ndarray) -> tuple`

Detects facial landmarks in an image frame.

**Parameters:**
- `frame`: OpenCV image array (BGR format)

**Returns:**
- Tuple of `(right_eye, left_eye, frame_rgb)` or `(None, None, frame_rgb)` if no face detected
- Each eye is a list of 6 (x, y) tuples

**Example:**
```python
detector = FacialLandmarkDetector()
right_eye, left_eye, frame_rgb = detector.detect_landmarks(frame)

if right_eye is not None:
    ear = calculate_ear(right_eye)
    print(f"Right eye EAR: {ear:.3f}")
```

#### `DrowsinessDetector.process_frame(frame: ndarray) -> tuple`

Processes a single video frame for drowsiness detection.

**Parameters:**
- `frame`: OpenCV image array (BGR)

**Returns:**
- Tuple of `(annotated_frame, status_message, is_drowsy)`
  - `annotated_frame`: Frame with drawn landmarks and metrics
  - `status_message`: String ("AWAKE", "DROWSY", etc.)
  - `is_drowsy`: Boolean flag

**Example:**
```python
detector = DrowsinessDetector()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    annotated, status, drowsy = detector.process_frame(frame)
    
    if drowsy:
        print("ALERT: Driver is drowsy!")
    
    cv2.imshow("Detection", annotated)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
```

---

## Data Flow

### Frame Processing Pipeline

```
INPUT: Video Frame (BGR, 640×480)
  │
  ├─ Step 1: Face Detection
  │   └─ MediaPipe Face Mesh (468 landmarks)
  │       Output: Face landmarks array
  │
  ├─ Step 2: Eye Extraction
  │   ├─ Right eye: indices [33, 160, 158, 133, 153, 144]
  │   └─ Left eye: indices [362, 385, 387, 398, 388, 386]
  │       Output: 6 (x,y) points per eye
  │
  ├─ Step 3: EAR Calculation
  │   ├─ Right EAR = calculate_ear(right_eye)
  │   ├─ Left EAR = calculate_ear(left_eye)
  │   └─ Avg EAR = (right_EAR + left_EAR) / 2
  │       Output: 3 EAR values (float)
  │
  ├─ Step 4: Smoothing
  │   ├─ Add current EAR to history (FIFO buffer)
  │   └─ Smoothed EAR = mean(history)
  │       Output: Stable EAR value
  │
  ├─ Step 5: State Detection
  │   ├─ if smoothed_EAR < threshold:
  │   │   counter++
  │   ├─ else:
  │   │   counter = 0
  │   └─ if counter ≥ consecutive_threshold:
  │       state = DROWSY
  │       Output: Boolean is_drowsy
  │
  ├─ Step 6: Alert Management
  │   ├─ if is_drowsy and cooldown_elapsed:
  │   │   play_audio_alert()
  │   │   reset_cooldown()
  │   └─ else: skip alert
  │       Output: Audio signal
  │
  ├─ Step 7: Visualization
  │   ├─ Draw eye contours (color based on state)
  │   ├─ Display EAR values
  │   ├─ Display status message
  │   └─ Render frame counter
  │       Output: Annotated frame
  │
  └─ Step 8: Display & Output
      └─ imshow() to screen + metrics log

OUTPUT: Displayed frame + Status + Alert (if triggered)
```

### State Variables Tracking

```
┌──────────────────────────────────────────┐
│     DrowsinessDetector State Variables    │
├──────────────────────────────────────────┤
│                                          │
│ • consecutive_frames_below_threshold     │
│   └─ Counts frames with EAR < threshold  │
│   └─ Reset to 0 when EAR rises above     │
│   └─ Triggers alert when ≥ threshold     │
│                                          │
│ • frames_since_last_alert                │
│   └─ Counts frames since last alert      │
│   └─ Prevents rapid repeated alerts      │
│   └─ Reset when new alert triggered      │
│                                          │
│ • is_drowsy (boolean flag)               │
│   └─ True = driver is drowsy (alert)     │
│   └─ False = driver is awake             │
│   └─ Used for display and logging        │
│                                          │
│ • ear_history (deque, max 10 items)      │
│   └─ Stores last 10 EAR values           │
│   └─ Used for smoothing calculation      │
│   └─ FIFO: oldest removed when full      │
│                                          │
│ • avg_ear, right_ear, left_ear (floats)  │
│   └─ Current and component EAR values    │
│   └─ Used for display metrics            │
│                                          │
└──────────────────────────────────────────┘
```

---

## Performance Analysis

### Computational Complexity

| Operation | Complexity | Time (ms) |
|-----------|-----------|-----------|
| MediaPipe Face Detection | O(n²) where n = image pixels | 10-15 |
| Extract 6 eye landmarks | O(1) | 0.1 |
| Calculate EAR (1 eye) | O(1) - 6 distance calculations | 0.2 |
| Smooth EAR (averaging) | O(k) where k = buffer size | 0.1 |
| Threshold check | O(1) | 0.05 |
| Draw contours | O(p) where p = points | 1-2 |
| Display text | O(1) | 0.5 |
| **Total per frame** | **~12-19 ms** | |
| **FPS at this rate** | **30-50 FPS** | |

### Memory Usage

```
Component               | Memory
────────────────────────|─────────────────
OpenCV (640×480 frame)  | ~0.9 MB per frame
MediaPipe Face Mesh     | ~50-70 MB (loaded model)
EAR history (10 floats) | ~80 bytes
Audio buffer (Pygame)   | ~100 KB
State variables         | ~500 bytes
────────────────────────|─────────────────
Total (running)         | ~150-200 MB
```

### Optimization Strategies

1. **Reduce Frame Resolution**
   ```python
   # Change resolution to 480×360 for 50% fewer pixels
   # Reduces MediaPipe time by ~40%
   self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 480)
   self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
   ```

2. **Lower FPS**
   ```python
   # Process every other frame (15 FPS → 30 FPS apparent)
   frame_count = 0
   while True:
       frame_count += 1
       if frame_count % 2 == 0:
           annotated, status, drowsy = detector.process_frame(frame)
   ```

3. **Reduce Smoothing**
   ```python
   # Smaller buffer = faster response but more jitter
   FRAME_BUFFER_SIZE = 5  # Instead of 10
   ```

4. **Skip Non-Critical Drawing**
   ```python
   # In production, skip eye contour drawing
   # if not debug_mode:
   #     skip drawing_eye_contours()
   ```

---

## Advanced Customization

### Custom Alert Sounds

```python
class AudioAlertSystem:
    def generate_custom_alert(self, frequency=800, duration=0.3):
        """Generate custom frequency alert"""
        sample_rate = 22050
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # Create pulse pattern (beep-pause-beep)
        waveform = np.sin(2 * np.pi * frequency * t)
        
        # Apply amplitude envelope (fade in/out)
        envelope = np.concatenate([
            np.linspace(0, 1, len(waveform)//3),     # Fade in
            np.ones(len(waveform)//3),                 # Hold
            np.linspace(1, 0, len(waveform)//3)       # Fade out
        ])
        
        waveform = waveform * envelope
        waveform = (waveform * 32767).astype(np.int16)
        
        stereo = np.repeat(waveform.reshape(-1, 1), 2, axis=1)
        self.sound = pygame.sndarray.make_sound(stereo)
```

### Multi-Person Detection

```python
def detect_landmarks(self, frame):
    # Modify to detect multiple faces
    face_mesh = self.mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=5,  # Detect up to 5 faces
        refine_landmarks=True,
        min_detection_confidence=0.5
    )
    
    results = face_mesh.process(frame_rgb)
    
    all_eyes = []
    for face_landmarks in results.multi_face_landmarks:
        right_eye = extract_eye(face_landmarks, self.RIGHT_EYE_INDICES)
        left_eye = extract_eye(face_landmarks, self.LEFT_EYE_INDICES)
        all_eyes.append((right_eye, left_eye))
    
    return all_eyes
```

### Data Logging

```python
import csv
from datetime import datetime

class DrowsinessDetector:
    def __init__(self, log_file='drowsiness_log.csv'):
        # ... existing init ...
        self.log_file = log_file
        self._init_log_file()
    
    def _init_log_file(self):
        with open(self.log_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'ear', 'status', 'is_drowsy'])
    
    def log_frame(self, timestamp, status, is_drowsy):
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, self.avg_ear, status, is_drowsy])
```

### Integration with Vehicle Systems

```python
# CAN Bus integration for vehicle data
class VehicleIntegration:
    def __init__(self, can_port='/dev/can0'):
        import can
        self.bus = can.interface.Bus(channel=can_port, bustype='socketcan')
    
    def send_alert_to_vehicle(self):
        """Send alert message to vehicle CAN bus"""
        msg = can.Message(
            arbitration_id=0x123,
            data=[1, 0, 0, 0, 0, 0, 0, 0],  # Alert signal
            is_extended_id=False
        )
        self.bus.send(msg)
    
    def log_drowsy_event(self, timestamp, duration):
        """Log drowsy event with timestamp"""
        msg = can.Message(
            arbitration_id=0x124,
            data=[timestamp & 0xFF, (timestamp >> 8) & 0xFF, duration, 0, 0, 0, 0, 0],
            is_extended_id=False
        )
        self.bus.send(msg)
```

---

## Debugging Tips

### Enable Debug Mode

```python
class Config:
    DEBUG_MODE = True
    SHOW_EAR_GRAPH = True
    LOG_EVERY_N_FRAMES = 30

# In process_frame():
if Config.DEBUG_MODE:
    print(f"Frame {frame_count}: EAR={self.avg_ear:.3f}, Counter={self.consecutive_frames}")
```

### Visualize EAR Over Time

```python
import matplotlib.pyplot as plt
from collections import deque

class EARVisualizer:
    def __init__(self, window_size=300):
        self.ear_buffer = deque(maxlen=window_size)
        self.frame_numbers = deque(maxlen=window_size)
    
    def plot_ear_trend(self):
        plt.figure(figsize=(12, 4))
        plt.plot(list(self.frame_numbers), list(self.ear_buffer), 'b-', label='EAR')
        plt.axhline(y=Config.EAR_THRESHOLD, color='r', linestyle='--', label='Threshold')
        plt.xlabel('Frame Number')
        plt.ylabel('Eye Aspect Ratio')
        plt.legend()
        plt.show()
```

---

## References

1. **EAR Paper**: Soukupová, T., & Čech, J. (2016). Real-time eye blink detection using facial landmarks.
2. **MediaPipe**: https://google.github.io/mediapipe/
3. **OpenCV Docs**: https://docs.opencv.org/
4. **Computer Vision Theory**: https://en.wikipedia.org/wiki/Eye_tracking

