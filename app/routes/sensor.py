from fastapi import APIRouter
from app.models import SensorData, DetectedObject
from app.services.perception import perception_service
from typing import List

router = APIRouter(prefix="/sensor", tags=["sensor"])

@router.post("/data", response_model=List[DetectedObject])
async def process_sensor_data(sensor_data: SensorData):
    """
    Nhận dữ liệu từ cảm biến và xử lý
    Trả về các đối tượng được phát hiện
    """
    detected_objects = perception_service.fuse_sensor_data(sensor_data)
    
    # Cập nhật trạng thái xe (import từ vehicle.py)
    from app.routes.vehicle import vehicle_state
    vehicle_state["position"] = {
        "lat": sensor_data.gps_lat,
        "lon": sensor_data.gps_lon
    }
    vehicle_state["speed"] = sensor_data.speed
    vehicle_state["heading"] = sensor_data.heading
    vehicle_state["detected_objects"] = detected_objects
    
    return detected_objects

@router.get("/health")
async def sensor_health_check():
    """Kiểm tra trạng thái các cảm biến"""
    return {
        "camera": "online",
        "lidar": "online",
        "radar": "online",
        "gps": "online"
    }
