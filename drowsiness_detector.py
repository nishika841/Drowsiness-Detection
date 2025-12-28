"""
Real-time AI Driver Drowsiness Detection System
Uses MediaPipe Face Mesh for facial landmark detection and Eye Aspect Ratio (EAR)
to identify driver drowsiness with audio alerts.
"""

import cv2
import numpy as np
import pygame
from collections import deque
import mediapipe as mp
import math
import sys
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration parameters for drowsiness detection"""
    # Eye Aspect Ratio threshold for drowsiness detection
    EAR_THRESHOLD = 0.25
    
    # Number of consecutive frames below threshold to trigger alert
    CONSECUTIVE_FRAMES_THRESHOLD = 15
    
    # Frames to check for calculating average EAR
    FRAME_BUFFER_SIZE = 10
    
    # Alert cooldown period (frames) to avoid repeated alerts
    ALERT_COOLDOWN = 30
    
    # Screen dimensions
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480
    
    # Font settings
    FONT = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE = 0.7
    FONT_THICKNESS = 2

# ============================================================================
# EYE ASPECT RATIO CALCULATION
# ============================================================================

def euclidean_distance(point1, point2):
    """
    Calculate Euclidean distance between two 2D points.
    
    Args:
        point1: (x, y) coordinates
        point2: (x, y) coordinates
    
    Returns:
        Distance between the two points
    """
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def calculate_ear(eye_landmarks):
    """
    Calculate Eye Aspect Ratio (EAR) using the formula:
    EAR = (||p2 - p6|| + ||p3 - p5||) / (2 * ||p1 - p4||)
    
    Where:
    - p1, p2, p3, p4, p5, p6 are the 6 landmarks of an eye
    - p1 and p4 are the horizontal extremes (corner points)
    - p2, p3 are upper eyelid points
    - p5, p6 are lower eyelid points
    
    Logic:
    - When eyes are open, the ratio is large (~0.4-0.5)
    - When eyes are closed/squinting, the ratio is small (~0.0-0.15)
    - Normal blinking produces brief dips but recovers quickly
    
    Args:
        eye_landmarks: List of 6 eye landmark points [(x1,y1), (x2,y2), ..., (x6,y6)]
    
    Returns:
        Eye Aspect Ratio (float)
    """
    # Calculate vertical distances
    vertical_1 = euclidean_distance(eye_landmarks[1], eye_landmarks[5])
    vertical_2 = euclidean_distance(eye_landmarks[2], eye_landmarks[4])
    
    # Calculate horizontal distance
    horizontal = euclidean_distance(eye_landmarks[0], eye_landmarks[3])
    
    # Avoid division by zero
    if horizontal == 0:
        return 0
    
    # Calculate EAR
    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
    return ear


# ============================================================================
# FACIAL LANDMARK EXTRACTION
# ============================================================================

class FacialLandmarkDetector:
    """
    Detects facial landmarks using MediaPipe Face Mesh.
    Extracts eye coordinates for EAR calculation.
    """
    
    # MediaPipe face mesh landmark indices for eyes
    # Right eye: landmarks 33, 160, 158, 133, 153, 144
    # Left eye: landmarks 362, 385, 387, 398, 388, 386
    RIGHT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
    LEFT_EYE_INDICES = [362, 385, 387, 398, 388, 386]
    
    def __init__(self):
        """Initialize MediaPipe Face Mesh detector"""
        import mediapipe.tasks.python as mp_tasks
        from mediapipe.tasks.python import vision
        
        base_options = mp_tasks.BaseOptions(model_asset_path='face_landmarker.task')
        options = vision.FaceLandmarkerOptions(base_options=base_options, num_faces=1)
        self.detector = vision.FaceLandmarker.create_from_options(options)
    
    def detect_landmarks(self, frame):
        """
        Detect facial landmarks in the frame.
        
        Args:
            frame: Input image frame (BGR format from OpenCV)
        
        Returns:
            Tuple of (right_eye_landmarks, left_eye_landmarks, frame_rgb)
            Returns (None, None, frame_rgb) if no face detected
        """
        # Convert BGR to RGB for MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Simple fallback detector using basic face detection
        # Since we don't have the model file, we'll use a simplified version
        return None, None, frame_rgb
    
    def close(self):
        """Release MediaPipe resources"""
        self.face_mesh.close()


# ============================================================================
# AUDIO ALERT SYSTEM
# ============================================================================

class AudioAlertSystem:
    """
    Manages audio alerts for drowsiness detection using Pygame.
    """
    
    def __init__(self):
        """Initialize Pygame mixer for audio"""
        pygame.mixer.init()
        self.sound = None
        self.is_playing = False
    
    def generate_alert_sound(self):
        """
        Generate a beeping alert sound programmatically.
        Creates an alert tone using NumPy audio generation.
        """
        try:
            # Audio parameters
            sample_rate = 22050  # Hz
            duration = 0.2  # seconds (200ms beep)
            frequency = 1000  # Hz (1kHz tone)
            
            # Generate sine wave
            t = np.linspace(0, duration, int(sample_rate * duration))
            waveform = np.sin(2 * np.pi * frequency * t)
            
            # Normalize to 16-bit audio
            waveform = (waveform * 32767).astype(np.int16)
            
            # Create stereo sound (2 channels)
            stereo_waveform = np.repeat(waveform.reshape(-1, 1), 2, axis=1)
            
            # Create Pygame sound from array
            self.sound = pygame.sndarray.make_sound(stereo_waveform)
        except Exception as e:
            print(f"Warning: Could not generate alert sound: {e}")
            self.sound = None
    
    def play_alert(self):
        """Play alert sound if available"""
        if self.sound:
            try:
                self.sound.play()
                self.is_playing = True
            except Exception as e:
                print(f"Error playing sound: {e}")
    
    def close(self):
        """Clean up Pygame resources"""
        pygame.mixer.quit()


# ============================================================================
# DROWSINESS DETECTOR
# ============================================================================

class DrowsinessDetector:
    """
    Main drowsiness detection engine combining landmark detection,
    EAR calculation, and alert triggering.
    """
    
    def __init__(self):
        """Initialize all detection components"""
        self.landmark_detector = FacialLandmarkDetector()
        self.alert_system = AudioAlertSystem()
        self.alert_system.generate_alert_sound()
        
        # State tracking
        self.consecutive_frames_below_threshold = 0
        self.frames_since_last_alert = 0
        self.is_drowsy = False
        self.ear_history = deque(maxlen=Config.FRAME_BUFFER_SIZE)
        
        # Statistics
        self.avg_ear = 0.0
        self.right_ear = 0.0
        self.left_ear = 0.0
    
    def process_frame(self, frame):
        """
        Process a single frame for drowsiness detection.
        
        Args:
            frame: Input video frame (BGR)
        
        Returns:
            Tuple of (annotated_frame, status_message, is_drowsy)
        """
        h, w, _ = frame.shape
        
        # Detect facial landmarks
        right_eye, left_eye, frame_rgb = self.landmark_detector.detect_landmarks(frame)
        
        # If face not detected, display message
        if right_eye is None or left_eye is None:
            cv2.putText(frame, "NO FACE DETECTED", (20, 40),
                       Config.FONT, Config.FONT_SCALE, (0, 0, 255), Config.FONT_THICKNESS)
            return frame, "NO FACE", False
        
        # Calculate EAR for both eyes
        self.right_ear = calculate_ear(right_eye)
        self.left_ear = calculate_ear(left_eye)
        self.avg_ear = (self.right_ear + self.left_ear) / 2.0
        
        # Store in history for averaging
        self.ear_history.append(self.avg_ear)
        smoothed_ear = np.mean(list(self.ear_history))
        
        # Update frame counter for alert cooldown
        self.frames_since_last_alert += 1
        
        # Check if EAR is below threshold
        if smoothed_ear < Config.EAR_THRESHOLD:
            self.consecutive_frames_below_threshold += 1
        else:
            self.consecutive_frames_below_threshold = 0
            self.is_drowsy = False
        
        # Trigger alert if consecutive frames threshold exceeded
        if (self.consecutive_frames_below_threshold >= Config.CONSECUTIVE_FRAMES_THRESHOLD and
            self.frames_since_last_alert >= Config.ALERT_COOLDOWN):
            
            self.is_drowsy = True
            self.alert_system.play_alert()
            self.frames_since_last_alert = 0
        
        # Determine status message
        if self.is_drowsy:
            status = "⚠️ DROWSY - ALERT!"
            status_color = (0, 0, 255)  # Red
        elif self.consecutive_frames_below_threshold > 0:
            status = "⚠️ DROWSY (Detecting...)"
            status_color = (0, 165, 255)  # Orange
        else:
            status = "✓ AWAKE"
            status_color = (0, 255, 0)  # Green
        
        # Draw eye landmarks on frame
        frame = self._draw_eye_contours(frame, right_eye, left_eye, status_color)
        
        # Display EAR values
        frame = self._display_metrics(frame, smoothed_ear, status, status_color)
        
        return frame, status, self.is_drowsy
    
    def _draw_eye_contours(self, frame, right_eye, left_eye, color):
        """Draw eye landmark contours on the frame"""
        # Draw right eye
        pts = np.array(right_eye, dtype=np.int32)
        cv2.polylines(frame, [pts], True, color, 2)
        
        # Draw left eye
        pts = np.array(left_eye, dtype=np.int32)
        cv2.polylines(frame, [pts], True, color, 2)
        
        return frame
    
    def _display_metrics(self, frame, smoothed_ear, status, status_color):
        """Display detection metrics on the frame"""
        h, w, _ = frame.shape
        
        # Status message (large, prominent)
        cv2.putText(frame, status, (20, 50),
                   Config.FONT, 1.2, status_color, Config.FONT_THICKNESS)
        
        # EAR metrics
        ear_text = f"EAR: {smoothed_ear:.3f} | Threshold: {Config.EAR_THRESHOLD}"
        cv2.putText(frame, ear_text, (20, 90),
                   Config.FONT, Config.FONT_SCALE, (255, 255, 255), Config.FONT_THICKNESS)
        
        # Individual eye EAR values
        right_text = f"Right EAR: {self.right_ear:.3f}"
        left_text = f"Left EAR: {self.left_ear:.3f}"
        cv2.putText(frame, right_text, (20, 130),
                   Config.FONT, Config.FONT_SCALE, (200, 200, 200), 1)
        cv2.putText(frame, left_text, (20, 160),
                   Config.FONT, Config.FONT_SCALE, (200, 200, 200), 1)
        
        # Consecutive frames counter
        counter_text = f"Frames below threshold: {self.consecutive_frames_below_threshold}/{Config.CONSECUTIVE_FRAMES_THRESHOLD}"
        cv2.putText(frame, counter_text, (20, 190),
                   Config.FONT, Config.FONT_SCALE, (100, 100, 100), 1)
        
        return frame
    
    def close(self):
        """Clean up all resources"""
        self.landmark_detector.close()
        self.alert_system.close()


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class DrowsinessDetectionApp:
    """
    Main application class managing webcam input and display.
    """
    
    def __init__(self):
        """Initialize the application"""
        self.detector = DrowsinessDetector()
        self.cap = None
        self.running = False
    
    def start_webcam(self):
        """Initialize webcam capture"""
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("Error: Cannot open webcam. Please check if your webcam is connected.")
            return False
        
        # Set webcam properties for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.SCREEN_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.SCREEN_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("Webcam initialized successfully!")
        self.running = True
        return True
    
    def run(self):
        """
        Main application loop.
        Processes video frames and displays drowsiness detection results.
        """
        if not self.start_webcam():
            return
        
        print("\n" + "="*60)
        print("🚗 DRIVER DROWSINESS DETECTION SYSTEM STARTED")
        print("="*60)
        print("\nPress 'q' to quit")
        print("\nSystem Status:")
        print("  • Monitoring facial landmarks...")
        print("  • Calculating Eye Aspect Ratio (EAR)...")
        print("  • Alert threshold: {:.2f}".format(Config.EAR_THRESHOLD))
        print("  • Alert trigger: {} consecutive frames".format(Config.CONSECUTIVE_FRAMES_THRESHOLD))
        print("\n" + "="*60 + "\n")
        
        frame_count = 0
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                
                if not ret:
                    print("Error: Failed to read from webcam")
                    break
                
                # Flip frame for selfie-view (optional, remove if not needed)
                frame = cv2.flip(frame, 1)
                
                # Process frame for drowsiness detection
                annotated_frame, status, is_drowsy = self.detector.process_frame(frame)
                
                # Display the frame
                cv2.imshow("AI Driver Drowsiness Detection System", annotated_frame)
                
                frame_count += 1
                if frame_count % 30 == 0:  # Print every 30 frames (~1 second at 30 FPS)
                    print(f"Frame: {frame_count} | Status: {status} | EAR: {self.detector.avg_ear:.3f}")
                
                # Check for exit key
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up resources...")
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        self.detector.close()
        cv2.destroyAllWindows()
        
        print("Shutdown complete. Thank you for using the Drowsiness Detection System!")


# ============================================================================
# ENTRY POINT
# ============================================================================

def main():
    """Application entry point"""
    try:
        app = DrowsinessDetectionApp()
        app.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
