# 🏗️ System Architecture & Design Patterns

## Overview Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│              DROWSINESS DETECTION SYSTEM ARCHITECTURE             │
└──────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                        INPUT LAYER                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           Webcam (USB Camera)                            │   │
│  │  • Resolution: 640×480 (configurable)                   │   │
│  │  • Frame Rate: 30 FPS (configurable)                    │   │
│  │  • Format: BGR (OpenCV standard)                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   PROCESSING LAYER 1: DETECTION                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │      FacialLandmarkDetector (MediaPipe)                 │   │
│  │  ┌────────────────────────────────────────────────────┐ │   │
│  │  │ 1. Convert BGR → RGB                              │ │   │
│  │  │ 2. Run Face Mesh (468 landmarks)                  │ │   │
│  │  │ 3. Extract eye landmark indices                   │ │   │
│  │  │ 4. Convert normalized → pixel coordinates        │ │   │
│  │  │ 5. Return eye points for both eyes               │ │   │
│  │  └────────────────────────────────────────────────────┘ │   │
│  │                                                          │   │
│  │  Outputs:                                              │   │
│  │  • right_eye: [(x1,y1), (x2,y2), ..., (x6,y6)]       │   │
│  │  • left_eye: [(x1,y1), (x2,y2), ..., (x6,y6)]        │   │
│  │  • frame_rgb: RGB copy of original                     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              PROCESSING LAYER 2: EAR CALCULATION                 │
│  ┌────────────┐  ┌────────────┐  ┌──────────────────────────┐  │
│  │ Right Eye  │  │  Left Eye  │  │ euclidean_distance()     │  │
│  │ EAR Calc   │  │ EAR Calc   │  │ • Calculates ||p1-p2||   │  │
│  │            │  │            │  │ • Used 6 times per frame │  │
│  │ 3 distance │  │ 3 distance │  └──────────────────────────┘  │
│  │ calculations│  │ calculations│                              │
│  └────────────┘  └────────────┘                                │
│         │               │                                       │
│         └───────┬───────┘                                       │
│                 ▼                                               │
│         ┌──────────────────┐                                    │
│         │  Average EARs    │                                    │
│         │  (R + L) / 2     │                                    │
│         └──────────────────┘                                    │
│                 │                                               │
│         Outputs: avg_ear, right_ear, left_ear                  │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│            PROCESSING LAYER 3: STATE MANAGEMENT                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           Smoothing (Moving Average)                     │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │ • Maintain deque of last 10 EAR values            │ │   │
│  │  │ • Calculate mean (smoothed_ear)                   │ │   │
│  │  │ • Reduces jitter and noise                        │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           │                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Threshold Checking                              │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │ if smoothed_ear < EAR_THRESHOLD (0.25):           │ │   │
│  │  │     consecutive_counter++                          │ │   │
│  │  │ else:                                               │ │   │
│  │  │     consecutive_counter = 0                        │ │   │
│  │  │                                                     │ │   │
│  │  │ if consecutive_counter ≥ 15:                       │ │   │
│  │  │     is_drowsy = True                               │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           │                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Alert Cooldown Management                        │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │ • Prevent alert spam with 30-frame cooldown        │ │   │
│  │  │ • frames_since_last_alert counter                  │ │   │
│  │  │ • Reset when new alert triggers                    │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  State Variables Maintained:                                    │
│  • consecutive_frames_below_threshold (0-15+)                  │
│  • frames_since_last_alert (0-60)                              │
│  • is_drowsy (boolean)                                          │
│  • ear_history (deque of 10 floats)                            │
└─────────────────────────────────────────────────────────────────┘
                           │
                 ┌─────────┴─────────┐
                 │                   │
         ┌───────▼────────┐   ┌──────▼────────┐
         │  is_drowsy=    │   │ Alert Status  │
         │  False/True    │   │ & Cooldown    │
         └───────┬────────┘   └──────┬────────┘
                 │                   │
                 └─────────┬─────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│           PROCESSING LAYER 4: ALERTS & NOTIFICATIONS             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Audio Alert System (Pygame)                      │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │ if is_drowsy and cooldown_elapsed:                │ │   │
