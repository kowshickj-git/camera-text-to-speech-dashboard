"""
Camera Text-to-Speech Dashboard
================================
A real-time text detection and text-to-speech application using laptop webcam.

Features:
- Live camera preview with dashboard UI
- Real-time OCR text detection using EasyOCR
- Offline text-to-speech using pyttsx3
- Non-blocking threaded architecture
- Smart speech: only speaks when text changes

Controls:
- Press 'Q' to exit

Author: Camera TTS Dashboard Project
Date: 2026
"""

import cv2
import easyocr
import threading
import time
import queue
from dataclasses import dataclass
from typing import Optional, List, Tuple
import numpy as np
import subprocess
import os

# Windows SAPI for reliable TTS
try:
    import win32com.client
    SAPI_AVAILABLE = True
except ImportError:
    SAPI_AVAILABLE = False
    print("[Warning] win32com not available, will use alternative TTS")


# =============================================================================
# CONFIGURATION
# =============================================================================

@dataclass
class Config:
    """Application configuration settings."""
    # Camera settings
    CAMERA_INDEX: int = 0
    CAMERA_WIDTH: int = 1280
    CAMERA_HEIGHT: int = 720
    
    # OCR settings
    OCR_LANGUAGES: List[str] = None
    OCR_GPU: bool = False  # Set True if you have CUDA GPU
    
    # TTS settings
    TTS_RATE: int = 150  # Words per minute
    TTS_VOLUME: float = 1.0  # 0.0 to 1.0
    
    # Timing settings
    SPEECH_INTERVAL: float = 1.0  # Seconds between speech attempts
    OCR_INTERVAL: float = 0.5  # Seconds between OCR scans
    REPEAT_SPEECH: bool = True  # If True, repeat speech even if text hasn't changed
    REPEAT_INTERVAL: float = 3.0  # Seconds before repeating same text
    
    # UI settings
    WINDOW_NAME: str = "Camera Text-to-Speech Dashboard"
    FONT: int = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE: float = 0.6
    FONT_THICKNESS: int = 2
    
    # Colors (BGR format)
    COLOR_GREEN: Tuple[int, int, int] = (0, 255, 0)
    COLOR_RED: Tuple[int, int, int] = (0, 0, 255)
    COLOR_BLUE: Tuple[int, int, int] = (255, 0, 0)
    COLOR_WHITE: Tuple[int, int, int] = (255, 255, 255)
    COLOR_BLACK: Tuple[int, int, int] = (0, 0, 0)
    COLOR_YELLOW: Tuple[int, int, int] = (0, 255, 255)
    COLOR_CYAN: Tuple[int, int, int] = (255, 255, 0)
    COLOR_DARK_GRAY: Tuple[int, int, int] = (40, 40, 40)
    
    def __post_init__(self):
        if self.OCR_LANGUAGES is None:
            self.OCR_LANGUAGES = ['en']


# =============================================================================
# THREAD-SAFE SHARED STATE
# =============================================================================

class SharedState:
    """
    Thread-safe container for sharing data between threads.
    Uses locks to prevent race conditions.
    """
    
    def __init__(self):
        self._lock = threading.Lock()
        self._detected_text: str = ""
        self._last_spoken_text: str = ""
        self._ocr_running: bool = False
        self._tts_speaking: bool = False
        self._frame_for_ocr: Optional[np.ndarray] = None
        self._ocr_results: List = []
        self._should_stop: bool = False
    
    # --- Detected Text ---
    def get_detected_text(self) -> str:
        with self._lock:
            return self._detected_text
    
    def set_detected_text(self, text: str):
        with self._lock:
            self._detected_text = text
    
    # --- Last Spoken Text ---
    def get_last_spoken_text(self) -> str:
        with self._lock:
            return self._last_spoken_text
    
    def set_last_spoken_text(self, text: str):
        with self._lock:
            self._last_spoken_text = text
    
    # --- OCR Status ---
    def is_ocr_running(self) -> bool:
        with self._lock:
            return self._ocr_running
    
    def set_ocr_running(self, status: bool):
        with self._lock:
            self._ocr_running = status
    
    # --- TTS Status ---
    def is_tts_speaking(self) -> bool:
        with self._lock:
            return self._tts_speaking
    
    def set_tts_speaking(self, status: bool):
        with self._lock:
            self._tts_speaking = status
    
    # --- Frame for OCR ---
    def get_frame_for_ocr(self) -> Optional[np.ndarray]:
        with self._lock:
            if self._frame_for_ocr is not None:
                return self._frame_for_ocr.copy()
            return None
    
    def set_frame_for_ocr(self, frame: np.ndarray):
        with self._lock:
            self._frame_for_ocr = frame.copy()
    
    # --- OCR Results (bounding boxes and text) ---
    def get_ocr_results(self) -> List:
        with self._lock:
            return self._ocr_results.copy()
    
    def set_ocr_results(self, results: List):
        with self._lock:
            self._ocr_results = results.copy()
    
    # --- Stop Signal ---
    def should_stop(self) -> bool:
        with self._lock:
            return self._should_stop
    
    def request_stop(self):
        with self._lock:
            self._should_stop = True


