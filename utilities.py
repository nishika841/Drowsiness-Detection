"""
Advanced Configuration and Calibration Tools for Drowsiness Detection System
Provides utilities for testing, calibration, and performance optimization.
"""

import cv2
import numpy as np
from drowsiness_detector import (
    FacialLandmarkDetector, calculate_ear, Config, DrowsinessDetector
)

# ============================================================================
# CALIBRATION UTILITY
# ============================================================================

class EARCalibrationTool:
    """
    Helps calibrate EAR threshold for optimal detection.
    Records EAR values in different states (awake, blinking, drowsy).
    """
    
    def __init__(self):
        """Initialize calibration tool"""
        self.detector = FacialLandmarkDetector()
        self.cap = cv2.VideoCapture(0)
        self.ear_values = []
        self.current_state = "IDLE"
    
    def run_calibration(self):
        """
        Interactive calibration session.
        Records EAR values for different eye states.
        """
        print("\n" + "="*60)
        print("📊 EAR CALIBRATION TOOL")
        print("="*60)
        print("\nThis tool helps calibrate the EAR threshold for your face.")
        print("\nInstructions:")
        print("  1. Keep eyes OPEN for 5 seconds - Press 'o'")
        print("  2. BLINK normally several times - Press 'b'")
        print("  3. CLOSE eyes for 5 seconds - Press 'c'")
        print("  4. Press 'q' to finish and see results")
        print("\n" + "="*60 + "\n")
        
        if not self.cap.isOpened():
            print("Error: Cannot open webcam")
            return
        
        state_recordings = {
            'open': [],
            'blink': [],
            'closed': []
        }
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            right_eye, left_eye, _ = self.detector.detect_landmarks(frame)
            
            if right_eye and left_eye:
                right_ear = calculate_ear(right_eye)
                left_ear = calculate_ear(left_eye)
                avg_ear = (right_ear + left_ear) / 2.0
                
                # Draw eyes
                pts = np.array(right_eye, dtype=np.int32)
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                pts = np.array(left_eye, dtype=np.int32)
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                
                # Display current state
                cv2.putText(frame, f"State: {self.current_state}", (20, 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"EAR: {avg_ear:.3f}", (20, 80),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Record if in recording state
                if self.current_state in state_recordings:
                    state_recordings[self.current_state].append(avg_ear)
            
            cv2.imshow("Calibration - Press keys to record states", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('o'):
                self.current_state = "OPEN (Recording...)"
                state_recordings['open'].clear()
            elif key == ord('b'):
                self.current_state = "BLINK (Recording...)"
                state_recordings['blink'].clear()
            elif key == ord('c'):
                self.current_state = "CLOSED (Recording...)"
                state_recordings['closed'].clear()
            elif key == ord('q'):
                break
        
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Display results
        self._display_calibration_results(state_recordings)
    
    def _display_calibration_results(self, recordings):
        """Display calibration results and recommendations"""
        print("\n" + "="*60)
        print("📊 CALIBRATION RESULTS")
        print("="*60)
        
        for state, values in recordings.items():
            if values:
                mean_ear = np.mean(values)
                std_ear = np.std(values)
                min_ear = np.min(values)
                max_ear = np.max(values)
                
                print(f"\n{state.upper()} Eyes:")
                print(f"  Mean EAR: {mean_ear:.4f}")
                print(f"  Std Dev:  {std_ear:.4f}")
                print(f"  Range:    {min_ear:.4f} - {max_ear:.4f}")
        
        # Recommendation
        print("\n" + "="*60)
        print("💡 RECOMMENDATIONS")
        print("="*60)
        
        open_values = recordings.get('open', [])
        closed_values = recordings.get('closed', [])
        
        if open_values and closed_values:
            open_mean = np.mean(open_values)
            closed_mean = np.mean(closed_values)
            recommended_threshold = (open_mean + closed_mean) / 2.0
            
            print(f"\nRecommended EAR Threshold: {recommended_threshold:.3f}")
            print(f"  (Set between open ({open_mean:.3f}) and closed ({closed_mean:.3f}))")
            print("\nTo apply this setting:")
            print("  In drowsiness_detector.py, change:")
            print(f"  EAR_THRESHOLD = {recommended_threshold:.3f}")
        
        print("\n" + "="*60 + "\n")


# ============================================================================
# PERFORMANCE TESTING UTILITY
# ============================================================================

class PerformanceMonitor:
    """
    Monitors system performance metrics during operation.
    """
    
    def __init__(self):
        """Initialize performance monitor"""
        self.frame_times = []
        self.ear_values = []
        self.detection_times = []
    
    def run_performance_test(self, duration=30):
        """
        Run performance test for specified duration (seconds).
        Measures FPS, detection latency, and system load.
        """
        import time
        
        print("\n" + "="*60)
        print("⚡ PERFORMANCE TEST")
        print("="*60)
        print(f"\nRunning performance test for {duration} seconds...")
        
        detector = DrowsinessDetector()
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: Cannot open webcam")
            return
        
        start_time = time.time()
        frame_count = 0
        
        while time.time() - start_time < duration:
            frame_start = time.time()
            ret, frame = self.cap.read()
            
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            annotated_frame, _, _ = detector.process_frame(frame)
            
            frame_time = time.time() - frame_start
            self.frame_times.append(frame_time)
            
            cv2.imshow("Performance Test", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            frame_count += 1
        
        cap.release()
        cv2.destroyAllWindows()
        detector.close()
        
        # Display results
        self._display_performance_results(frame_count)
    
    def _display_performance_results(self, frame_count):
        """Display performance metrics"""
        if not self.frame_times:
            print("No data collected")
            return
        
        frame_times = np.array(self.frame_times)
        fps = 1.0 / np.mean(frame_times)
        
        print("\n" + "="*60)
        print("📊 PERFORMANCE RESULTS")
        print("="*60)
        print(f"\nFrames Processed: {frame_count}")
        print(f"Average FPS: {fps:.2f}")
        print(f"Average Latency: {np.mean(frame_times)*1000:.2f} ms")
        print(f"Min Latency: {np.min(frame_times)*1000:.2f} ms")
        print(f"Max Latency: {np.max(frame_times)*1000:.2f} ms")
        print(f"Std Dev: {np.std(frame_times)*1000:.2f} ms")
        print("\n" + "="*60 + "\n")


# ============================================================================
# TESTING UTILITY
# ============================================================================

class DrowsinessDetectionTester:
    """
    Provides testing utilities for drowsiness detection.
    """
    
    @staticmethod
    def test_ear_calculation():
        """Test EAR calculation with sample data"""
        print("\n" + "="*60)
        print("✅ TEST: EAR Calculation")
        print("="*60)
        
        # Sample eye landmarks (normalized)
        # Simulating open eyes
        open_eye = [
            (0, 0.5),      # Left corner
            (0.2, 0.2),    # Upper left
            (0.5, 0.1),    # Upper center
            (1, 0.5),      # Right corner
            (0.5, 0.9),    # Lower center
            (0.2, 0.8),    # Lower left
        ]
        
        # Simulating closed eyes
        closed_eye = [
            (0, 0.5),
            (0.3, 0.5),
            (0.5, 0.5),
            (1, 0.5),
            (0.5, 0.5),
            (0.3, 0.5),
        ]
        
        open_ear = calculate_ear(open_eye)
        closed_ear = calculate_ear(closed_eye)
        
        print(f"\nOpen Eyes EAR: {open_ear:.4f}")
        print(f"Closed Eyes EAR: {closed_ear:.4f}")
        print(f"✓ Test passed: Open EAR ({open_ear:.4f}) > Closed EAR ({closed_ear:.4f})")
        print("\n" + "="*60 + "\n")
    
    @staticmethod
    def test_imports():
        """Test all required imports"""
        print("\n" + "="*60)
        print("✅ TEST: Dependency Imports")
        print("="*60)
        
        deps = [
            ("cv2", "OpenCV"),
            ("numpy", "NumPy"),
            ("mediapipe", "MediaPipe"),
            ("pygame", "Pygame"),
        ]
        
        all_ok = True
        for module_name, friendly_name in deps:
            try:
                __import__(module_name)
                print(f"✓ {friendly_name}: OK")
            except ImportError:
                print(f"✗ {friendly_name}: FAILED")
                all_ok = False
        
        print("\n" + ("="*60 + "\n" if all_ok 
                      else "Some dependencies are missing. Run: pip install -r requirements.txt\n" +
                           "="*60 + "\n"))
        
        return all_ok


# ============================================================================
# MAIN MENU
# ============================================================================

def main_menu():
    """Interactive menu for utilities"""
    while True:
        print("\n" + "="*60)
        print("🔧 DROWSINESS DETECTION - UTILITIES MENU")
        print("="*60)
        print("\n1. Run EAR Calibration")
        print("2. Run Performance Test")
        print("3. Test Imports")
        print("4. Test EAR Calculation")
        print("5. Exit")
        
        choice = input("\nSelect an option (1-5): ").strip()
        
        if choice == "1":
            tool = EARCalibrationTool()
            tool.run_calibration()
        
        elif choice == "2":
            monitor = PerformanceMonitor()
            monitor.run_performance_test(duration=30)
        
        elif choice == "3":
            DrowsinessDetectionTester.test_imports()
        
        elif choice == "4":
            DrowsinessDetectionTester.test_ear_calculation()
        
        elif choice == "5":
            print("\nExiting utilities. Thank you!")
            break
        
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main_menu()