│  │  │     • Generate 1kHz sine wave (200ms)             │ │   │
│  │  │     • Play through system speakers                │ │   │
│  │  │     • Reset cooldown counter                      │ │   │
│  │  │                                                     │ │   │
│  │  │ Output: Beeping sound to speaker                  │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│          PROCESSING LAYER 5: VISUALIZATION & OUTPUT              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │        Frame Annotation (OpenCV)                         │   │
│  │  1. Draw Eye Contours                                   │   │
│  │     • Color: Green (AWAKE) / Orange (WARNING) / Red    │   │
│  │     • Polylines around 6 eye landmarks                 │   │
│  │                                                          │   │
│  │  2. Display Metrics                                     │   │
│  │     • EAR value (large text, main status)              │   │
│  │     • Right/Left EAR (individual values)               │   │
│  │     • Consecutive frames counter                        │   │
│  │     • Threshold line for reference                      │   │
│  │                                                          │   │
│  │  3. Status Message                                      │   │
│  │     • "✓ AWAKE" (green)                                 │   │
│  │     • "⚠️ DROWSY (Detecting...)" (orange)              │   │
│  │     • "⚠️ DROWSY - ALERT!" (red)                       │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      OUTPUT LAYER                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  1. Live Display (OpenCV imshow)                        │   │
│  │     • Window: "AI Driver Drowsiness Detection System"   │   │
│  │     • FPS: ~30 (depends on processing)                  │   │
│  │     • Size: Configurable (default 640×480)             │   │
│  │                                                          │   │
│  │  2. Console Output (Logging)                            │   │
│  │     • Status updates (every 30 frames)                  │   │
│  │     • Alert triggers                                    │   │
│  │     • Error messages                                    │   │
│  │                                                          │   │
│  │  3. Audio Alert (Pygame Speaker)                        │   │
│  │     • Beeping sound when drowsy detected               │   │
│  │     • 1kHz frequency, 200ms duration                   │   │
│  │     • Auto-muted during cooldown                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Class Relationships

```
┌────────────────────────────────────────┐
│         DrowsinessDetectionApp         │
│  (Main Application Controller)         │
├────────────────────────────────────────┤
│ Responsibilities:                      │
│ • Manage webcam capture                │
│ • Control main event loop              │
│ • Handle UI display                    │
│ • Keyboard input processing            │
│ • Resource cleanup                     │
└────────────────────────────────────────┘
         │                          │
         │ uses                     │ uses
         ▼                          ▼
┌──────────────────────────┐  ┌─────────────────────────────┐
│  DrowsinessDetector      │  │  OpenCV VideoCapture        │
│  (Detection Engine)      │  │  (Webcam Input)             │
├──────────────────────────┤  └─────────────────────────────┘
│ Responsibilities:        │
│ • Process frames         │
│ • Calculate EAR          │
│ • Manage state           │
│ • Trigger alerts         │
│ • Generate output        │
└──────────────────────────┘
         │          │
    uses │          │ uses
         ▼          ▼
    ┌──────────────────────────┐   ┌────────────────────────┐
    │ FacialLandmarkDetector   │   │ AudioAlertSystem       │
    │ (Face Recognition)       │   │ (Audio Alerts)         │
    ├──────────────────────────┤   ├────────────────────────┤
    │ Responsibilities:        │   │ Responsibilities:      │
    │ • Initialize MediaPipe   │   │ • Generate sound       │
    │ • Detect landmarks       │   │ • Play alerts          │
    │ • Extract eye points     │   │ • Manage audio device  │
    │ • Return coordinates     │   └────────────────────────┘
    └──────────────────────────┘

┌──────────────────────────────┐
│ Utility Functions            │
├──────────────────────────────┤
│ • calculate_ear()            │
│ • euclidean_distance()       │
│ • Config (static settings)   │
└──────────────────────────────┘
```

---

## Data Flow - Frame Processing

