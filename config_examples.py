"""
Configuration Examples for Different Scenarios
Copy these settings to drowsiness_detector.py to optimize for your use case
"""

# ============================================================================
# SCENARIO 1: VEHICLE DRIVER MONITORING (Default - Production)
# ============================================================================
# Best for real vehicles with varying lighting conditions
# Emphasis on avoiding false alarms while detecting real drowsiness

class Config_Vehicle:
    EAR_THRESHOLD = 0.25  # Standard threshold
    CONSECUTIVE_FRAMES_THRESHOLD = 15  # ~0.5 seconds at 30 FPS
    FRAME_BUFFER_SIZE = 10  # Moderate smoothing
    ALERT_COOLDOWN = 30  # 1 second between alerts
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480


# ============================================================================
# SCENARIO 2: SENSITIVE DETECTION (Low Tolerance)
# ============================================================================
# Use when: You want to catch every sign of drowsiness
# Trade-off: May have more false positives

class Config_SensitiveDetection:
    EAR_THRESHOLD = 0.28  # Higher threshold (stricter)
    CONSECUTIVE_FRAMES_THRESHOLD = 8  # Lower frame count needed
    FRAME_BUFFER_SIZE = 5  # Less smoothing, faster response
    ALERT_COOLDOWN = 15  # Alert more frequently
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480


# ============================================================================
# SCENARIO 3: RELAXED DETECTION (High Tolerance)
# ============================================================================
# Use when: You want fewer false alarms
# Trade-off: May miss early signs of drowsiness

class Config_RelaxedDetection:
    EAR_THRESHOLD = 0.20  # Lower threshold (lenient)
    CONSECUTIVE_FRAMES_THRESHOLD = 25  # Higher frame count needed
    FRAME_BUFFER_SIZE = 15  # Heavy smoothing
    ALERT_COOLDOWN = 60  # Alert less frequently
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480


# ============================================================================
# SCENARIO 4: OFFICE/STUDY MONITORING
# ============================================================================
# Use when: Monitoring alertness during work/study
# Optimized for consistent indoor lighting

class Config_Office:
    EAR_THRESHOLD = 0.26  # Slightly stricter
    CONSECUTIVE_FRAMES_THRESHOLD = 12  # Faster detection
    FRAME_BUFFER_SIZE = 8  # Good smoothing
    ALERT_COOLDOWN = 45  # Reasonable cooldown
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600


# ============================================================================
# SCENARIO 5: LOW-LIGHT CONDITIONS
# ============================================================================
# Use when: Poor lighting (night driving, dimly lit room)
# Note: System works better with good lighting, but these help

class Config_LowLight:
    EAR_THRESHOLD = 0.23  # More sensitive threshold
    CONSECUTIVE_FRAMES_THRESHOLD = 10  # Faster response
    FRAME_BUFFER_SIZE = 12  # More smoothing for stability
    ALERT_COOLDOWN = 25
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480


# ============================================================================
# SCENARIO 6: HIGH-PERFORMANCE (Optimized for Speed)
# ============================================================================
# Use when: Running on low-end hardware or need maximum FPS

class Config_HighPerformance:
    EAR_THRESHOLD = 0.25
    CONSECUTIVE_FRAMES_THRESHOLD = 15
    FRAME_BUFFER_SIZE = 5  # Minimal smoothing
    ALERT_COOLDOWN = 30
    SCREEN_WIDTH = 480
    SCREEN_HEIGHT = 360  # Lower resolution


# ============================================================================
# SCENARIO 7: HIGH-ACCURACY (Maximum Smoothing)
# ============================================================================
# Use when: You want the most stable and accurate readings
# Trade-off: Slower response, higher latency

class Config_HighAccuracy:
    EAR_THRESHOLD = 0.25
    CONSECUTIVE_FRAMES_THRESHOLD = 20  # More frames needed
    FRAME_BUFFER_SIZE = 20  # Heavy smoothing
    ALERT_COOLDOWN = 60  # Long cooldown for stability
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600


# ============================================================================
# SCENARIO 8: CUSTOM PERSONALIZED
# ============================================================================
# Use this template to create a custom configuration
# Run utilities.py -> "Run EAR Calibration" to find optimal threshold

class Config_Personalized:
    # Calibrate this value using the calibration tool
    EAR_THRESHOLD = 0.25  # Adjust based on your face
    
    # How long (frames) must eyes be closed before alert
    CONSECUTIVE_FRAMES_THRESHOLD = 15  # ~0.5s at 30 FPS
    
    # How many frames to average for smoothing
    FRAME_BUFFER_SIZE = 10
    
    # Wait this many frames before allowing next alert
    ALERT_COOLDOWN = 30
    
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480


