# 🎥 Crowd Analysis Dashboard

A modern, interactive **real-time crowd detection and analysis system** with YOLOv4-Tiny and Deep SORT multi-object tracking. Includes a professional Flask-based web dashboard for video upload, live analytics, and detailed crowd behavior insights.

## ✨ Features

### 🎯 Detection & Tracking
- **YOLOv4-Tiny**: Fast, accurate person detection
- **Deep SORT**: Robust multi-object tracking with unique IDs
- **Real-time Processing**: Efficient frame-by-frame analysis
- **Social Distance Detection**: Identify distance violations
- **Abnormal Activity Detection**: Flag unusual crowd behavior

### 📊 Web Dashboard (NEW!)
- **Modern UI**: Beautiful Bootstrap 5 + Chart.js interface
- **Live Analytics**: Real-time metric updates with animations
- **Interactive Charts**: Crowd count visualization with gradients
- **Video Playback**: Watch processed videos with detection overlays
- **CSV Reports**: Download detailed analytics as CSV
- **Responsive Design**: Works perfectly on desktop and mobile

### 📈 Analytics
- Peak crowd detection
- Movement tracking per person ID
- Social distance violation counts
- Abnormal activity frame detection
- Processing performance (FPS)

---

## 🚀 Quick Start

### Requirements
- Python 3.7+
- 2GB RAM minimum
- 500MB disk space for models

### Installation

```bash
# 1. Clone repository
git clone https://github.com/Nithya2709/Crowd-Analysis.git
cd Crowd-Analysis

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run web dashboard
python app.py
```

### Access Dashboard
Open browser: **http://127.0.0.1:5000**

---

## 📋 Usage

1. **Upload Video**: Click "Upload Video" tab
2. **Select File**: Choose MP4, AVI, MOV, or MKV file
3. **Start Processing**: Click "Upload & Start Processing"
4. **Monitor**: Watch real-time metrics on Dashboard tab
5. **View Results**: See processed video after completion
6. **Download**: Get CSV analytics from Download Reports tab

---

## 📁 Project Structure

```
Crowd-Analysis/
├── app.py                          # Flask web server (WEB)
├── web_pipeline.py                 # ML pipeline integration (WEB)
├── main.py                         # ML pipeline entry point
├── requirements.txt                # Python dependencies
├── config.py                       # Configuration settings
├── README.md                       # This file
│
├── templates/
│   └── dashboard.html              # Modern web UI (WEB)
├── static/
│   ├── css/style.css               # Dashboard styling (WEB)
│   ├── js/dashboard.js             # Interactive features (WEB)
│   ├── uploads/                    # User video storage
│   └── outputs/                    # Processed video storage
│
├── deep_sort/                      # Multi-object tracking
│   ├── tracker.py, track.py, nn_matching.py, etc.
│
├── YOLOv4-tiny/                    # Detection model
│   ├── yolov4-tiny.cfg
│   └── yolov4-tiny.weights
│
├── model_data/                     # Pre-trained models
│   ├── mars-small128.pb
│   └── coco/
│
├── processed_data/                 # Output analytics
│   ├── crowd_data.csv
│   ├── movement_data.csv
│   └── video_data.json
│
└── video/                          # Test videos
└── assets/                         # Documentation images
```

---

## 🎭 Dashboard Features

### Metric Cards
- **Total People Detected**: Peak crowd size reached
- **Current Crowd Density**: Real-time person count
- **Active Tracks**: Number of unique person IDs
- **Processing FPS**: Real-time speed performance

### Interactive Charts
- **Crowd Count Over Time**: Beautiful line chart with history
- **Live Analytics**: Live updates during processing
- **Key Metrics Panel**: Quick summary stats

### Results & Reports
- **Processed Video**: Watch with bounding boxes and IDs
- **Analysis Summary**: Total frames, max crowd, violations, abnormal frames
- **CSV Downloads**: Export crowd_data.csv and movement_data.csv

---

## 📊 Output Files

### crowd_data.csv
```
Time | Human Count | Social Distance Violations | Restricted Entry | Abnormal Activity
```

### movement_data.csv
```
Track ID | Entry Time | Exit Time | Movement Tracks
```

### video_data.json
```json
{
  "PROCESSING_FPS": 25.5,
  "VID_FPS": 30,
  "TRACK_MAX_AGE": 10,
  "START_TIME": "...",
  "END_TIME": "...",
  "PROCESS_TIME": 45.2
}
```

---

## 🔧 Configuration

Edit `config.py` to customize:
```python
YOLO_CONFIG = {
    "WEIGHTS_PATH": "YOLOv4-tiny/yolov4-tiny.weights",
    "CONFIG_PATH": "YOLOv4-tiny/yolov4-tiny.cfg",
    "CONFIDENCE_THRESHOLD": 0.5,
    "NMS_THRESHOLD": 0.4,
}
```

---

## ⚡ Performance