```
Input: Raw BGR Frame (640×480, np.ndarray)
  │
  ├─ Frame Capture (OpenCV)
  │  └─ cap.read() → (ret, frame)
  │
  ├─ Face Detection
  │  │ FacialLandmarkDetector.detect_landmarks(frame)
  │  └─ MediaPipe Face Mesh
  │     └─ Returns 468 facial landmarks (normalized 0-1)
  │
  ├─ Eye Extraction
  │  ├─ Right eye indices: [33, 160, 158, 133, 153, 144]
  │  │  └─ Scale to pixel coordinates (0-w, 0-h)
  │  └─ Left eye indices: [362, 385, 387, 398, 388, 386]
  │     └─ Scale to pixel coordinates
  │
  ├─ EAR Calculation
  │  ├─ calculate_ear(right_eye)
  │  │  ├─ Calculate 3 distances: ||p2-p6||, ||p3-p5||, ||p1-p4||
  │  │  └─ Return (V1 + V2) / (2×H)
  │  ├─ calculate_ear(left_eye)
  │  └─ Average: (right_ear + left_ear) / 2
  │
  ├─ Smoothing
  │  ├─ Add avg_ear to history deque (max 10 items)
  │  └─ smoothed_ear = mean(history)
  │
  ├─ State Detection
  │  ├─ If smoothed_ear < threshold (0.25):
  │  │  └─ consecutive_counter++
  │  ├─ Else:
  │  │  └─ consecutive_counter = 0
  │  ├─ If consecutive_counter ≥ 15:
  │  │  └─ is_drowsy = True
  │  └─ Else:
  │     └─ is_drowsy = False
  │
  ├─ Alert Management
  │  ├─ frames_since_last_alert++
  │  ├─ If is_drowsy AND frames_since_last_alert ≥ cooldown:
  │  │  ├─ Play audio alert (beep)
  │  │  └─ Reset frames_since_last_alert = 0
  │  └─ Else: No alert
  │
  ├─ Visualization
  │  ├─ Draw eye contours (color based on state)
  │  ├─ Add EAR metrics text
  │  ├─ Add status message
  │  └─ Add frame counters
  │
  └─ Output
     ├─ Return annotated frame for display
     ├─ Print console status (every 30 frames)
     └─ Return state for logging
```

---

## State Machine Logic

```
START
  │
  ▼
┌──────────────────────────────────────┐
│  Initialize Detector & Webcam        │
│  • Load MediaPipe model              │
│  • Initialize Pygame mixer           │
│  • Start video capture               │
│  • Set state variables to 0/False    │
└──────────────────────────────────────┘
  │
  └─► MAIN LOOP (While True)
      │
      ├─ FRAME_CAPTURE
      │  └─ Read next frame from webcam
      │
      ├─ FACE_DETECTION
      │  ├─ If face found:
      │  │   └─► goto LANDMARK_EXTRACTION
      │  └─ If NO face:
      │      ├─ Display "NO FACE DETECTED"
      │      ├─ Reset counters to 0
      │      └─► goto DISPLAY_FRAME
      │
      ├─ LANDMARK_EXTRACTION
      │  ├─ Extract right eye (6 points)
      │  ├─ Extract left eye (6 points)
      │  └─► goto EAR_CALCULATION
      │
      ├─ EAR_CALCULATION
      │  ├─ Calculate right EAR
      │  ├─ Calculate left EAR
      │  ├─ Average them
      │  └─► goto SMOOTHING
      │
      ├─ SMOOTHING
      │  ├─ Add to history buffer
      │  ├─ Calculate moving average
      │  └─► goto THRESHOLD_CHECK
      │
      ├─ THRESHOLD_CHECK
      │  ├─ If smoothed_ear < threshold:
      │  │   └─► goto INCREMENT_COUNTER
      │  └─ If smoothed_ear ≥ threshold:
      │      └─► goto RESET_COUNTER
      │
      ├─ INCREMENT_COUNTER
      │  ├─ counter++
      │  ├─ If counter ≥ consecutive_threshold:
      │  │   ├─ is_drowsy = True
      │  │   └─► goto ALERT_CHECK
      │  └─► goto ALERT_CHECK
      │
      ├─ RESET_COUNTER
      │  ├─ counter = 0
      │  ├─ is_drowsy = False
      │  └─► goto ALERT_CHECK
      │
      ├─ ALERT_CHECK
      │  ├─ cooldown_counter++
      │  ├─ If is_drowsy AND cooldown_counter ≥ cooldown_threshold:
      │  │   ├─ PLAY_AUDIO_ALERT
      │  │   ├─ cooldown_counter = 0
      │  │   └─► goto VISUALIZATION
      │  └─ Else:
      │      └─► goto VISUALIZATION
      │
      ├─ VISUALIZATION
      │  ├─ Draw eye contours
      │  ├─ Display metrics
      │  ├─ Add status message
      │  └─► goto DISPLAY_FRAME
      │
      ├─ DISPLAY_FRAME
      │  ├─ Show frame in window
      │  ├─ Print status (if time)
      │  └─► CHECK_USER_INPUT
      │
      ├─ CHECK_USER_INPUT
      │  ├─ If 'q' pressed:
      │  │   └─► goto CLEANUP
      │  └─ Else:
      │      └─► goto FRAME_CAPTURE (loop)
      │
      └─► CLEANUP
         ├─ Release webcam
         ├─ Close MediaPipe
         ├─ Close Pygame
         ├─ Close windows
         └─ EXIT

END
```

