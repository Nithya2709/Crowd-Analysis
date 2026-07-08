import os
import datetime
import time
import json
import subprocess

import cv2
import numpy as np

from config import YOLO_CONFIG, DATA_RECORD_RATE, FRAME_SIZE, TRACK_MAX_AGE
from video_process import video_process
from deep_sort import nn_matching
from deep_sort.tracker import Tracker
from deep_sort import generate_detections as gdet


def _transcode_to_h264_mp4(input_path, output_path):
	"""
	Transcode an input video to an H.264 MP4 that is broadly browser-playable.

	Returns True on success, False on failure.
	"""
	try:
		import imageio_ffmpeg
	except Exception:
		return False

	ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
	cmd = [
		ffmpeg_exe,
		"-y",
		"-i",
		input_path,
		"-c:v",
		"libx264",
		"-pix_fmt",
		"yuv420p",
		"-movflags",
		"+faststart",
		output_path,
	]
	try:
		subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
		return True
	except Exception:
		return False


def run_crowd_analysis(video_path, output_video_path="static/outputs/processed.mp4"):
	"""
	Run the existing YOLOv4-Tiny + Deep SORT crowd analysis pipeline on a single
	video file.

	Parameters
	----------
	video_path : str
		Absolute or relative path to the input video file.
	output_video_path : str
		Path where the processed video (with bounding boxes and overlays) will
		be written. If None, no video file is saved.

	Returns
	-------
	dict
		Dictionary containing paths to the processed video and analytics files,
		as well as basic summary metadata.
	"""

	# Ensure directories for analytics exist
	processed_dir = "processed_data"
	if not os.path.exists(processed_dir):
		os.makedirs(processed_dir)

	movement_csv_path = os.path.join(processed_dir, "movement_data.csv")
	crowd_csv_path = os.path.join(processed_dir, "crowd_data.csv")

	# Open CSV files for appending (headers added if file is new/empty)
	movement_data_file = open(movement_csv_path, "w", newline="")
	crowd_data_file = open(crowd_csv_path, "w", newline="")

	import csv

	movement_data_writer = csv.writer(movement_data_file)
	crowd_data_writer = csv.writer(crowd_data_file)

	# Write headers
	if os.path.getsize(movement_csv_path) == 0:
		movement_data_writer.writerow(
			["Track ID", "Entry time", "Exit Time", "Movement Tracks"]
		)
	if os.path.getsize(crowd_csv_path) == 0:
		crowd_data_writer.writerow(
			["Time", "Human Count", "Social Distance violate", "Restricted Entry", "Abnormal Activity"]
		)

	# Video capture
	cap = cv2.VideoCapture(video_path)
	vid_fps = cap.get(cv2.CAP_PROP_FPS)
	frame_count_total = cap.get(cv2.CAP_PROP_FRAME_COUNT)

	# Load YOLOv4-tiny network
	weights_path = YOLO_CONFIG["WEIGHTS_PATH"]
	config_path = YOLO_CONFIG["CONFIG_PATH"]

	net = cv2.dnn.readNetFromDarknet(config_path, weights_path)
	net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
	net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

	layer_names = net.getLayerNames()
	ln = [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]

	# Deep SORT tracker setup
	max_cosine_distance = 0.7
	nn_budget = None

	# For uploaded videos we treat input as file, not live camera.
	max_age = DATA_RECORD_RATE * TRACK_MAX_AGE
	if max_age > 30:
		max_age = 30

	model_filename = "model_data/mars-small128.pb"
	encoder = gdet.create_box_encoder(model_filename, batch_size=1)
	metric = nn_matching.NearestNeighborDistanceMetric(
		"cosine", max_cosine_distance, nn_budget
	)
	tracker = Tracker(metric, max_age=max_age)

	start_time_wall = time.time()

	# Run main processing loop and optionally save processed video
	raw_output_path = None
	if output_video_path is not None:
		root, ext = os.path.splitext(output_video_path)
		raw_output_path = f"{root}_raw{ext if ext else '.mp4'}"

	processing_fps = video_process(
		cap,
		FRAME_SIZE,
		net,
		ln,
		encoder,
		tracker,
		movement_data_writer,
		crowd_data_writer,
		output_video_path=raw_output_path if raw_output_path is not None else None,
	)

	cv2.destroyAllWindows()
	movement_data_file.close()
	crowd_data_file.close()
	cap.release()

	end_time_wall = time.time()
	process_time = end_time_wall - start_time_wall

	# Compute basic metadata for this run
	if processing_fps is None and vid_fps > 0:
		processing_fps = round(
			frame_count_total / process_time, 2
		)

	data_record_frame = int(vid_fps / DATA_RECORD_RATE) if vid_fps else 1

	start_time_video = datetime.datetime.now()
	time_elapsed = (
		round(frame_count_total / vid_fps) if vid_fps else 0
	)
	end_time_video = start_time_video + datetime.timedelta(seconds=time_elapsed)

	# Transcode to browser-friendly H.264 MP4 (if requested)
	final_output_path = output_video_path
	if raw_output_path is not None:
		ok = _transcode_to_h264_mp4(raw_output_path, output_video_path)
		if ok:
			try:
				os.remove(raw_output_path)
			except OSError:
				pass
		else:
			# Fall back to serving the raw file if transcoding is unavailable.
			final_output_path = raw_output_path

	video_data = {
		"IS_CAM": False,
		"DATA_RECORD_FRAME": data_record_frame,
		"VID_FPS": vid_fps if vid_fps else processing_fps,
		"PROCESSED_FRAME_SIZE": FRAME_SIZE,
		"TRACK_MAX_AGE": TRACK_MAX_AGE,
		"START_TIME": start_time_video.strftime("%d/%m/%Y, %H:%M:%S"),
		"END_TIME": end_time_video.strftime("%d/%m/%Y, %H:%M:%S"),
		"PROCESS_TIME": process_time,
		"PROCESSING_FPS": processing_fps,
	}

	with open(os.path.join(processed_dir, "video_data.json"), "w") as f:
		json.dump(video_data, f)

	return {
		"processed_video": final_output_path,
		"movement_csv": movement_csv_path,
		"crowd_csv": crowd_csv_path,
		"video_data": video_data,
	}