| Metric | Value |
|--------|-------|
| Detection Model | YOLOv4-Tiny |
| Input Resolution | 416x416 |
| Processing Speed | 15-30 FPS (CPU) |
| Memory Usage | ~2GB RAM |
| Supported Formats | MP4, AVI, MOV, MKV |

---

## 🎨 Web Dashboard Highlights

### Modern Design
- 🎭 Purple/violet gradient theme
- 📱 Fully responsive mobile-friendly
- ⚡ Smooth animations & transitions
- 🎯 Intuitive sidebar navigation

### Real-time Updates
- 📊 Animated metric cards
- 📈 Interactive Chart.js graphs
- 🔄 Auto-refresh during processing
- ⏱️ Color-coded status indicator

### Easy Management
- 📤 Simple drag-and-drop uploads
- 📥 One-click CSV download
- 🎬 Built-in HTML5 video player
- 💾 Automatic file organization

---

## 🛠️ Technology Stack

**Backend:**
- Python 3.x
- Flask (Web Framework)
- OpenCV (Computer Vision)
- TensorFlow (Deep Learning)
- NumPy, Pandas (Data Processing)

**Frontend:**
- HTML5, CSS3, JavaScript
- Bootstrap 5 Framework
- Chart.js (Visualization)
- Font Awesome Icons
- Google Fonts (Inter)

**ML Models:**
- YOLOv4-Tiny (Object Detection)
- Deep SORT (Multi-Object Tracking)
- MARS (Feature Extraction)

---

## 🐛 Troubleshooting

### Port 5000 Already in Use
```python
# Edit app.py last line:
app.run(debug=True, port=8000)
```

### Video Upload Issues
- ✅ Verify file format (MP4, AVI, MOV, MKV)
- ✅ Check file size (< 1GB recommended)
- ✅ Ensure `static/uploads/` has write permissions

