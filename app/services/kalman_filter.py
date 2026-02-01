import numpy as np
from typing import Tuple

class KalmanFilter:
    """
    Kalman Filter để tăng độ chính xác ước lượng tâm di chuyển
    
    State vector: [x, y, vx, vy]
    - x, y: vị trí tâm xe
    - vx, vy: vận tốc
    """
    
    def __init__(self):
        # State: [x, y, vx, vy]
        self.state = np.zeros((4, 1))
        
        # State transition matrix (constant velocity model)
        dt = 0.1  # time step
        self.F = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])
        
        # Measurement matrix (chỉ đo x, y)
        self.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ])
        
        # Process noise covariance
        self.Q = np.eye(4) * 0.1
        
        # Measurement noise covariance
        self.R = np.eye(2) * 1.0
        
        # Error covariance
        self.P = np.eye(4) * 1.0
        
        self.initialized = False
    
    def predict(self) -> np.ndarray:
        """
        Prediction step
        Dự đoán trạng thái tiếp theo
        """
        # Predict state
        self.state = self.F @ self.state
        
        # Predict error covariance
        self.P = self.F @ self.P @ self.F.T + self.Q
        
        return self.state
    
    def update(self, measurement: np.ndarray) -> np.ndarray:
        """
        Update step
        Cập nhật với measurement mới
        
        Args:
            measurement: [x, y] vị trí đo được
        """
        if not self.initialized:
            # Initialize state with first measurement
            self.state[0:2] = measurement.reshape(2, 1)
            self.initialized = True
            return self.state
        
        # Measurement residual
        y = measurement.reshape(2, 1) - self.H @ self.state
        
        # Residual covariance
        S = self.H @ self.P @ self.H.T + self.R
        
        # Kalman gain
        K = self.P @ self.H.T @ np.linalg.inv(S)
        
        # Update state
        self.state = self.state + K @ y
        
        # Update error covariance
        I = np.eye(4)
        self.P = (I - K @ self.H) @ self.P
        
        return self.state
    
    def get_position(self) -> Tuple[float, float]:
        """Lấy vị trí hiện tại (x, y)"""
        return float(self.state[0]), float(self.state[1])
    
    def get_velocity(self) -> Tuple[float, float]:
        """Lấy vận tốc hiện tại (vx, vy)"""
        return float(self.state[2]), float(self.state[3])
    
    def reset(self):
        """Reset filter"""
        self.state = np.zeros((4, 1))
        self.P = np.eye(4) * 1.0
        self.initialized = False

class CenterEstimator:
    """
    Ước lượng tâm di chuyển của xe với Kalman Filter
    """
    
    def __init__(self):
        self.kalman = KalmanFilter()
        self.history = []
        self.max_history = 30
    
    def estimate(self, measured_offset: float, measured_center: Tuple[float, float]) -> dict:
        """
        Ước lượng tâm di chuyển
        
        Args:
            measured_offset: Độ lệch đo được (m)
            measured_center: Tâm đo được (x, y) pixels
        
        Returns:
            dict với filtered_offset, filtered_center, confidence
        """
        # Predict
        self.kalman.predict()
        
        # Update với measurement
        measurement = np.array([measured_center[0], measured_center[1]])
        self.kalman.update(measurement)
        
        # Lấy kết quả filtered
        filtered_x, filtered_y = self.kalman.get_position()
        filtered_vx, filtered_vy = self.kalman.get_velocity()
        
        # Tính filtered offset (giả sử center của frame là 0)
        filtered_offset = filtered_x * 3.7 / 700  # Convert pixel to meter
        
        # Lưu history
        self.history.append({
            'offset': filtered_offset,
            'center': (filtered_x, filtered_y),
            'velocity': (filtered_vx, filtered_vy)
        })
        
        if len(self.history) > self.max_history:
            self.history.pop(0)
        
        # Tính confidence dựa trên variance
        if len(self.history) > 5:
            recent_offsets = [h['offset'] for h in self.history[-5:]]
            variance = np.var(recent_offsets)
            confidence = 1.0 / (1.0 + variance)  # Cao khi variance thấp
        else:
            confidence = 0.5
        
        return {
            'filtered_offset': float(filtered_offset),
            'filtered_center': (float(filtered_x), float(filtered_y)),
            'velocity': (float(filtered_vx), float(filtered_vy)),
            'confidence': float(confidence),
            'raw_offset': measured_offset,
            'raw_center': measured_center
        }
    
    def reset(self):
        """Reset estimator"""
        self.kalman.reset()
        self.history = []

center_estimator = CenterEstimator()
