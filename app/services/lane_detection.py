import cv2
import numpy as np
from typing import Tuple, Optional, Dict
from app.services.shadow_removal import shadow_remover
from app.services.kalman_filter import center_estimator

class AdvancedLaneDetector:
    """
    Hệ thống phát hiện làn đường nâng cao
    
    Tính năng:
    1. Shadow removal (loại bỏ bóng)
    2. Multi-method lane detection
    3. Kalman filter cho tâm di chuyển
    4. Robust fitting
    """
    
    def __init__(self):
        self.ym_per_pix = 30 / 720
        self.xm_per_pix = 3.7 / 700
        self.buffer_size = 15
        self.left_fits = []
        self.right_fits = []
        self.lane_detected = False
        self.shadow_remover = shadow_remover
        self.center_estimator = center_estimator
        
    def preprocess(self, img: np.ndarray) -> np.ndarray:
        """
        Tiền xử lý ảnh với shadow removal
        """
        # Bước 1: Loại bỏ bóng
        img_no_shadow = self.shadow_remover.remove_shadow_lab(img)
        
        # Bước 2: Chuyển sang HLS
        hls = cv2.cvtColor(img_no_shadow, cv2.COLOR_RGB2HLS)
        l_channel = hls[:,:,1]
        s_channel = hls[:,:,2]
        
        # Bước 3: CLAHE
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        l_norm = clahe.apply(l_channel)
        
        # Bước 4: Sobel X
        sobelx = cv2.Sobel(l_norm, cv2.CV_64F, 1, 0, ksize=3)
        abs_sobelx = np.absolute(sobelx)
        scaled_sobel = np.uint8(255 * abs_sobelx / np.max(abs_sobelx))
        
        # Bước 5: Kết hợp ngưỡng
        binary = np.zeros_like(s_channel)
        binary[((s_channel > 120) & (s_channel <= 255)) | 
               ((scaled_sobel > 35) & (scaled_sobel <= 255))] = 1
        
        return binary
    
    def get_perspective(self, img: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Biến đổi phối cảnh bird's eye view"""
        h, w = img.shape[:2]
        
        src = np.float32([
            [w * 0.05, h * 0.95],
            [w * 0.95, h * 0.95],
            [w * 0.43, h * 0.62],
            [w * 0.57, h * 0.62]
        ])
        
        dst = np.float32([
            [w * 0.2, h],
            [w * 0.8, h],
            [w * 0.2, 0],
            [w * 0.8, 0]
        ])
        
        M = cv2.getPerspectiveTransform(src, dst)
        Minv = cv2.getPerspectiveTransform(dst, src)
        
        return cv2.warpPerspective(img, M, (w, h)), Minv

    
    def find_lane_pixels(self, binary_warped: np.ndarray):
        """Tìm pixels của làn đường"""
        histogram = np.sum(binary_warped[binary_warped.shape[0]//2:,:], axis=0)
        mid = len(histogram)//2
        lx_base = np.argmax(histogram[:mid])
        rx_base = np.argmax(histogram[mid:]) + mid
        
        if np.max(histogram[:mid]) < 10 or np.max(histogram[mid:]) < 10:
            return None, None, None, None
        
        nwindows, win_h = 12, binary_warped.shape[0]//12
        nz = binary_warped.nonzero()
        nzy, nzx = np.array(nz[0]), np.array(nz[1])
        
        l_inds, r_inds, lc, rc = [], [], lx_base, rx_base
        margin = 100
        
        for w in range(nwindows):
            y_low = binary_warped.shape[0]-(w+1)*win_h
            y_high = binary_warped.shape[0]-w*win_h
            
            l_ids = ((nzy >= y_low) & (nzy < y_high) & 
                    (nzx >= lc-margin) & (nzx < lc+margin)).nonzero()[0]
            r_ids = ((nzy >= y_low) & (nzy < y_high) & 
                    (nzx >= rc-margin) & (nzx < rc+margin)).nonzero()[0]
            
            l_inds.append(l_ids)
            r_inds.append(r_ids)
            
            if len(l_ids) > 50:
                lc = int(np.mean(nzx[l_ids]))
            if len(r_ids) > 50:
                rc = int(np.mean(nzx[r_ids]))
        
        lx = nzx[np.concatenate(l_inds)]
        ly = nzy[np.concatenate(l_inds)]
        rx = nzx[np.concatenate(r_inds)]
        ry = nzy[np.concatenate(r_inds)]
        
        if len(lx) < 800 or len(rx) < 800:
            return None, None, None, None
        
        return lx, ly, rx, ry
    
    def detect_lanes(self, frame: np.ndarray) -> Dict:
        """
        Phát hiện làn đường với Kalman Filter
        Returns: dict với lane_detected, offset, distance_left, distance_right, filtered_offset
        """
        h, w = frame.shape[:2]
        
        try:
            binary = self.preprocess(frame)
            warped, Minv = self.get_perspective(binary)
            lx, ly, rx, ry = self.find_lane_pixels(warped)
            
            if lx is None:
                self.lane_detected = False
                return {
                    "lane_detected": False,
                    "offset": 0.0,
                    "filtered_offset": 0.0,
                    "distance_left": 0.0,
                    "distance_right": 0.0,
                    "confidence": 0.0,
                    "warning": "Không xác định được vạch kẻ"
                }
            
            self.lane_detected = True
            
            # Fit polynomial
            l_fit = np.polyfit(ly, lx, 2)
            r_fit = np.polyfit(ry, rx, 2)
            
            self.left_fits.append(l_fit)
            self.right_fits.append(r_fit)
            
            if len(self.left_fits) > self.buffer_size:
                self.left_fits.pop(0)
                self.right_fits.pop(0)
            
            l_fit = np.mean(self.left_fits, axis=0)
            r_fit = np.mean(self.right_fits, axis=0)
            
            # Tính toán metrics
            l_base = l_fit[0]*h**2 + l_fit[1]*h + l_fit[2]
            r_base = r_fit[0]*h**2 + r_fit[1]*h + r_fit[2]
            
            center_x = (l_base + r_base) / 2
            offset = (w/2 - center_x) * self.xm_per_pix
            dist_l = abs(w/2 - l_base) * self.xm_per_pix
            dist_r = abs(w/2 - r_base) * self.xm_per_pix
            
            # Sử dụng Kalman Filter để ước lượng chính xác hơn
            estimation = self.center_estimator.estimate(
                measured_offset=offset,
                measured_center=(center_x, h)
            )
            
            warning = None
            if abs(estimation['filtered_offset']) > 0.5:
                side = "trái" if estimation['filtered_offset'] < 0 else "phải"
                warning = f"Cảnh báo: Chệch làn đường sang {side}"
            
            return {
                "lane_detected": True,
                "offset": float(offset),
                "filtered_offset": estimation['filtered_offset'],
                "distance_left": float(dist_l),
                "distance_right": float(dist_r),
                "confidence": estimation['confidence'],
                "velocity": estimation['velocity'],
                "warning": warning
            }
            
        except Exception as e:
            self.lane_detected = False
            return {
                "lane_detected": False,
                "offset": 0.0,
                "filtered_offset": 0.0,
                "distance_left": 0.0,
                "distance_right": 0.0,
                "confidence": 0.0,
                "warning": f"Lỗi phân tích: {str(e)}"
            }

lane_detector = AdvancedLaneDetector()