# =============================================================================
# OCR WORKER THREAD
# =============================================================================

class OCRWorker(threading.Thread):
    """
    Dedicated thread for OCR processing.
    Runs EasyOCR on frames from the shared state.
    """
    
    def __init__(self, shared_state: SharedState, config: Config):
        super().__init__(daemon=True)
        self.shared_state = shared_state
        self.config = config
        self.reader: Optional[easyocr.Reader] = None
        self._initialized = threading.Event()
    
    def wait_for_init(self, timeout: float = 60.0) -> bool:
        """Wait for OCR engine to initialize."""
        return self._initialized.wait(timeout)
    
    def run(self):
        """Main OCR processing loop."""
        print("[OCR] Initializing EasyOCR engine...")
        try:
            self.reader = easyocr.Reader(
                self.config.OCR_LANGUAGES,
                gpu=self.config.OCR_GPU,
                verbose=False
            )
            print("[OCR] EasyOCR engine ready!")
            self._initialized.set()
        except Exception as e:
            print(f"[OCR] Failed to initialize EasyOCR: {e}")
            return
        
        while not self.shared_state.should_stop():
            try:
                # Get frame for OCR processing
                frame = self.shared_state.get_frame_for_ocr()
                
                if frame is not None:
                    self.shared_state.set_ocr_running(True)
                    
                    # Perform OCR
                    results = self.reader.readtext(frame)
                    
                    # Store results for visualization
                    self.shared_state.set_ocr_results(results)
                    
                    # Extract and combine all detected text
                    if results:
                        texts = [result[1] for result in results]
                        combined_text = " ".join(texts).strip()
                        self.shared_state.set_detected_text(combined_text)
                    else:
                        self.shared_state.set_detected_text("")
                    
                    self.shared_state.set_ocr_running(False)
                
                # Wait before next OCR scan
                time.sleep(self.config.OCR_INTERVAL)
                
            except Exception as e:
                print(f"[OCR] Error during processing: {e}")
                self.shared_state.set_ocr_running(False)
                time.sleep(0.5)
        
        print("[OCR] Worker stopped.")


# =============================================================================
# TTS WORKER THREAD
# =============================================================================

