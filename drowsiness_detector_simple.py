"""
Simplified Real-time AI Driver Drowsiness Detection System
Uses OpenCV cascades for face/eye detection
"""

import cv2
import numpy as np
import pygame
from collections import deque
import math
import sys
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration parameters for drowsiness detection"""
    EAR_THRESHOLD = 0.25
    CONSECUTIVE_FRAMES_THRESHOLD = 15
    FRAME_BUFFER_SIZE = 10
    ALERT_COOLDOWN = 30
    SCREEN_WIDTH = 640
    SCREEN_HEIGHT = 480
    FONT = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE = 0.7
    FONT_THICKNESS = 2

# ============================================================================
# EYE ASPECT RATIO CALCULATION
# ============================================================================

def euclidean_distance(point1, point2):
    """Calculate Euclidean distance between two 2D points."""
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def calculate_ear(eye_landmarks):
    """
    Calculate Eye Aspect Ratio (EAR).
    Expects 6 eye landmark points: [(x1,y1), (x2,y2), ..., (x6,y6)]
    """
    if len(eye_landmarks) < 6:
        return 0.0
    
    # Calculate vertical distances
    vertical_1 = euclidean_distance(eye_landmarks[1], eye_landmarks[5])
    vertical_2 = euclidean_distance(eye_landmarks[2], eye_landmarks[4])
    
    # Calculate horizontal distance
    horizontal = euclidean_distance(eye_landmarks[0], eye_landmarks[3])
    
    if horizontal == 0:
        return 0
    
    # Calculate EAR
    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
    return ear


# ============================================================================
# EYE DETECTION
# ============================================================================

class EyeDetector:
    """Detects eyes using OpenCV Cascade Classifiers"""
    
    def __init__(self):
        """Initialize cascade classifiers"""
        cascade_path = cv2.data.haarcascades
        
        self.face_cascade = cv2.CascadeClassifier(
            cascade_path + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cascade_path + 'haarcascade_eye.xml'
        )
    
    def detect_eyes(self, frame):
        """
        Detect eyes in frame and return eye regions.
        
        Returns:
            Tuple of (left_eye_roi, right_eye_roi, face_rect) or (None, None, None)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None, None, None
        
        # Get the largest face (driver)
        face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = face
        
        # Extract face region
        face_gray = gray[y:y+h, x:x+w]
        face_color = frame[y:y+h, x:x+w]
        
        # Detect eyes in face region
        eyes = self.eye_cascade.detectMultiScale(face_gray)
        
        if len(eyes) < 2:
            return None, None, face
        
        # Sort eyes by x coordinate (left to right)
        eyes = sorted(eyes, key=lambda e: e[0])
        
        # Get left and right eyes
        left_eye = eyes[0]
        right_eye = eyes[1] if len(eyes) > 1 else eyes[0]
        
        return (left_eye, face_color), (right_eye, face_color), face


# ============================================================================
# SIMPLIFIED EAR CALCULATION FROM EYE ROI
# ============================================================================