### ML Pipeline Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Install FFmpeg for video processing
pip install imageio-ffmpeg
```

### CUDA/GPU Issues
If using GPU, ensure TensorFlow-GPU is installed:
```bash
pip install tensorflow-gpu
```

---

## 📌 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main dashboard |
| `/upload` | POST | Upload video file |
| `/process` | POST | Start ML pipeline processing |
| `/analytics` | GET | Get real-time metrics |
| `/results` | GET | Get final analysis results |
| `/download/<file>` | GET | Download CSV report |

---

## 🎓 How It Works

1. **Upload**: Video uploaded to `static/uploads/`
2. **Detection**: YOLOv4-Tiny detects people frame-by-frame
3. **Tracking**: Deep SORT maintains unique IDs across frames
4. **Analysis**: Crowd count, distance, abnormal activity computed
5. **Output**: Video saved with overlays, CSVs generated
6. **Display**: Results shown on dashboard with charts

---

## 🤝 Contributing

Improvements welcome! Consider:
- Additional detection models (YOLOv5, v8)
- Heatmap generation
- Database logging
- Mobile app version
- Cloud deployment (AWS, Azure, GCP)
- REST API scaling
- WebSocket for live streaming

---

## 📄 License

Open source - use freely, modify as needed.

---

## 🙏 Credits

**ML Pipeline**: Original crowd analysis framework  
**Web Dashboard**: Modern Flask + Chart.js interface  
**Detection**: YOLOv4-Tiny (AlexeyAB/darknet)  
**Tracking**: Deep SORT (nwojke/deep_sort)

---

## 👤 Author

**Kapuganti Nithya Sree**  
- Web Dashboard Development
- UI/UX Design
- API Integration
- GitHub: [Nithya2709](https://github.com/Nithya2709)

---

## 📞 Support

Have questions? 
- 💬 Create an Issue on GitHub
- 📧 Reach out with suggestions
- 🐛 Report bugs with details

---

## 🎉 Ready to Deploy!

Your crowd analysis system is ready!

**Start now:** `python app.py` → **http://127.0.0.1:5000**

Made with ❤️ for intelligent crowd monitoring

`config.py` contains all configurations for this program.

Place the **video source** under `VIDEO_CONFIG.VIDEO_CAP` in `config.py`

Refer to [User Manual](#user-manual) on how to use the `config.py` file.

## Running

Before you run the program, make sure you have input a valid **video source**. You have to provide your own video for the program. Replace the path at `VIDEO_CONFIG.VIDEO_CAP` in `config.py` with the path of your own video.

To process a video, run `main.py`

```shell
python3 main.py
```

`main.py` will yield a set of data from the video source in the form of csv and json. These data will be placed in the directory `processed_data`.

From these data, you can generate movement data, crowd summary and abnormal crowd movement.

```shell
python3 abnormal_data_process.py
python3 crowd_data_present.py
python3 movement_data_present.py
```

`abnormal_data_process.py` will yield a summary for the processed energy data set and a graph of energy level over count. This process will clean outlier if the data set has a skewness larger than 7.5

`crowd_data_present.py` will yield a heatmap and optical flow. Optical flow shows the tracks of each individual. Heatmap shows the spot where individuals stop; the stronger the color, the longer or more individual stop at the given spot.

`movement_data_present.py` will yield a summary plot of crowd count, violation count, restricted entry detection and abnormal activity over time(frames).

## Sample Output

### Optical flow of crowd movement

![Optical flow](assets/optical%20flow.png)

### Stationary location Heatmap

![Heatmap](assets/heatmap.png)

### Detection & Tracking

![Detection & Tracking](assets/detection.png)

### Social distance violation

![Social distance violation](assets/social%20distance.png)

### Video summary

![Video Summary](assets/crowd%20data.png)

### Energy level graph

![Energy graph](assets/energy%20graph.png)

## User Manual

### VIDEO_CONFIG

Configuration for video input.

|Video configuration| Description |
|-                  |-|
| VIDEO_CAP         | Video path. Put integer 0 for webcam |
| IS_CAM            | Is the video input real-time. The value accept boolean |
|CAM_APPROX_FPS     |If it is real time, input an approximate processing speed according. The value affects the data analysis, not video processing. The system can be run for 5 minutes to compute a rough processing speed. |
|HIGH_CAM           |Position of the camera. The value accepts boolean. This will affect the algorithm used to calculate distance for social distance checking. |
|START_TIME         |Start time of the video process. In the format of (Y:M:D:H:M:S:ms)

### YOLO_CONFIG

YOLO weight and cfg path. Warning! Do not touch without knowledge on OpenCV YOLO implementation.
| YOLO Configuration    | Description |
|-                      |-|
|WEIGHTS_PATH           | YOLO weight path |
|CONFIG_PATH            | YOLO config path |

### Other configuration

| Configuration         | Description |
|-                      |-|
|SHOW_PROCESSING_OUTPUT | To show the video output when processing. The value accepts boolean values. For true,the output will be shown. For false, the console will print a line “processing..” to let the user know the system is working.|
|SHOW_DETECT            | To show individuals detected. The value accepts boolean values. For true, a green bounding box will be drawn over the detected person. For false, nothing will be done.|
|DATA_RECORD            | To record data into files. The value accepts boolean values. For true, the data will be collected and recorded into file. For false, the data will not be collected, using lesser memory for the system.|
|DATA_RECORD_RATE       | The rate of data recording, used only for pre-recorded video processing. The value accepts integer not more than video FPS. For example, value of 10 indicates 10 data will be recorded per frame|
|RE_CHECK               | To check for restricted entry. The value accepts boolean values. For true, restricted entry will be checked. For false, nothing will be done.|
|RE_START_TIME          | Restricted entry timer start time. In the format of (H:M:S)|
|RE_END_TIME            | Restricted entry timer start time. In the format of (H:M:S)|
|SD_CHECK               | To check for social distance violations. The value accepts boolean values. For true, social distance will be checked. For false, nothing will be done.|
|SHOW_VIOLATION_COUNT   | To display social distance violation count. The value accepts boolean values. For true, social distance count will be displayed. For false, nothing will be done.|
|SHOW_TRACKING_ID       | To display the tracking id of the detected object. The value accepts boolean values. For true, tracking id of the detected object will be displayed. For false, nothing will be done.|
|SOCIAL_DISTANCE        | Minimum distance for social distance, in terms of pixels. The value accepts integer value.  The default value is 50.|
|ABNORMAL_CHECK         | To check for abnormal crowd activity. The value accepts boolean values. For true, abnormal crowd activity will be checked. For false, nothing will be done.|
|ABNORMAL_MIN_PEOPLE    | The minimum number of people to exist in the frame before abnormal activity will be checked. The value accepts integers. The default value is 5. |
|ABNORMAL_ENERGY        | Threshold for energy to be classified as abnormal energy. The value accepts integers. The value should be computed with abnormal_data_process.py when data is extracted from a video.|
|ABNORMAL_THRESH        | Threshold for the ratio of abnormal energy count over the total detected person to trigger abnormal activity warning. The value accepts float and should be between 0 to 1. The default value is 0.66.|
|MIN_CONF               | Threshold for YOLO human detection minimum confidence. The value accepts float and should be between 0 to 1. The default value is 0.3. Warning, best not to change the value without prior knowledge on YOLO|
|NMS_THRESH             | Threshold for Non-maxima suppression on detected objects from YOLO. The value accepts float and should be between 0 to 1. The default value is 0.2. Warning, best not to change the value without prior knowledge on YOLO and NMS|
|FRAME_SIZE             | Frame size to be resized and used in video processing. The value accepts integers and should be between 480 to 1920. The default value is 720.|
|TRACK_MAX_AGE          | Tracker max missing age before removing in terms of seconds. The value accepts integers. The default value is 3. Warning! Do not change the value without prior knowledge on Deep SORT and object detection on video.