class TTSWorker(threading.Thread):
    """
    Dedicated thread for Text-to-Speech processing.
    Uses Windows SAPI directly for reliable speech output.
    """
    
    def __init__(self, shared_state: SharedState, config: Config):
        super().__init__(daemon=True)
        self.shared_state = shared_state
        self.config = config
        self._initialized = threading.Event()
        self._last_speech_time = 0
        self._speaker = None
    
    def wait_for_init(self, timeout: float = 10.0) -> bool:
        """Wait for TTS engine to initialize."""
        return self._initialized.wait(timeout)
    
    def _speak_sapi(self, text: str):
        """Speak using Windows SAPI directly."""
        try:
            if self._speaker is None:
                self._speaker = win32com.client.Dispatch("SAPI.SpVoice")
                self._speaker.Rate = 2  # Speed: -10 to 10
                self._speaker.Volume = 100  # Volume: 0 to 100
            
            # Speak asynchronously but wait for completion
            self._speaker.Speak(text, 0)
            return True
        except Exception as e:
            print(f"[TTS] SAPI error: {e}")
            self._speaker = None
            return False
    
    def _speak_powershell(self, text: str):
        """Fallback: Speak using PowerShell."""
        try:
            # Escape quotes in text
            safe_text = text.replace('"', "'").replace('\n', ' ')[:200]
            cmd = f'Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = 2; $s.Speak("{safe_text}")'
            subprocess.run(
                ["powershell", "-Command", cmd],
                capture_output=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            return True
        except Exception as e:
            print(f"[TTS] PowerShell error: {e}")
            return False
    
    def run(self):
        """Main TTS processing loop."""
        print("[TTS] Initializing Speech Engine...")
        
        # Test SAPI availability
        if SAPI_AVAILABLE:
            try:
                test_speaker = win32com.client.Dispatch("SAPI.SpVoice")
                print("[TTS] Windows SAPI ready!")
                self._initialized.set()
            except Exception as e:
                print(f"[TTS] SAPI init failed: {e}, will use PowerShell fallback")
                self._initialized.set()
        else:
            print("[TTS] Using PowerShell fallback")
            self._initialized.set()
        
        print("[TTS] Speech engine ready!")
        
        while not self.shared_state.should_stop():
            try:
                # Get current detected text
                current_text = self.shared_state.get_detected_text()
                last_spoken = self.shared_state.get_last_spoken_text()
                current_time = time.time()
                
                should_speak = False
                
                # Determine if we should speak
                if current_text and len(current_text.strip()) > 0:
                    if current_text != last_spoken:
                        # New text detected - speak immediately
                        should_speak = True
                        print(f"[TTS] New text: {current_text[:50]}...")
                    elif self.config.REPEAT_SPEECH:
                        # Same text - check if enough time passed to repeat
                        if current_time - self._last_speech_time >= self.config.REPEAT_INTERVAL:
                            should_speak = True
                            print(f"[TTS] Repeating: {current_text[:50]}...")
                
                if should_speak:
                    self.shared_state.set_tts_speaking(True)
                    
                    # Try SAPI first, then PowerShell fallback
                    success = False
                    if SAPI_AVAILABLE:
                        success = self._speak_sapi(current_text)
                    
                    if not success:
                        success = self._speak_powershell(current_text)
                    
                    if success:
                        self._last_speech_time = time.time()
                        self.shared_state.set_last_spoken_text(current_text)
                    
                    self.shared_state.set_tts_speaking(False)
                
                # Short sleep to prevent busy waiting
                time.sleep(0.2)
                
            except Exception as e:
                print(f"[TTS] Error: {e}")
                self.shared_state.set_tts_speaking(False)
                time.sleep(0.5)
        
        print("[TTS] Worker stopped.")


# =============================================================================
# DASHBOARD UI RENDERER
# =============================================================================

class DashboardRenderer:
    """
    Renders the dashboard UI overlay on the camera frame.
    """
    
    def __init__(self, config: Config):
        self.config = config
    
    def draw_status_panel(self, frame: np.ndarray, shared_state: SharedState) -> np.ndarray:
        """Draw the status panel at the top of the frame."""
        height, width = frame.shape[:2]
        
        # Draw semi-transparent header background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, 80), self.config.COLOR_DARK_GRAY, -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Title
        cv2.putText(
            frame, "CAMERA TEXT-TO-SPEECH DASHBOARD",
            (10, 30), self.config.FONT, 0.8, self.config.COLOR_CYAN, 2
        )
        
        # Status indicators
        statuses = [
            ("Camera: Active", self.config.COLOR_GREEN, 10),
            ("OCR: Running" if shared_state.is_ocr_running() else "OCR: Idle",
             self.config.COLOR_YELLOW if shared_state.is_ocr_running() else self.config.COLOR_GREEN, 200),
            ("Speech: Speaking" if shared_state.is_tts_speaking() else "Speech: Ready",
             self.config.COLOR_YELLOW if shared_state.is_tts_speaking() else self.config.COLOR_GREEN, 400),
        ]
        
        for text, color, x_pos in statuses:
            # Draw status indicator circle
            cv2.circle(frame, (x_pos + 5, 60), 6, color, -1)
            cv2.putText(
                frame, text,
                (x_pos + 20, 65), self.config.FONT, 0.5, self.config.COLOR_WHITE, 1
            )
        
        # Instructions
        cv2.putText(
            frame, "Press 'Q' to Exit",
            (width - 150, 65), self.config.FONT, 0.5, self.config.COLOR_WHITE, 1
        )
        
        return frame
    
    def draw_ocr_boxes(self, frame: np.ndarray, ocr_results: List) -> np.ndarray:
        """Draw bounding boxes around detected text."""
        for result in ocr_results:
            try:
                # Extract bounding box coordinates
                bbox = result[0]
                text = result[1]
                confidence = result[2]
                
                # Convert to integer coordinates
                pts = np.array(bbox, dtype=np.int32)
                
                # Draw bounding box
                cv2.polylines(frame, [pts], True, self.config.COLOR_GREEN, 2)
                
                # Draw text label above the box
                x_min = int(min(p[0] for p in bbox))
                y_min = int(min(p[1] for p in bbox))
                
                # Background for text label
                label = f"{text[:30]}..." if len(text) > 30 else text
                (label_w, label_h), _ = cv2.getTextSize(
                    label, self.config.FONT, 0.5, 1
                )
                
                cv2.rectangle(
                    frame,
                    (x_min, y_min - label_h - 10),
                    (x_min + label_w + 10, y_min),
                    self.config.COLOR_GREEN, -1
                )
                
                cv2.putText(
                    frame, label,
                    (x_min + 5, y_min - 5),
                    self.config.FONT, 0.5, self.config.COLOR_BLACK, 1
                )
                
            except Exception as e:
                pass  # Skip malformed results
        
        return frame
    
    def draw_detected_text_panel(self, frame: np.ndarray, detected_text: str) -> np.ndarray:
        """Draw the detected text panel at the bottom."""
        height, width = frame.shape[:2]
        
        # Draw semi-transparent footer background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, height - 100), (width, height), self.config.COLOR_DARK_GRAY, -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Label
        cv2.putText(
            frame, "DETECTED TEXT:",
            (10, height - 75), self.config.FONT, 0.6, self.config.COLOR_CYAN, 1
        )
        
        # Detected text (truncate if too long)
        if detected_text:
            display_text = detected_text[:100] + "..." if len(detected_text) > 100 else detected_text
            
            # Word wrap for long text
            words = display_text.split()
            lines = []
            current_line = ""
            max_chars = 80
            
            for word in words:
                if len(current_line) + len(word) + 1 <= max_chars:
                    current_line += (" " if current_line else "") + word
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)
            
            # Draw lines
            for i, line in enumerate(lines[:2]):  # Max 2 lines
                cv2.putText(
                    frame, line,
                    (10, height - 50 + (i * 25)),
                    self.config.FONT, 0.6, self.config.COLOR_WHITE, 1
                )
        else:
            cv2.putText(
                frame, "(No text detected)",
                (10, height - 50), self.config.FONT, 0.6, self.config.COLOR_YELLOW, 1
            )
        
        return frame
    
    def render(self, frame: np.ndarray, shared_state: SharedState) -> np.ndarray:
        """Render the complete dashboard UI."""
        # Draw OCR bounding boxes
        ocr_results = shared_state.get_ocr_results()
        frame = self.draw_ocr_boxes(frame, ocr_results)
        
        # Draw status panel
        frame = self.draw_status_panel(frame, shared_state)
        
        # Draw detected text panel
        detected_text = shared_state.get_detected_text()
        frame = self.draw_detected_text_panel(frame, detected_text)
        
        return frame


