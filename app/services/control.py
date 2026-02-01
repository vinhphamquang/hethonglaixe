import numpy as np
from typing import Tuple
from app.models import VehicleCommand
from app.utils.config import config

class ControlService:
    """Điều khiển xe dựa trên kế hoạch"""
    
    def __init__(self):
        # PID controller parameters
        self.kp = config.PID_KP
        self.ki = config.PID_KI
        self.kd = config.PID_KD
        
        self.prev_error = 0.0
        self.integral = 0.0
    
    def calculate_steering(
        self, 
        current_heading: float,
        target_heading: float
    ) -> float:
        """
        Tính góc lái sử dụng PID controller
        """
        error = target_heading - current_heading
        
        # Normalize error to [-180, 180]
        while error > 180:
            error -= 360
        while error < -180:
            error += 360
        
        # PID calculation
        self.integral += error
        derivative = error - self.prev_error
        
        output = (self.kp * error + 
                 self.ki * self.integral + 
                 self.kd * derivative)
        
        self.prev_error = error
        
        # Normalize to [-1, 1]
        steering = np.clip(output / config.MAX_STEERING_ANGLE, -1.0, 1.0)
        return steering
    
    def calculate_speed_control(
        self,
        current_speed: float,
        target_speed: float,
        behavior: str
    ) -> Tuple[float, float]:
        """
        Tính throttle và brake
        Returns: (throttle, brake)
        """
        if behavior == "emergency_brake":
            return 0.0, 1.0
        
        if behavior == "stop":
            return 0.0, 0.8
        
        speed_error = target_speed - current_speed
        
        if behavior == "slow_down":
            target_speed *= 0.5
            speed_error = target_speed - current_speed
        
        if speed_error > 0:
            # Tăng tốc
            throttle = np.clip(speed_error / 20.0, 0.0, 1.0)
            brake = 0.0
        else:
            # Giảm tốc
            throttle = 0.0
            brake = np.clip(-speed_error / 20.0, 0.0, 1.0)
        
        return throttle, brake
    
    def generate_command(
        self,
        current_heading: float,
        target_heading: float,
        current_speed: float,
        target_speed: float,
        behavior: str
    ) -> VehicleCommand:
        """Tạo lệnh điều khiển hoàn chỉnh"""
        
        steering = self.calculate_steering(current_heading, target_heading)
        throttle, brake = self.calculate_speed_control(
            current_speed, target_speed, behavior
        )
        
        return VehicleCommand(
            steering_angle=steering,
            throttle=throttle,
            brake=brake
        )

control_service = ControlService()