---

## Memory Layout

```
Runtime Memory Allocation
═════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────┐
│ Python Runtime & Libraries (~50 MB)                │
│ • numpy, scipy                                      │
│ • opencv-python compiled libraries                  │
│ • mediapipe model files                            │
└─────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│ Application Objects (~10-20 MB)                    │
│ ┌─────────────────────────────────────────────────┐│
│ │ DrowsinessDetectionApp                          ││
│ │ • cap (VideoCapture) → ~0.9 MB per frame buffer││
│ │ • detector (DrowsinessDetector)                 ││
│ │ • Various state variables                       ││
│ └─────────────────────────────────────────────────┘│
│ ┌─────────────────────────────────────────────────┐│
│ │ DrowsinessDetector                              ││
│ │ • landmark_detector                             ││
│ │ • alert_system (Pygame)                         ││
│ │ • ear_history (deque, max 10 floats)           ││
│ │ • State: counter, cooldown, drowsy flag        ││
│ │ • Metrics: avg_ear, right_ear, left_ear        ││
│ └─────────────────────────────────────────────────┘│
│ ┌─────────────────────────────────────────────────┐│
│ │ FacialLandmarkDetector                          ││
│ │ • mp_face_mesh.FaceMesh (neural network)        ││
│ │ • mp.solutions.drawing_utils                    ││
│ └─────────────────────────────────────────────────┘│
│ ┌─────────────────────────────────────────────────┐│
│ │ AudioAlertSystem                                ││
│ │ • pygame.mixer (100 KB)                         ││
│ │ • self.sound (audio sample ~50 KB)              ││
│ └─────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│ Frame Processing Buffers (~5-10 MB)                │
│ • Current frame: 640×480×3 = 900 KB (BGR)         │
│ • Processing buffer: 900 KB                        │
│ • Output frame: 900 KB                             │
└─────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│ TOTAL: ~150-200 MB during execution                │
└─────────────────────────────────────────────────────┘
```

---

## Performance Characteristics

```
Timeline for Single Frame Processing (33 ms @ 30 FPS)
════════════════════════════════════════════════════════

Frame Capture:           2 ms  │##
Face Detection:         10 ms  │##########
Eye Extraction:          0.5 ms│#
EAR Calculation:         0.5 ms│#
Smoothing:               0.1 ms│#
State Detection:         0.1 ms│#
Alert Management:        0.1 ms│#
Visualization:           3 ms  │###
Display/Output:          2 ms  │##
                        ────────────
TOTAL:                  18 ms  │###########
Headroom:               15 ms  │(cushion before frame drop)

CPU Usage: ~15-20% on modern processor
GPU Usage: 5-10% (OpenCV GPU acceleration optional)
```

---

## Threading Considerations

**Current Design**: Single-threaded (sequential processing)

```
Main Thread
  ├─ Capture frame (blocking)
  ├─ Process frame (CPU intensive)
  ├─ Display frame
  └─ Loop back
```

**For future optimization** (Multi-threaded):

```
Thread 1: Capture Thread
  └─ cap.read() → frame buffer

Thread 2: Processing Thread
  ├─ Read from buffer
  ├─ Process (EAR, state)
  └─ Write to output buffer

Thread 3: Display Thread
  ├─ Read from output buffer
  ├─ imshow()
  └─ Handle input
```

---

## Error Handling Strategy

```
Level 1: System Errors
  └─ Webcam open failure
     → Catch: cv2.error
     → Action: Exit with error message

Level 2: Processing Errors
  └─ Face not detected
     → Catch: None (graceful degradation)
     → Action: Display "NO FACE" status

Level 3: Audio Errors
  └─ Sound playback failure
     → Catch: pygame.error
     → Action: Print warning, continue

Level 4: User Input Errors
  └─ Invalid configuration
     → Catch: ValueError, TypeError
     → Action: Use defaults, log warning
```

---

## Design Patterns Used

1. **Observer Pattern**: Alert system observes drowsiness state
2. **Singleton Pattern**: Config class (static settings)
3. **Strategy Pattern**: Multiple detection configurations
4. **Facade Pattern**: DrowsinessDetector hides complexity
5. **State Pattern**: Alert cooldown state management
6. **Template Method**: Frame processing pipeline