# =============================================================================
# CAMERA CONTROLLER
# =============================================================================

class CameraController:
    """
    Manages camera capture and main application loop.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.cap: Optional[cv2.VideoCapture] = None
    
    def initialize(self) -> bool:
        """Initialize the camera."""
        print(f"[Camera] Opening camera {self.config.CAMERA_INDEX}...")
        
        self.cap = cv2.VideoCapture(self.config.CAMERA_INDEX)
        
        if not self.cap.isOpened():
            print("[Camera] ERROR: Could not open camera!")
            print("[Camera] Please check if your webcam is connected and not in use.")
            return False
        
        # Set camera resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.CAMERA_HEIGHT)
        
        # Get actual resolution
        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"[Camera] Resolution: {actual_width}x{actual_height}")
        
        return True
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read a frame from the camera."""
        if self.cap is None:
            return False, None
        return self.cap.read()
    
    def release(self):
        """Release the camera."""
        if self.cap is not None:
            self.cap.release()
            print("[Camera] Released.")


# =============================================================================
# MAIN APPLICATION
# =============================================================================

class CameraTextToSpeechApp:
    """
    Main application class that orchestrates all components.
    """
    
    def __init__(self):
        self.config = Config()
        self.shared_state = SharedState()
        self.camera = CameraController(self.config)
        self.renderer = DashboardRenderer(self.config)
        self.ocr_worker: Optional[OCRWorker] = None
        self.tts_worker: Optional[TTSWorker] = None
        self.last_ocr_update = 0
    
    def initialize(self) -> bool:
        """Initialize all components."""
        print("\n" + "=" * 60)
        print("  CAMERA TEXT-TO-SPEECH DASHBOARD")
        print("  Initializing components...")
        print("=" * 60 + "\n")
        
        # Initialize camera
        if not self.camera.initialize():
            return False
        
        # Start OCR worker
        self.ocr_worker = OCRWorker(self.shared_state, self.config)
        self.ocr_worker.start()
        
        # Wait for OCR to initialize (this may take a while on first run)
        print("[App] Waiting for OCR engine to initialize...")
        if not self.ocr_worker.wait_for_init(timeout=120):
            print("[App] ERROR: OCR engine failed to initialize!")
            return False
        
        # Start TTS worker
        self.tts_worker = TTSWorker(self.shared_state, self.config)
        self.tts_worker.start()
        
        if not self.tts_worker.wait_for_init(timeout=10):
            print("[App] ERROR: TTS engine failed to initialize!")
            return False
        
        print("\n[App] All components initialized successfully!")
        print("[App] Press 'Q' in the preview window to exit.\n")
        
        return True
    
    def run(self):
        """Main application loop."""
        if not self.initialize():
            print("\n[App] Initialization failed. Exiting...")
            return
        
        # Create window
        cv2.namedWindow(self.config.WINDOW_NAME, cv2.WINDOW_NORMAL)
        
        try:
            while True:
                # Read frame from camera
                ret, frame = self.camera.read_frame()
                
                if not ret:
                    print("[App] Failed to read frame from camera!")
                    break
                
                # Send frame for OCR processing periodically
                current_time = time.time()
                if current_time - self.last_ocr_update >= self.config.OCR_INTERVAL:
                    self.shared_state.set_frame_for_ocr(frame)
                    self.last_ocr_update = current_time
                
                # Render dashboard UI
                display_frame = self.renderer.render(frame, self.shared_state)
                
                # Show frame
                cv2.imshow(self.config.WINDOW_NAME, display_frame)
                
                # Check for exit key
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    print("\n[App] Exit requested by user.")
                    break
        
        except KeyboardInterrupt:
            print("\n[App] Interrupted by user.")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up all resources."""
        print("\n[App] Cleaning up...")
        
        # Signal workers to stop
        self.shared_state.request_stop()
        
        # Wait for workers to finish
        if self.ocr_worker and self.ocr_worker.is_alive():
            self.ocr_worker.join(timeout=2)
        
        if self.tts_worker and self.tts_worker.is_alive():
            self.tts_worker.join(timeout=2)
        
        # Release camera
        self.camera.release()
        
        # Close all windows
        cv2.destroyAllWindows()
        
        print("[App] Cleanup complete. Goodbye!")


# =============================================================================
# ENTRY POINT
# =============================================================================

def main():
    """Application entry point."""
    app = CameraTextToSpeechApp()
    app.run()


if __name__ == "__main__":
    main()
