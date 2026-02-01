# Real Time Object Detection and Text To Speech System
## For Enhancing Accessibility of Visually Impaired

A **real-time text detection and text-to-speech web application** that uses your laptop's webcam to detect text and speak it aloud. Designed to enhance accessibility for visually impaired users.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-orange.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)
![Offline](https://img.shields.io/badge/Mode-Offline-purple.svg)

---

## 📋 Features

- **Web-Based Dashboard**: Professional dark-themed UI accessible via browser
- **Live Camera Preview**: Real-time MJPEG video streaming
- **Real-time OCR**: Detects text from the camera using EasyOCR
- **Text-to-Speech**: Speaks detected text using Windows SAPI (completely offline)
- **Smart Speech**: Only speaks when text changes (no repetition)
- **Visual Feedback**: Bounding boxes around detected text
- **Status Dashboard**: Shows camera, OCR, and speech status in real-time
- **One-Click Setup**: Batch file for automatic environment setup
- **Fully Offline**: No internet required after initial setup
- **No API Keys**: Works without any cloud services

---

## 🚀 Quick Start (One-Click Setup)

1. **Navigate** to the project folder: `camera_text_to_speech_dashboard`
2. **Double-click** on `run_project.bat`
3. **Wait** for setup to complete (first run takes 5-10 minutes)
4. **Open browser** to: **http://127.0.0.1:5000**
5. **View** the live dashboard!

---

## 📁 Project Structure

```
camera_text_to_speech_dashboard/
├── main.py                  # Core OCR and TTS logic
├── app.py                   # Flask web server
├── templates/
│   └── index.html           # Dashboard webpage
├── static/
│   └── style.css            # Dashboard styling
├── requirements.txt         # Python dependencies
├── run_project.bat          # One-click setup and run script
└── README.md                # This documentation
```

---

## 🎮 Controls

| Action | How To |
|--------|--------|
| Start System | Run `run_project.bat` |
| View Dashboard | Open http://127.0.0.1:5000 in browser |
| Stop System | Press `Ctrl+C` in the terminal window |

---

## 💻 Transferring to Another Laptop

1. **Copy the entire folder** `camera_text_to_speech_dashboard/`
2. **On the new laptop:** Ensure Python 3.8+ is installed with "Add Python to PATH" checked
3. **Double-click** `run_project.bat` - it will set everything up automatically

**Tip:** Delete `venv/` folder before transferring to reduce size.

---

## ❓ Troubleshooting

| Issue | Solution |
|-------|----------|
| Python not found | Install Python 3.8+ and check "Add to PATH" |
| Camera not found | Close other camera apps, try CAMERA_INDEX=1 in main.py |
| Port 5000 in use | Change port in app.py to 5001 |
| No speech | Check Windows volume and speaker settings |

---

**Enhancing Accessibility Through Technology 📷🔊**
