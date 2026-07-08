"""
Evaluation Metrics Module for Crowd Analysis ML Pipeline
=========================================================

This module computes evaluation metrics for:
1. Detection Performance: Precision, Recall, F1-score, mAP (mean Average Precision)
2. Tracking Performance: MOTA (Multiple Object Tracking Accuracy), IDF1 (ID F1-score)
3. Crowd Analysis Performance: Density estimation accuracy, anomaly detection metrics

Author: Research Implementation
Date: March 2026
"""

import numpy as np
from collections import defaultdict
from scipy.spatial.distance import cdist
import json


class DetectionMetrics:
    """
    Computes detection metrics (Precision, Recall, F1-score, mAP).
    
    Assumes ground truth and predicted bounding boxes in format:
    [x_min, y_min, x_max, y_max, confidence]
    """
    
    def __init__(self, iou_threshold=0.5):
        """
        Args:
            iou_threshold: Minimum IoU to consider a detection as match (default: 0.5)
        """
        self.iou_threshold = iou_threshold
        self.tp = []
        self.fp = []
        self.confidences = []
        self.total_gt = 0
        
    def _compute_iou(self, bbox1, bbox2):
        """
        Compute Intersection over Union (IoU) between two bounding boxes.
        
        Formula: IoU = Area(Intersection) / Area(Union)
        
        Args:
            bbox1, bbox2: [x_min, y_min, x_max, y_max]
            
        Returns:
            float: IoU score (0-1)
        """
        x_left = max(bbox1[0], bbox2[0])
        y_top = max(bbox1[1], bbox2[1])
        x_right = min(bbox1[2], bbox2[2])
        y_bottom = min(bbox1[3], bbox2[3])
        
        if x_right < x_left or y_bottom < y_top:
            return 0.0
        
        intersection = (x_right - x_left) * (y_bottom - y_top)
        
        bbox1_area = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        bbox2_area = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        union = bbox1_area + bbox2_area - intersection
        
        return intersection / union if union > 0 else 0
    
    def add_detections(self, frame_idx, gt_bboxes, pred_bboxes):
        """
        Process detections for a single frame.
        
        Args:
            frame_idx: Frame index
            gt_bboxes: List of ground truth [x_min, y_min, x_max, y_max]
            pred_bboxes: List of predicted [x_min, y_min, x_max, y_max, confidence]
        """
        self.total_gt += len(gt_bboxes)
        
        # Sort predictions by confidence (descending)
        pred_bboxes = sorted(pred_bboxes, key=lambda x: x[4], reverse=True)
        
        # Track matched ground truth
        matched_gt = set()
        
        for pred in pred_bboxes:
            max_iou = 0
            max_idx = -1
            
            # Find best matching ground truth
            for gt_idx, gt in enumerate(gt_bboxes):
                if gt_idx in matched_gt:
                    continue
                
                iou = self._compute_iou(pred[:4], gt)
                if iou > max_iou:
                    max_iou = iou
                    max_idx = gt_idx
            
            # Check if detection matches
            if max_iou >= self.iou_threshold and max_idx != -1:
                self.tp.append(1)
                matched_gt.add(max_idx)
            else:
                self.tp.append(0)
            
            self.confidences.append(pred[4])
    
    def compute_metrics(self):
        """
        Compute Precision, Recall, F1-score.
        
        Formulas:
            - Precision = TP / (TP + FP)
            - Recall = TP / (TP + FN)
            - F1 = 2 * (Precision * Recall) / (Precision + Recall)
            
        Returns:
            dict: {precision, recall, f1_score, tp_count, fp_count, fn_count}
        """
        if len(self.tp) == 0:
            return {"precision": 0, "recall": 0, "f1_score": 0}
        
        tp = sum(self.tp)
        fp = len(self.tp) - tp
        fn = self.total_gt - tp
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1_score, 4),
            "tp_count": tp,
            "fp_count": fp,
            "fn_count": fn,
            "total_detections": len(self.tp),
            "total_ground_truth": self.total_gt
        }
    
    def compute_map(self, num_classes=1):
        """
        Compute mean Average Precision (mAP) across all confidence thresholds.
        
        This is the standard metric for object detection in COCO/Pascal VOC datasets.
        
        Formula:
            AP = ∫(Precision(Recall)) dRecall
            mAP = (1/K) * Σ AP_k for K classes
        
        Returns:
            dict: {mAP, average_precision_per_threshold}
        """
        if len(self.tp) == 0:
            return {"mAP": 0}
        
        # Sort by confidence
        sorted_indices = np.argsort(self.confidences)[::-1]
        tp_sorted = [self.tp[i] for i in sorted_indices]
        
        # Compute cumulative TP and FP
        tp_cumsum = np.cumsum(tp_sorted)
        fp_cumsum = np.cumsum([1 - x for x in tp_sorted])
        
        # Compute precision and recall
        recalls = tp_cumsum / self.total_gt if self.total_gt > 0 else np.zeros_like(tp_cumsum)
        precisions = tp_cumsum / (tp_cumsum + fp_cumsum)
        
        # Compute AP - using 11-point interpolation
        ap = 0
        for recall_threshold in np.arange(0, 1.1, 0.1):
            if np.sum(recalls >= recall_threshold) == 0:
                p = 0
            else:
                p = np.max(precisions[recalls >= recall_threshold])
            ap += p / 11
        
        return {
            "mAP": round(ap, 4),
            "average_precisions": list(zip([f"{x:.1f}" for x in np.arange(0, 1.1, 0.1)], 
                                          [round(p, 4) for p in precisions[:11]]))
        }


