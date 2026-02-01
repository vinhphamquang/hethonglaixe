import numpy as np
from typing import List, Tuple
from app.models import DetectedObject, NavigationRequest

class PlanningService:
    """Lập kế hoạch đường đi và hành vi"""
    
    def __init__(self):
        self.waypoints = []
        self.current_path = []
    
    def calculate_route(self, nav_request: NavigationRequest) -> List[Tuple[float, float]]:
        """
        Tính toán tuyến đường từ điểm A đến B
        Trong thực tế sẽ dùng A*, Dijkstra, hoặc API như Google Maps
        """
        # Giả lập tạo waypoints
        start = (nav_request.start_lat, nav_request.start_lon)
        end = (nav_request.end_lat, nav_request.end_lon)
        
        # Tạo đường đi đơn giản (interpolation)
        num_points = 10
        waypoints = []
        for i in range(num_points + 1):
            t = i / num_points
            lat = start[0] + t * (end[0] - start[0])
            lon = start[1] + t * (end[1] - start[1])
            waypoints.append((lat, lon))
        
        self.waypoints = waypoints
        return waypoints
    
    def plan_local_path(
        self, 
        current_pos: Tuple[float, float],
        detected_objects: List[DetectedObject],
        target_waypoint: Tuple[float, float]
    ) -> List[Tuple[float, float]]:
        """
        Lập kế hoạch đường đi cục bộ, tránh chướng ngại vật
        """
        # Kiểm tra chướng ngại vật
        has_obstacle = any(obj.distance < 10.0 for obj in detected_objects)
        
        if has_obstacle:
            # Tạo đường tránh đơn giản
            offset_waypoint = (
                target_waypoint[0] + 0.0001,  # Lệch sang trái
                target_waypoint[1]
            )
            return [current_pos, offset_waypoint, target_waypoint]
        
        # Đường thẳng nếu không có chướng ngại vật
        return [current_pos, target_waypoint]
    
    def decide_behavior(
        self, 
        detected_objects: List[DetectedObject],
        current_speed: float
    ) -> str:
        """
        Quyết định hành vi: tiếp tục, giảm tốc, dừng, chuyển làn
        """
        # Kiểm tra đối tượng gần
        close_objects = [obj for obj in detected_objects if obj.distance < 15.0]
        
        if not close_objects:
            return "continue"
        
        # Kiểm tra xe phía trước
        cars_ahead = [obj for obj in close_objects if obj.object_type == "car"]
        if cars_ahead:
            min_distance = min(obj.distance for obj in cars_ahead)
            if min_distance < 5.0:
                return "emergency_brake"
            elif min_distance < 10.0:
                return "slow_down"
        
        # Kiểm tra người đi bộ
        pedestrians = [obj for obj in close_objects if obj.object_type == "pedestrian"]
        if pedestrians:
            return "stop"
        
        return "continue"

planning_service = PlanningService()
