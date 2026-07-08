import os
import time
import threading
import csv
import json
from flask import (
	Flask,
	render_template,
	request,
	jsonify,
	send_from_directory,
	url_for,
)

from web_pipeline import run_crowd_analysis

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "static", "outputs")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "processed_data")

ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}

app = Flask(__name__)
app.secret_key = "crowd-dashboard-secret"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Simple global job state (single job at a time)
CURRENT_JOB = {
	"status": "idle",        # idle | uploaded | processing | done | error
	"upload_path": None,
	"processed_video": None,
	"movement_csv": None,
	"crowd_csv": None,
	"video_data": {},
	"error": None,
}


def ensure_directories():
	for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER, PROCESSED_DATA_DIR]:
		if not os.path.exists(folder):
			os.makedirs(folder)


def allowed_file(filename: str) -> bool:
	return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def dashboard():
	"""Main dashboard page with sidebar, cards, charts, upload, and results."""
	return render_template("dashboard.html")


@app.route("/upload", methods=["POST"])
def upload():
	"""Upload endpoint: saves video and marks job as 'uploaded'."""
	if "video" not in request.files:
		return jsonify({"success": False, "message": "No file part"}), 400

	file = request.files["video"]
	if file.filename == "":
		return jsonify({"success": False, "message": "No file selected"}), 400

	if not allowed_file(file.filename):
		return jsonify({"success": False, "message": "Unsupported file type"}), 400

	# Save file with timestamp prefix
	timestamp = int(time.time())
	filename = f"{timestamp}_{file.filename}"
	abs_path = os.path.join(UPLOAD_FOLDER, filename)
	file.save(abs_path)

	# Reset current job
	CURRENT_JOB["status"] = "uploaded"
	CURRENT_JOB["upload_path"] = abs_path
	CURRENT_JOB["processed_video"] = None
	CURRENT_JOB["movement_csv"] = None
	CURRENT_JOB["crowd_csv"] = None
	CURRENT_JOB["video_data"] = {}
	CURRENT_JOB["error"] = None

	return jsonify({"success": True, "message": "File uploaded", "filename": filename})


def _run_job():
	"""Background worker that runs the ML pipeline on CURRENT_JOB['upload_path']."""
	try:
		CURRENT_JOB["status"] = "processing"
		video_path = CURRENT_JOB["upload_path"]
		if not video_path or not os.path.exists(video_path):
			raise RuntimeError("Uploaded video not found")

		# Build an output video path (absolute)
		timestamp = int(time.time())
		processed_name = f"processed_{timestamp}.mp4"
		output_video_abs = os.path.join(OUTPUT_FOLDER, processed_name)

		# Call your existing ML pipeline
		results = run_crowd_analysis(video_path=video_path, output_video_path=output_video_abs)

		CURRENT_JOB["processed_video"] = results.get("processed_video", output_video_abs)
		CURRENT_JOB["movement_csv"] = results.get("movement_csv")
		CURRENT_JOB["crowd_csv"] = results.get("crowd_csv")
		CURRENT_JOB["video_data"] = results.get("video_data", {})
		CURRENT_JOB["status"] = "done"
	except Exception as e:
		CURRENT_JOB["status"] = "error"
		CURRENT_JOB["error"] = str(e)


@app.route("/process", methods=["POST"])
def process():
	"""Start processing the last uploaded video in the background."""
	if CURRENT_JOB["status"] not in ("uploaded", "idle", "error"):
		# Already processing or done
		return jsonify({"success": False, "message": f"Job already {CURRENT_JOB['status']}"})

	if not CURRENT_JOB["upload_path"]:
		return jsonify({"success": False, "message": "No uploaded video to process"}), 400

	# Start worker thread
	worker = threading.Thread(target=_run_job, daemon=True)
	worker.start()

	return jsonify({"success": True, "message": "Processing started"})


