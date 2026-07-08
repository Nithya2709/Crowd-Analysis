# Crowd Analysis Dashboard - Setup & Running Guide

This guide explains how to set up and run the modern Crowd Analysis Dashboard web application.

## Prerequisites

- Python 3.7+ installed
- A folder for the project (you already have it: `C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis`)
- Required dependencies listed in `requirements.txt`

## Step 1: Activate Virtual Environment

If you already have a virtual environment in `.venv`, activate it:

**On Windows (Command Prompt):**
```bash
.venv\Scripts\activate
```

**On Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

If you don't have one, create it:
```bash
python -m venv .venv
```

Then activate it as shown above.

## Step 2: Install Dependencies

Make sure your virtual environment is activated, then install all required packages:

```bash
pip install -r requirements.txt
```

If you encounter issues with specific packages, you can install the key ones manually:
```bash
pip install Flask==2.3.2 imageio-ffmpeg opencv-python tensorflow pandas numpy
```

## Step 3: Verify Configuration

Check that the following files and directories exist:

- ✅ `app.py` - Flask backend (should be updated)
- ✅ `web_pipeline.py` - ML pipeline integration
- ✅ `templates/dashboard.html` - Main UI
- ✅ `static/css/style.css` - Styling
- ✅ `static/js/dashboard.js` - Frontend logic
- ✅ `static/uploads/` - Directory for uploaded videos
- ✅ `static/outputs/` - Directory for processed videos
- ✅ `processed_data/` - Directory for analytics CSV files

## Step 4: Run the Flask App

From the project root (`C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis`), run:

```bash
python app.py
```

You should see output like:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

## Step 5: Access the Dashboard

Open your web browser and go to:
```
http://127.0.0.1:5000
```

## Usage Flow

1. **Dashboard Tab** - View real-time metrics as processing occurs
2. **Upload Video Tab** - Upload a video file (MP4, AVI, MOV, MKV)
3. Click **Upload & Start Processing** 
4. Wait for processing to complete (watch the status badge)
5. **Live Analytics Tab** - See live crowd count chart
6. **Results Tab** - View the processed video with bounding boxes and tracking
7. **Download Reports Tab** - Download CSV analytics files

## Troubleshooting

### Flask not found
```bash
pip install Flask==2.3.2
```

### FFmpeg issues (for video transcoding)
```bash
pip install imageio-ffmpeg
```

### Port already in use
If port 5000 is in use, modify `app.py`'s last line:
```python
if __name__ == "__main__":
    ensure_directories()
    app.run(debug=True, port=8000)  # Change to different port
```

### Video upload fails
- Ensure file size isn't too large (>500MB may cause issues)
- Check that `static/uploads/` directory has write permissions
- Verify video format is supported (MP4, AVI, MOV, MKV)

### ML pipeline errors
- Make sure all YOLOv4 model files are in place:
  - `YOLOv4-tiny/yolov4-tiny.cfg`
  - `YOLOv4-tiny/yolov4-tiny.weights`
  - `model_data/mars-small128.pb`
- Check that OpenCV and TensorFlow are properly installed

## File Structure

```
Crowd-Analysis/
├── app.py                      # Flask backend ✅ UPDATED
├── web_pipeline.py             # ML pipeline
├── requirements.txt            # Python dependencies ✅ UPDATED
├── static/
│   ├── css/
│   │   └── style.css          # Dashboard styling ✅ NEW
│   ├── js/
│   │   └── dashboard.js        # Frontend logic ✅ NEW
│   ├── uploads/               # User-uploaded videos
│   └── outputs/               # Processed videos
├── templates/
│   ├── dashboard.html         # Main UI ✅ NEW
│   ├── upload.html            # (optional, can be removed)
│   ├── results.html           # (optional, can be removed)
│   └── index.html             # (can be removed)
├── processed_data/
│   ├── crowd_data.csv         # Generated analytics
│   ├── movement_data.csv      # Generated analytics
│   └── video_data.json        # Generated metadata
└── ... (other ML model files)
```

## Optional: Run on Different Network

To access the dashboard from other machines on your network:

```python
if __name__ == "__main__":
    ensure_directories()
    app.run(debug=True, host="0.0.0.0", port=5000)
```

Then access it via: `http://<your-pc-ip>:5000`

To find your IP address:
- **Windows Command Prompt:**
  ```bash
  ipconfig
  ```
  Look for "IPv4 Address" under your network adapter (e.g., `192.168.x.x`)

## Summary

The modern dashboard includes:
- ✅ Real-time metrics cards (Total People, Crowd Density, Active Tracks, FPS)
- ✅ Live crowd count chart with Chart.js
- ✅ Processed video playback with HTML5
- ✅ Summary statistics
- ✅ CSV download links
- ✅ Sidebar navigation
- ✅ Status indicator with color-coding
- ✅ Responsive Bootstrap design

Enjoy your Crowd Analysis Dashboard! 🎉

