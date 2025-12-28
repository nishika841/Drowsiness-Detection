
# ⚡ QUICK START GUIDE

## 30-Second Setup

### Windows

```bash
# 1. Navigate to project folder (already in: d:\PROJECTS\Ai Drowsiness Detection)

# 2. Double-click run.bat and let it complete

# Done! System starts automatically
```

### macOS/Linux

```bash
# 1. Navigate to project folder
cd "d:\PROJECTS\Ai Drowsiness Detection"

# 2. Run setup
bash setup.sh

# Done! System starts automatically
```

---

## Manual Setup (If run.bat doesn't work)

### Step 1: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
# or
source venv/bin/activate  # macOS/Linux
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the System
```bash
python drowsiness_detector.py
```

---

## What to Expect

### First Run Checklist

✓ Webcam window opens  
✓ Green eye contours appear around your eyes  
✓ EAR value displays (typically 0.35-0.45 when awake)  
✓ Status shows "✓ AWAKE" in green  

### Test the Alert

1. **Close your eyes** for about 0.5 seconds
2. **Listen for beep** sound
3. **Watch for alert** - status should turn red "⚠️ DROWSY - ALERT!"

### If Something Goes Wrong

| Issue | Solution |
|-------|----------|
| "NO FACE DETECTED" | Move closer to webcam, improve lighting |
| No beep sound | Check system volume, reinstall pygame: `pip install pygame --upgrade` |
| Webcam not opening | Try: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"` |
| Slow/stuttering | Reduce resolution in code or close other applications |

---

## Key Controls

| Key | Action |
|-----|--------|
| **q** | Quit program |
| **Ctrl+C** | Force quit |

---

## Calibration (5 minutes, recommended)

For better accuracy:

```bash
python utilities.py
```

Choose option "1: Run EAR Calibration" and follow prompts.

---

## Configuration Shortcuts

### Make it More Sensitive
Edit `drowsiness_detector.py`, find `class Config:` and change:
```python
EAR_THRESHOLD = 0.28  # was 0.25 (stricter)
CONSECUTIVE_FRAMES_THRESHOLD = 10  # was 15 (faster)
```

### Make it Less Sensitive
```python
EAR_THRESHOLD = 0.22  # was 0.25 (looser)
CONSECUTIVE_FRAMES_THRESHOLD = 20  # was 15 (slower)
```

---

## Next Steps

1. ✅ **Run the system** - `python drowsiness_detector.py`
2. 📊 **Calibrate** - `python utilities.py` → Option 1
3. ⚙️ **Configure** - Edit settings in `drowsiness_detector.py`
4. 📚 **Learn more** - Read `README.md` and `TECHNICAL_DOCUMENTATION.md`

---

## Real-World Usage

### For Vehicle Driver
- Mount webcam on dashboard facing driver
- Calibrate once for your face
- Run at vehicle startup
- Monitor on small screen or use audio alerts only

### For Office/Study
- Position camera at desk level
- Test alert volume during quiet time
- Configure for your lighting conditions
- Use headphones for alerts

---

## File Structure

```
d:\PROJECTS\Ai Drowsiness Detection\
├── drowsiness_detector.py       ← Main program (RUN THIS)
├── utilities.py                 ← Calibration & testing tools
├── config_examples.py           ← Configuration templates
├── requirements.txt             ← Dependencies
├── run.bat                       ← Windows launcher
├── README.md                     ← Full documentation
├── TECHNICAL_DOCUMENTATION.md   ← Advanced details
└── QUICKSTART.md               ← This file
```

---

## Troubleshooting

### Common Issues

**"ModuleNotFoundError: No module named 'cv2'"**
```bash
pip install opencv-python
```

**"ModuleNotFoundError: No module named 'mediapipe'"**
```bash
pip install mediapipe
```

**"Cannot open webcam"**
```bash
# Test if camera works
python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAILED')"
```

**No face detected**
- Ensure adequate lighting (avoid backlighting)
- Move face closer to camera
- Check camera is centered on your face
- Try adjusting camera angle

**False alarms during normal blinking**
- Increase threshold: `EAR_THRESHOLD = 0.28`
- Increase frame requirement: `CONSECUTIVE_FRAMES_THRESHOLD = 20`

---

## Performance Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Processor | i5 (2015+) | i7 (2020+) |
| RAM | 4 GB | 8 GB |
| Webcam | 720p @ 30 FPS | 1080p @ 60 FPS |
| Storage | 500 MB | 1 GB |
| OS | Windows 7+ | Windows 10+ |

---

## Getting Help

1. **Check README.md** - Most questions answered
2. **Run utilities.py** - Test system setup
3. **Check logs** - Print statements show detailed info
4. **Calibrate** - Improves accuracy dramatically

---

## Advanced: Command Line Options

Modify `drowsiness_detector.py` to add:

```python
import sys

if len(sys.argv) > 1:
    if sys.argv[1] == 'demo':
        Config.EAR_THRESHOLD = 0.30  # More sensitive for demo
    elif sys.argv[1] == 'production':
        Config.EAR_THRESHOLD = 0.22  # More strict for real use

# Run with: python drowsiness_detector.py demo
```

---

**Ready to detect drowsiness? Start with:**
```bash
python drowsiness_detector.py
```

**Questions? Check:**
- README.md (overview & concepts)
- TECHNICAL_DOCUMENTATION.md (deep dive)
- utilities.py (calibration tool)

Enjoy! 🚗✨