@app.route("/analytics", methods=["GET"])
def analytics():
	"""
	Return analytics snapshot for the current job:

	- status
	- total_people_detected (max crowd)
	- current_crowd_density (last crowd count)
	- active_track_ids (approx == last crowd count)
	- processing_fps
	- crowd_count_series: {times: [...], values: [...]}
	"""
	status = CURRENT_JOB["status"]
	crowd_csv = CURRENT_JOB.get("crowd_csv") or os.path.join(PROCESSED_DATA_DIR, "crowd_data.csv")

	total_people_detected = 0
	current_crowd_density = 0
	active_track_ids = 0
	times = []
	values = []

	if os.path.exists(crowd_csv):
		with open(crowd_csv, "r") as f:
			reader = csv.reader(f)
			next(reader, None)  # header
			for row in reader:
				if len(row) < 2:
					continue
				t = row[0]
				count = int(row[1])
				times.append(t)
				values.append(count)
				total_people_detected = max(total_people_detected, count)
				current_crowd_density = count

	active_track_ids = current_crowd_density  # approximation

	video_data = CURRENT_JOB.get("video_data", {}) or {}
	processing_fps = video_data.get("PROCESSING_FPS")

	return jsonify(
		{
			"status": status,
			"total_people_detected": total_people_detected,
			"current_crowd_density": current_crowd_density,
			"active_track_ids": active_track_ids,
			"processing_fps": processing_fps,
			"crowd_count_series": {"times": times, "values": values},
			"error": CURRENT_JOB.get("error"),
		}
	)


@app.route("/results", methods=["GET"])
def results():
	"""Return final results info: processed video URL, CSV download links, summary stats."""
	if CURRENT_JOB["status"] not in ("done", "error"):
		return jsonify({"success": False, "message": "Job not finished yet", "status": CURRENT_JOB["status"]})

	crowd_csv = CURRENT_JOB.get("crowd_csv") or os.path.join(PROCESSED_DATA_DIR, "crowd_data.csv")
	movement_csv = CURRENT_JOB.get("movement_csv") or os.path.join(PROCESSED_DATA_DIR, "movement_data.csv")

	# Summary from crowd_data.csv
	total_frames = 0
	max_crowd = 0
	total_violations = 0
	abnormal_frames = 0

	if os.path.exists(crowd_csv):
		with open(crowd_csv, "r") as f:
			reader = csv.reader(f)
			next(reader, None)
			for row in reader:
				if len(row) < 5:
					continue
				total_frames += 1
				human_count = int(row[1])
				violate_count = int(row[2])
				abnormal_activity = bool(int(row[4]))
				max_crowd = max(max_crowd, human_count)
				total_violations += violate_count
				if abnormal_activity:
					abnormal_frames += 1

	summary = {
		"total_frames": total_frames,
		"max_crowd": max_crowd,
		"total_violations": total_violations,
		"abnormal_frames": abnormal_frames,
	}

	# Build URLs for frontend
	processed_abs = CURRENT_JOB["processed_video"]
	processed_name = os.path.basename(processed_abs) if processed_abs else None
	processed_url = url_for("static", filename=f"outputs/{processed_name}") if processed_name else None

	resp = {
		"success": CURRENT_JOB["status"] == "done",
		"status": CURRENT_JOB["status"],
		"processed_video_url": processed_url,
		"movement_csv_name": os.path.basename(movement_csv) if movement_csv else None,
		"crowd_csv_name": os.path.basename(crowd_csv) if crowd_csv else None,
		"video_data": CURRENT_JOB.get("video_data", {}),
		"summary": summary,
		"error": CURRENT_JOB.get("error"),
	}
	return jsonify(resp)


@app.route("/download/<path:filename>")
def download_csv(filename):
	"""Download CSV from processed_data/."""
	return send_from_directory(PROCESSED_DATA_DIR, filename, as_attachment=True)


if __name__ == "__main__":
	ensure_directories()
	app.run(debug=True)

