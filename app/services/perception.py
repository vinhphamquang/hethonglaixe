import numpy as np
from typing import List, Tuple
from app.models import DetectedObject, SensorData
from app.services.lane_detection import lane_detector

class PerceptionService:
    """Xử lý dữ liệu cảm biến và nhận diện đối tượng"""
    
    def __init__(self):
        self.detection_threshold = 0.5
        self.lane_detector = lane_detector
    
    def process_camera_data(self, camera_frame: str) -> List[DetectedObject]:
        """
        Phát hiện đối tượng từ camera
        Trong thực tế sẽ dùng YOLO, Faster R-CNN, etc.
        """
        # Giả lập phát hiện đối tượng
        detected_objects = []
        
        # Ví dụ: phát hiện xe phía trước
        detected_objects.append(DetectedObject(
            object_type="car",
            confidence=0.95,
            bbox=[320, 240, 100, 80],
            distance=15.5
        ))
        
        return detected_objects
    
    def detect_lanes(self, camera_frame: np.ndarray) -> dict:
        """
        Phát hiện làn đường sử dụng advanced lane detector
        Trả về thông tin làn đường
        """
        return self.lane_detector.detect_lanes(camera_frame)
    
    def process_lidar_data(self, lidar_points: List[List[float]]) -> List[DetectedObject]:
        """Xử lý dữ liệu LiDAR để phát hiện chướng ngại vật"""
        detected_objects = []
        
        if not lidar_points:
            return detected_objects
        
        # Clustering và phát hiện đối tượng từ point cloud
        # Đơn giản hóa: tìm các điểm gần
        points = np.array(lidar_points)
        close_points = points[np.linalg.norm(points[:, :2], axis=1) < 20]
        
        if len(close_points) > 0:
            detected_objects.append(DetectedObject(
                object_type="obstacle",
                confidence=0.85,
                bbox=[0, 0, 0, 0],
                distance=float(np.min(np.linalg.norm(close_points[:, :2], axis=1)))
            ))
        
        return detected_objects
    
    def fuse_sensor_data(self, sensor_data: SensorData) -> List[DetectedObject]:
        """Kết hợp dữ liệu từ nhiều cảm biến"""
        all_objects = []
        
        if sensor_data.camera_frame:
            all_objects.extend(self.process_camera_data(sensor_data.camera_frame))
        
        if sensor_data.lidar_points:
            all_objects.extend(self.process_lidar_data(sensor_data.lidar_points))
        
        return all_objects

perception_service = PerceptionService()