class TrackingMetrics:
    """
    Compute tracking metrics: MOTA (Multiple Object Tracking Accuracy), 
    IDF1 (ID F1-score), etc.
    
    These metrics evaluate the quality of object tracking over time.
    """
    
    def __init__(self, iou_threshold=0.5):
        """
        Args:
            iou_threshold: Minimum IoU for track-detection association
        """
        self.iou_threshold = iou_threshold
        self.frames_data = []  # List of {frame_idx, gt_tracks, pred_tracks}
        
    def _compute_iou(self, bbox1, bbox2):
        """Compute IoU between two bounding boxes."""
        x_left = max(bbox1[0], bbox2[0])
        y_top = max(bbox1[1], bbox2[1])
        x_right = min(bbox1[2], bbox2[2])
        y_bottom = min(bbox1[3], bbox2[3])
        
        if x_right < x_left or y_bottom < y_top:
            return 0.0
        
        intersection = (x_right - x_left) * (y_bottom - y_top)
        bbox1_area = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        bbox2_area = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        union = bbox1_area + bbox2_area - intersection
        
        return intersection / union if union > 0 else 0
    
    def add_frame(self, frame_idx, gt_tracks, pred_tracks):
        """
        Add frame data for tracking evaluation.
        
        Args:
            frame_idx: Frame index
            gt_tracks: Dict {track_id: [x_min, y_min, x_max, y_max]}
            pred_tracks: Dict {track_id: [x_min, y_min, x_max, y_max]}
        """
        self.frames_data.append({
            'frame_idx': frame_idx,
            'gt_tracks': gt_tracks,
            'pred_tracks': pred_tracks
        })
    
    def compute_mota(self):
        """
        Compute MOTA (Multiple Object Tracking Accuracy).
        
        Formula: MOTA = 1 - (FN + FP + ID_SW) / GT_total
        
        Where:
            - FN: False Negatives (missed detections)
            - FP: False Positives (wrong detections)
            - ID_SW: Identity Switches (track ID changes)
            - GT_total: Total ground truth objects
            
        Returns:
            dict: {MOTA, false_negatives, false_positives, id_switches}
        """
        if not self.frames_data:
            return {"MOTA": 0}
        
        fn = 0  # False negatives (missed detections)
        fp = 0  # False positives (incorrect detections)
        id_switches = 0  # Track ID changes
        gt_total = 0
        
        # Track previous frame associations for ID switch detection
        prev_associations = {}
        
        for frame_data in self.frames_data:
            gt_tracks = frame_data['gt_tracks']
            pred_tracks = frame_data['pred_tracks']
            
            gt_total += len(gt_tracks)
            matched_gt = set()
            matched_pred = set()
            
            # Associate predictions with ground truth
            for pred_id, pred_bbox in pred_tracks.items():
                max_iou = 0
                max_gt_id = None
                
                for gt_id, gt_bbox in gt_tracks.items():
                    if gt_id in matched_gt:
                        continue
                    
                    iou = self._compute_iou(pred_bbox, gt_bbox)
                    if iou > max_iou:
                        max_iou = iou
                        max_gt_id = gt_id
                
                if max_iou >= self.iou_threshold and max_gt_id is not None:
                    matched_gt.add(max_gt_id)
                    matched_pred.add(pred_id)
                    
                    # Check for ID switches
                    if max_gt_id in prev_associations:
                        if prev_associations[max_gt_id] != pred_id:
                            id_switches += 1
                    prev_associations[max_gt_id] = pred_id
                else:
                    fp += 1
            
            # Count false negatives (unmatched ground truth)
            fn += len(gt_tracks) - len(matched_gt)
        
        mota = 1 - (fn + fp + id_switches) / gt_total if gt_total > 0 else 0
        
        return {
            "MOTA": round(max(mota, -2), 4),  # MOTA can be negative
            "false_negatives": fn,
            "false_positives": fp,
            "id_switches": id_switches,
            "total_ground_truth": gt_total
        }
    
    def compute_idf1(self):
        """
        Compute IDF1 (ID F1-score).
        
        This metric compares predicted tracks with ground truth tracks,
        considering both detection accuracy and ID consistency.
        
        Formula:
            IDF1 = 2 * (ID_Precision * ID_Recall) / (ID_Precision + ID_Recall)
            
            Where:
            - ID_Precision = TP_outs / (TP_outs + FP_outs)
            - ID_Recall = TP_outs / (TP_outs + FN_outs)
        
        Returns:
            dict: {IDF1, id_precision, id_recall}
        """
        if not self.frames_data:
            return {"IDF1": 0}
        
        # Build complete track trajectories
        gt_trajectories = defaultdict(list)  # track_id -> [(frame, bbox)]
        pred_trajectories = defaultdict(list)
        
        for frame_data in self.frames_data:
            for gt_id, bbox in frame_data['gt_tracks'].items():
                gt_trajectories[gt_id].append((frame_data['frame_idx'], bbox))
            
            for pred_id, bbox in frame_data['pred_tracks'].items():
                pred_trajectories[pred_id].append((frame_data['frame_idx'], bbox))
        
        # Compute frame-by-frame associations
        c_matrix = np.zeros((len(gt_trajectories), len(pred_trajectories)))
        
        gt_ids = list(gt_trajectories.keys())
        pred_ids = list(pred_trajectories.keys())
        
        for gt_idx, gt_id in enumerate(gt_ids):
            for pred_idx, pred_id in enumerate(pred_ids):
                matches = 0
                for frame_check in self.frames_data:
                    gt_bbox = frame_check['gt_tracks'].get(gt_id)
                    pred_bbox = frame_check['pred_tracks'].get(pred_id)
                    
                    if gt_bbox and pred_bbox:
                        if self._compute_iou(pred_bbox, gt_bbox) >= self.iou_threshold:
                            matches += 1
                
                c_matrix[gt_idx, pred_idx] = matches
        
        tp_sum = np.trace(c_matrix)
        fn_sum = np.sum(c_matrix) - tp_sum
        fp_sum = np.sum(c_matrix) - tp_sum
        
        id_precision = tp_sum / (tp_sum + fp_sum) if (tp_sum + fp_sum) > 0 else 0
        id_recall = tp_sum / (tp_sum + fn_sum) if (tp_sum + fn_sum) > 0 else 0
        
        idf1 = 2 * (id_precision * id_recall) / (id_precision + id_recall) \
               if (id_precision + id_recall) > 0 else 0
        
        return {
            "IDF1": round(idf1, 4),
            "ID_Precision": round(id_precision, 4),
            "ID_Recall": round(id_recall, 4),
            "total_gt_tracks": len(gt_trajectories),
            "total_pred_tracks": len(pred_trajectories)
        }


