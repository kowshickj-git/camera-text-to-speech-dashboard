"""
Flask Web Dashboard for Camera Text-to-Speech System
=====================================================
Serves a web-based dashboard with live camera preview and status updates.
The OCR and TTS logic runs in the background threads from main.py.
"""

from flask import Flask, render_template, Response, jsonify
import threading
import time
import cv2

# Import the core application components from main.py
from main import (
    Config,
    SharedState,
    OCRWorker,
    TTSWorker,
    DashboardRenderer,
    CameraController
)

# =============================================================================
# FLASK APPLICATION
# =============================================================================

app = Flask(__name__)

# Global instances
config = Config()
shared_state = SharedState()
camera = CameraController(config)
renderer = DashboardRenderer(config)
ocr_worker = None
tts_worker = None
last_ocr_update = 0

# Lock for thread-safe frame access
frame_lock = threading.Lock()
current_frame = None


def initialize_system():
    """Initialize camera, OCR, and TTS systems."""
    global ocr_worker, tts_worker
    
    print("\n" + "=" * 70)
    print("  REAL TIME OBJECT DETECTION AND TEXT TO SPEECH SYSTEM")
    print("  For Enhancing Accessibility of Visually Impaired")
    print("=" * 70 + "\n")
    
    # Initialize camera
    if not camera.initialize():
        print("[ERROR] Failed to initialize camera!")
        return False
    
    # Start OCR worker
    ocr_worker = OCRWorker(shared_state, config)
    ocr_worker.start()
    
    print("[App] Waiting for OCR engine to initialize...")
    if not ocr_worker.wait_for_init(timeout=120):
        print("[ERROR] OCR engine failed to initialize!")
        return False
    
    # Start TTS worker
    tts_worker = TTSWorker(shared_state, config)
    tts_worker.start()
    
    if not tts_worker.wait_for_init(timeout=10):
        print("[ERROR] TTS engine failed to initialize!")
        return False
    
    print("\n[App] All systems initialized successfully!")
    print("[App] Open http://127.0.0.1:5000 in your browser\n")
    
    return True


def generate_frames():
    """Generator function for MJPEG video streaming."""
    global current_frame, last_ocr_update
    
    while True:
        # Read frame from camera
        ret, frame = camera.read_frame()
        
        if not ret:
            # Return a black frame with error message if camera fails
            frame = create_error_frame("Camera Error - No Frame Available")
        else:
            # Send frame for OCR processing periodically
            current_time = time.time()
            if current_time - last_ocr_update >= config.OCR_INTERVAL:
                shared_state.set_frame_for_ocr(frame)
                last_ocr_update = current_time
            
            # Render dashboard overlay on frame
            frame = renderer.render(frame, shared_state)
        
        # Store current frame for other uses
        with frame_lock:
            current_frame = frame.copy()
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        if not ret:
            continue
        
        # Yield frame in MJPEG format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        
        # Small delay to control frame rate (~30 FPS)
        time.sleep(0.033)


def create_error_frame(message):
    """Create an error frame with a message."""
    import numpy as np
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(frame, message, (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 
                1, (0, 0, 255), 2)
    return frame


# =============================================================================
# FLASK ROUTES
# =============================================================================

@app.route('/')
def index():
    """Serve the main dashboard page."""
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    """Video streaming route for MJPEG."""
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/status')
def get_status():
    """API endpoint for getting current status."""
    detected_text = shared_state.get_detected_text()
    return jsonify({
        'camera_active': True,
        'ocr_running': shared_state.is_ocr_running(),
        'tts_speaking': shared_state.is_tts_speaking(),
        'detected_text': detected_text if detected_text else "(No text detected)",
        'last_spoken': shared_state.get_last_spoken_text()
    })


@app.route('/detected_text')
def get_detected_text():
    """API endpoint for getting detected text only."""
    text = shared_state.get_detected_text()
    return jsonify({
        'text': text if text else ""
    })


# =============================================================================
# CLEANUP
# =============================================================================

def cleanup():
    """Clean up resources on shutdown."""
    print("\n[App] Shutting down...")
    shared_state.request_stop()
    camera.release()
    cv2.destroyAllWindows()
    print("[App] Cleanup complete.")


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == '__main__':
    try:
        # Initialize all systems
        if initialize_system():
            # Run Flask server
            print("[Flask] Starting web server on http://127.0.0.1:5000")
            print("[Flask] Press Ctrl+C to stop the server\n")
            
            # Run Flask in non-debug mode for production
            app.run(
                host='127.0.0.1',
                port=5000,
                debug=False,
                threaded=True,
                use_reloader=False
            )
    except KeyboardInterrupt:
        print("\n[App] Interrupted by user.")
    finally:
        cleanup()