class SimpleEARCalculator:
    """Calculates EAR from eye region using contours"""
    
    @staticmethod
    def get_ear_from_roi(eye_roi):
        """
        Calculate EAR from an eye region of interest.
        Returns a simple metric based on eye openness.
        """
        if eye_roi is None or eye_roi.size == 0:
            return 0.0
        
        # Convert to grayscale
        gray = cv2.cvtColor(eye_roi, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold to find eye area
        _, thresh = cv2.threshold(gray, 70, 255, cv2.THRESH_BINARY_INV)
        
        # Calculate ratio of black pixels (closed eye) to white pixels
        white_pixels = np.sum(thresh > 0)
        total_pixels = thresh.size
        
        # EAR approximation: ratio of open area
        if total_pixels == 0:
            return 0.0
        
        ear = white_pixels / total_pixels
        return ear * 0.5  # Scale to match expected EAR range


# ============================================================================
# AUDIO ALERT SYSTEM
# ============================================================================

class AudioAlertSystem:
    """Manages audio alerts using Pygame"""
    
    def __init__(self):
        """Initialize Pygame mixer"""
        pygame.mixer.init()
        self.sound = None
        self.is_playing = False
    
    def generate_alert_sound(self):
        """Generate a beeping alert sound"""
        try:
            # Audio parameters
            sample_rate = 22050
            duration = 0.2
            frequency = 1000
            
            # Generate sine wave
            t = np.linspace(0, duration, int(sample_rate * duration))
            waveform = np.sin(2 * np.pi * frequency * t)
            
            # Normalize to 16-bit audio
            waveform = (waveform * 32767).astype(np.int16)
            
            # Create stereo sound
            stereo_waveform = np.repeat(waveform.reshape(-1, 1), 2, axis=1)
            
            # Create Pygame sound
            self.sound = pygame.sndarray.make_sound(stereo_waveform)
        except Exception as e:
            print(f"Warning: Could not generate alert sound: {e}")
            self.sound = None
    
    def play_alert(self):
        """Play alert sound"""
        if self.sound:
            try:
                self.sound.play()
                self.is_playing = True
            except Exception as e:
                print(f"Error playing sound: {e}")
    
    def close(self):
        """Clean up Pygame"""
        pygame.mixer.quit()


# ============================================================================
# DROWSINESS DETECTOR
# ============================================================================

class DrowsinessDetector:
    """Main drowsiness detection engine"""
    
    def __init__(self):
        """Initialize detector"""
        self.eye_detector = EyeDetector()
        self.ear_calculator = SimpleEARCalculator()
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
        """Process a single frame"""
        h, w, _ = frame.shape
        
        # Detect eyes
        left_eye_data, right_eye_data, face = self.eye_detector.detect_eyes(frame)
        
        if left_eye_data is None or right_eye_data is None:
            cv2.putText(frame, "NO FACE DETECTED", (20, 40),
                       Config.FONT, Config.FONT_SCALE, (0, 0, 255), Config.FONT_THICKNESS)
            return frame, "NO FACE", False
        
        # Extract eye regions
        left_eye_rect, face_color = left_eye_data
        right_eye_rect, _ = right_eye_data
        
        # Extract eye ROIs
        lx, ly, lw, lh = left_eye_rect
        left_eye_roi = face_color[ly:ly+lh, lx:lx+lw]
        
        rx, ry, rw, rh = right_eye_rect
        right_eye_roi = face_color[ry:ry+rh, rx:rx+rw]
        
        # Calculate EAR
        self.left_ear = self.ear_calculator.get_ear_from_roi(left_eye_roi)
        self.right_ear = self.ear_calculator.get_ear_from_roi(right_eye_roi)
        self.avg_ear = (self.left_ear + self.right_ear) / 2.0
        
        # Store in history
        self.ear_history.append(self.avg_ear)
        smoothed_ear = np.mean(list(self.ear_history))
        
        # Update frame counter
        self.frames_since_last_alert += 1
        
        # Check threshold
        if smoothed_ear < Config.EAR_THRESHOLD:
            self.consecutive_frames_below_threshold += 1
        else:
            self.consecutive_frames_below_threshold = 0
            self.is_drowsy = False
        
        # Trigger alert
        if (self.consecutive_frames_below_threshold >= Config.CONSECUTIVE_FRAMES_THRESHOLD and
            self.frames_since_last_alert >= Config.ALERT_COOLDOWN):
            
            self.is_drowsy = True
            self.alert_system.play_alert()
            self.frames_since_last_alert = 0
        
        # Determine status
        if self.is_drowsy:
            status = "⚠️ DROWSY - ALERT!"
            status_color = (0, 0, 255)
        elif self.consecutive_frames_below_threshold > 0:
            status = "⚠️ DROWSY (Detecting...)"
            status_color = (0, 165, 255)
        else:
            status = "✓ AWAKE"
            status_color = (0, 255, 0)
        
        # Draw eye rectangles
        if face is not None:
            fx, fy, fw, fh = face
            cv2.rectangle(frame, (fx+lx, fy+ly), (fx+lx+lw, fy+ly+lh), status_color, 2)
            cv2.rectangle(frame, (fx+rx, fy+ry), (fx+rx+rw, fy+ry+rh), status_color, 2)
        
        # Display metrics
        cv2.putText(frame, status, (20, 50),
                   Config.FONT, 1.2, status_color, Config.FONT_THICKNESS)
        
        ear_text = f"EAR: {smoothed_ear:.3f} | Threshold: {Config.EAR_THRESHOLD}"
        cv2.putText(frame, ear_text, (20, 90),
                   Config.FONT, Config.FONT_SCALE, (255, 255, 255), Config.FONT_THICKNESS)
        
        right_text = f"Right EAR: {self.right_ear:.3f}"
        left_text = f"Left EAR: {self.left_ear:.3f}"
        cv2.putText(frame, right_text, (20, 130),
                   Config.FONT, Config.FONT_SCALE, (200, 200, 200), 1)
        cv2.putText(frame, left_text, (20, 160),
                   Config.FONT, Config.FONT_SCALE, (200, 200, 200), 1)
        
        counter_text = f"Frames: {self.consecutive_frames_below_threshold}/{Config.CONSECUTIVE_FRAMES_THRESHOLD}"
        cv2.putText(frame, counter_text, (20, 190),
                   Config.FONT, Config.FONT_SCALE, (100, 100, 100), 1)
        
        return frame, status, self.is_drowsy
    
    def close(self):
        """Clean up"""
        self.alert_system.close()


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class DrowsinessDetectionApp:
    """Main application"""
    
    def __init__(self):
        """Initialize app"""
        self.detector = DrowsinessDetector()
        self.cap = None
        self.running = False
    
    def start_webcam(self):
        """Initialize webcam"""
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("Error: Cannot open webcam")
            return False
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.SCREEN_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.SCREEN_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("Webcam initialized!")
        self.running = True
        return True
    
    def run(self):
        """Main loop"""
        if not self.start_webcam():
            return
        
        print("\n" + "="*60)
        print("🚗 DRIVER DROWSINESS DETECTION SYSTEM STARTED")
        print("="*60)
        print("\nPress 'q' to quit\n")
        
        frame_count = 0
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                
                if not ret:
                    break
                
                frame = cv2.flip(frame, 1)
                annotated_frame, status, is_drowsy = self.detector.process_frame(frame)
                
                cv2.imshow("AI Driver Drowsiness Detection", annotated_frame)
                
                frame_count += 1
                if frame_count % 30 == 0:
                    print(f"Frame: {frame_count} | Status: {status} | EAR: {self.detector.avg_ear:.3f}")
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up"""
        print("\nCleaning up...")
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        self.detector.close()
        cv2.destroyAllWindows()
        
        print("Shutdown complete!")


# ============================================================================
# ENTRY POINT
# ============================================================================

def main():
    """Entry point"""
    try:
        app = DrowsinessDetectionApp()
        app.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
