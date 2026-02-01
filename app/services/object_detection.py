import cv2
import numpy as np
from typing import List, Dict, Tuple

class ObjectDetector:
    """
    Xác định vị trí vật thể sử dụng:
    1. Background subtraction
    2. Contour detection
    3. Bounding box estimation
    4. Distance estimation
    
    Trong production sẽ dùng YOLO/SSD
    """
    
    def __init__(self):
        # Background subtractor
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500,
            varThreshold=16,
            detectShadows=True
        )
        
        # Minimum object size
        self.min_area = 500
        
        # Camera parameters (giả lập)
        self.focal_length = 700  # pixels
        self.real_object_width = 1.8  # meters (width of a car)
    
    def detect_objects_simple(self, frame: np.ndarray) -> List[Dict]:
        """
        Phát hiện vật thể đơn giản bằng background subtraction
        """
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # Remove shadows (value 127)
        fg_mask[fg_mask == 127] = 0
        
        # Morphology operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            fg_mask, 
            cv2.RETR_EXTERNAL, 
            cv2.RETR_EXTERNAL
        )
        
        objects = []
        for contour in contours:
            area = cv2.contourArea(contour)
            
            if area < self.min_area:
                continue
            
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            
            # Estimate distance
            distance = self.estimate_distance(w)
            
            # Classify object type (simplified)
            object_type = self.classify_object(w, h, area)
            
            objects.append({
                'type': object_type,
                'bbox': [x, y, w, h],
                'center': (x + w//2, y + h//2),
                'distance': distance,
                'area': area,
                'confidence': 0.7
            })
        
        return objects
    
    def estimate_distance(self, object_width_pixels: int) -> float:
        """
        Ước lượng khoảng cách đến vật thể
        Sử dụng công thức: Distance = (Real_Width * Focal_Length) / Pixel_Width
        """
        if object_width_pixels == 0:
            return 100.0
        
        distance = (self.real_object_width * self.focal_length) / object_width_pixels
        return float(distance)
    
    def classify_object(self, width: int, height: int, area: int) -> str:
        """
        Phân loại vật thể đơn giản dựa trên kích thước
        Trong production sẽ dùng CNN
        """
        aspect_ratio = width / height if height > 0 else 0
        
        if area > 10000:
            if 1.5 < aspect_ratio < 3.0:
                return "car"
            elif aspect_ratio > 3.0:
                return "truck"
            else:
                return "large_object"
        elif area > 2000:
            if 0.3 < aspect_ratio < 0.8:
                return "pedestrian"
            else:
                return "motorcycle"
        else:
            return "small_object"
    
    def detect_with_hog(self, frame: np.ndarray) -> List[Dict]:
        """
        Phát hiện người đi bộ sử dụng HOG + SVM
        """
        # Initialize HOG descriptor
        hog = cv2.HOGDescriptor()
        hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        
        # Detect pedestrians
        boxes, weights = hog.detectMultiScale(
            frame,
            winStride=(8, 8),
            padding=(4, 4),
            scale=1.05
        )
        
        objects = []
        for (x, y, w, h), weight in zip(boxes, weights):
            distance = self.estimate_distance(w)
            
            objects.append({
                'type': 'pedestrian',
                'bbox': [int(x), int(y), int(w), int(h)],
                'center': (int(x + w//2), int(y + h//2)),
                'distance': float(distance),
                'confidence': float(weight)
            })
        
        return objects
    
    def track_objects(
        self, 
        current_objects: List[Dict], 
        previous_objects: List[Dict]
    ) -> List[Dict]:
        """
        Tracking vật thể giữa các frame
        Sử dụng IoU (Intersection over Union)
        """
        if not previous_objects:
            # Assign new IDs
            for i, obj in enumerate(current_objects):
                obj['id'] = i
            return current_objects
        
        # Match objects using IoU
        for curr_obj in current_objects:
            best_iou = 0
            best_match = None
            
            for prev_obj in previous_objects:
                iou = self.calculate_iou(
                    curr_obj['bbox'], 
                    prev_obj['bbox']
                )
                
                if iou > best_iou:
                    best_iou = iou
                    best_match = prev_obj
            
            if best_iou > 0.3 and best_match:
                curr_obj['id'] = best_match['id']
            else:
                curr_obj['id'] = max([o.get('id', 0) for o in previous_objects]) + 1
        
        return current_objects
    
    def calculate_iou(self, box1: List[int], box2: List[int]) -> float:
        """Tính Intersection over Union"""
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2
        
        # Intersection
        xi1 = max(x1, x2)
        yi1 = max(y1, y2)
        xi2 = min(x1 + w1, x2 + w2)
        yi2 = min(y1 + h1, y2 + h2)
        
        inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
        
        # Union
        box1_area = w1 * h1
        box2_area = w2 * h2
        union_area = box1_area + box2_area - inter_area
        
        if union_area == 0:
            return 0.0
        
        return inter_area / union_area

object_detector = ObjectDetector()