# ============================================================================
# HOW TO USE THESE CONFIGURATIONS
# ============================================================================

"""
Option 1: Copy and Paste
------------------------
1. Open drowsiness_detector.py
2. Find the Config class definition
3. Replace the values with values from your chosen scenario above
4. Save and run: python drowsiness_detector.py

Option 2: Create Custom Config File
-----------------------------------
1. Save this file as config.py in the same directory
2. In drowsiness_detector.py, add at the top:
   from config import Config_Vehicle as Config
   # or use Config_Office, Config_SensitiveDetection, etc.

Option 3: Use Command-Line Override
-----------------------------------
# Edit drowsiness_detector.py to accept command-line arguments
import sys

if len(sys.argv) > 1:
    if sys.argv[1] == 'sensitive':
        from config import Config_SensitiveDetection as Config
    elif sys.argv[1] == 'office':
        from config import Config_Office as Config

# Then run: python drowsiness_detector.py office
"""


# ============================================================================
# TUNING GUIDE
# ============================================================================

"""
PARAMETER EXPLANATION AND TUNING GUIDE
========================================

1. EAR_THRESHOLD (Eye Aspect Ratio Threshold)
   ─────────────────────────────────────────
   • What it does: Defines what EAR value indicates closed/drowsy eyes
   • Range: 0.15 - 0.35 (system works best in this range)
   • Typical values:
     - Open eyes: 0.35 - 0.5
     - Normal blink: 0.1 - 0.3
     - Drowsy/closed: < 0.2
   
   Adjust if:
   ├─ Too many false alarms → Increase (0.25 → 0.30)
   └─ Missing drowsiness → Decrease (0.25 → 0.20)

   CALIBRATION TIP: Run utilities.py -> Calibration to find your personal optimal value


2. CONSECUTIVE_FRAMES_THRESHOLD (Frames Until Alert)
   ───────────────────────────────────────────────
   • What it does: How many frames EAR must be below threshold before alert
   • At 30 FPS: 15 frames ≈ 0.5 seconds
   • Typical blink duration: 100-200ms (3-6 frames)
   
   Adjust if:
   ├─ Too many false alarms → Increase (15 → 20)
   ├─ Too sensitive to blinks → Increase (15 → 25)
   └─ Not detecting drowsiness → Decrease (15 → 10)

   Formula: Duration in seconds = Threshold / 30
   ├─ 10 frames = ~0.33s
   ├─ 15 frames = ~0.50s
   ├─ 20 frames = ~0.67s
   └─ 25 frames = ~0.83s


3. FRAME_BUFFER_SIZE (Smoothing Window)
   ────────────────────────────────────
   • What it does: How many frames to average for smooth EAR values
   • Higher = smoother but slower response
   • Lower = faster but jittery
   
   Adjust if:
   ├─ EAR values jumping around → Increase (10 → 15)
   ├─ Need faster response → Decrease (10 → 5)
   └─ Values too unstable → Increase (10 → 20)

   Guidelines:
   ├─ 5-8: Fast but noisy (high performance)
   ├─ 10-12: Balanced (most applications)
   └─ 15-20: Very smooth (maximum stability)


4. ALERT_COOLDOWN (Wait Between Alerts)
   ───────────────────────────────────
   • What it does: Frames to wait before next alert can trigger
   • Prevents alert spam for continuous drowsiness
   • At 30 FPS: 30 frames ≈ 1 second
   
   Adjust if:
   ├─ Too many repeated alerts → Increase (30 → 60)
   ├─ Want more frequent alerts → Decrease (30 → 15)
   └─ Alert seems to come too quickly → Increase


RECOMMENDED COMBINATIONS
========================

Scenario: Drowsy Quickly on Highway
   EAR_THRESHOLD = 0.27
   CONSECUTIVE_FRAMES_THRESHOLD = 10
   FRAME_BUFFER_SIZE = 8
   ALERT_COOLDOWN = 20

Scenario: Long-Distance Truck Driver
   EAR_THRESHOLD = 0.25
   CONSECUTIVE_FRAMES_THRESHOLD = 15
   FRAME_BUFFER_SIZE = 12
   ALERT_COOLDOWN = 45

Scenario: Office Worker Monitoring
   EAR_THRESHOLD = 0.26
   CONSECUTIVE_FRAMES_THRESHOLD = 12
   FRAME_BUFFER_SIZE = 10
   ALERT_COOLDOWN = 40

Scenario: Exam Proctoring
   EAR_THRESHOLD = 0.28
   CONSECUTIVE_FRAMES_THRESHOLD = 8
   FRAME_BUFFER_SIZE = 8
   ALERT_COOLDOWN = 15
"""
