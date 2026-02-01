import os

class Config:
    # Server settings
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # Vehicle parameters
    MAX_SPEED = 120.0  # km/h
    MAX_STEERING_ANGLE = 45.0  # degrees
    SAFE_DISTANCE = 10.0  # meters
    
    # Perception settings
    OBJECT_DETECTION_THRESHOLD = 0.5
    LANE_DETECTION_ENABLED = True
    
    # Control settings
    PID_KP = 0.5
    PID_KI = 0.1
    PID_KD = 0.2

config = Config()
