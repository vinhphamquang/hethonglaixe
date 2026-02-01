from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class VehicleStatus(str, Enum):
    IDLE = "idle"
    MANUAL = "manual"
    AUTONOMOUS = "autonomous"
    EMERGENCY_STOP = "emergency_stop"

class SensorData(BaseModel):
    timestamp: float
    camera_frame: Optional[str] = None  # Base64 encoded
    lidar_points: Optional[List[List[float]]] = None
    radar_objects: Optional[List[dict]] = None
    gps_lat: float
    gps_lon: float
    speed: float
    heading: float

class DetectedObject(BaseModel):
    object_type: str  # car, pedestrian, traffic_light, etc.
    confidence: float
    bbox: List[float]  # [x, y, width, height]
    distance: float

class VehicleCommand(BaseModel):
    steering_angle: float  # -1.0 to 1.0
    throttle: float  # 0.0 to 1.0
    brake: float  # 0.0 to 1.0

class NavigationRequest(BaseModel):
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float

class VehicleState(BaseModel):
    status: VehicleStatus
    position: dict
    speed: float
    heading: float
    detected_objects: List[DetectedObject]