class CrowdAnalysisMetrics:
    """
    Metrics specific to crowd analysis:
    - Crowd count estimation accuracy
    - Anomaly detection precision/recall
    - Density estimation metrics
    """
    
    def __init__(self):
        self.crowd_estimates = []
        self.crowd_ground_truth = []
        self.anomaly_predictions = []
        self.anomaly_ground_truth = []
    
    def add_crowd_count(self, predicted, actual):
        """Add crowd count comparison."""
        self.crowd_estimates.append(predicted)
        self.crowd_ground_truth.append(actual)
    
    def add_anomaly_detection(self, predicted_label, ground_truth_label):
        """
        Add anomaly detection result (binary: normal=0, anomaly=1).
        """
        self.anomaly_predictions.append(predicted_label)
        self.anomaly_ground_truth.append(ground_truth_label)
    
    def compute_crowd_count_mae(self):
        """
        Compute Mean Absolute Error for crowd count estimation.
        
        Formula: MAE = (1/n) * Σ |predicted_i - actual_i|
        """
        if not self.crowd_estimates:
            return 0
        
        errors = np.abs(np.array(self.crowd_estimates) - np.array(self.crowd_ground_truth))
        mae = np.mean(errors)
        mape = np.mean(errors / (np.array(self.crowd_ground_truth) + 1e-6)) * 100
        
        return {
            "MAE": round(float(mae), 4),
            "MAPE": round(float(mape), 2),  # Mean Absolute Percentage Error
            "max_error": round(float(np.max(errors)), 4),
            "min_error": round(float(np.min(errors)), 4)
        }
    
    def compute_anomaly_detection_metrics(self):
        """
        Compute precision, recall, F1 for anomaly detection (binary classification).
        """
        if not self.anomaly_predictions:
            return {"precision": 0, "recall": 0, "f1_score": 0}
        
        predictions = np.array(self.anomaly_predictions, dtype=int)
        ground_truth = np.array(self.anomaly_ground_truth, dtype=int)
        
        tp = np.sum((predictions == 1) & (ground_truth == 1))
        fp = np.sum((predictions == 1) & (ground_truth == 0))
        fn = np.sum((predictions == 0) & (ground_truth == 1))
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "true_positives": int(tp),
            "false_positives": int(fp),
            "false_negatives": int(fn)
        }
    
    def compute_all_metrics(self):
        """Return all crowd metrics in one dictionary."""
        return {
            "crowd_count": self.compute_crowd_count_mae(),
            "anomaly_detection": self.compute_anomaly_detection_metrics()
        }


def generate_metrics_report(detection_metrics, tracking_metrics, crowd_metrics):
    """
    Generate comprehensive evaluation report.
    
    Returns:
        dict: Complete metrics summary formatted for research papers
    """
    report = {
        "detection_performance": {
            **detection_metrics.compute_metrics(),
            **detection_metrics.compute_map()
        },
        "tracking_performance": {
            **tracking_metrics.compute_mota(),
            **tracking_metrics.compute_idf1()
        },
        "crowd_analysis_performance": crowd_metrics.compute_all_metrics()
    }
    return report
