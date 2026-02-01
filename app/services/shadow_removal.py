import cv2
import numpy as np
from typing import Tuple

class ShadowRemoval:
    """
    Kỹ thuật loại bỏ bóng trong hệ thống lái xe tự động
    
    Phương pháp:
    1. LAB color space conversion
    2. Shadow detection using illumination invariant
    3. Shadow removal and correction
    """
    
    def __init__(self):
        self.shadow_threshold = 80
        
    def remove_shadow_lab(self, img: np.ndarray) -> np.ndarray:
        """
        Loại bỏ bóng sử dụng LAB color space
        LAB tách biệt luminance (L) và chrominance (A, B)
        """
        # Chuyển sang LAB
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        
        # CLAHE trên L channel để cân bằng ánh sáng
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        l_corrected = clahe.apply(l)
        
        # Merge lại
        lab_corrected = cv2.merge([l_corrected, a, b])
        result = cv2.cvtColor(lab_corrected, cv2.COLOR_LAB2RGB)
        
        return result
    
    def detect_shadow_mask(self, img: np.ndarray) -> np.ndarray:
        """
        Phát hiện vùng bóng sử dụng HSV
        Bóng thường có V (Value) thấp và S (Saturation) thấp
        """
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        
        # Bóng có V thấp
        shadow_mask = cv2.threshold(v, self.shadow_threshold, 255, cv2.THRESH_BINARY_INV)[1]
        
        # Morphology để làm mịn
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        shadow_mask = cv2.morphologyEx(shadow_mask, cv2.MORPH_CLOSE, kernel)
        shadow_mask = cv2.morphologyEx(shadow_mask, cv2.MORPH_OPEN, kernel)
        
        return shadow_mask
    
    def remove_shadow_advanced(self, img: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Loại bỏ bóng nâng cao với shadow detection và correction
        Returns: (corrected_image, shadow_mask)
        """
        # Detect shadow
        shadow_mask = self.detect_shadow_mask(img)
        
        # Chuyển sang LAB
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        
        # Tính mean của vùng không bóng và vùng bóng
        non_shadow_mean = np.mean(l[shadow_mask == 0])
        shadow_mean = np.mean(l[shadow_mask == 255])
        
        if shadow_mean > 0:
            # Tính ratio để điều chỉnh
            ratio = non_shadow_mean / shadow_mean
            
            # Điều chỉnh L channel ở vùng bóng
            l_corrected = l.copy().astype(float)
            l_corrected[shadow_mask == 255] *= ratio
            l_corrected = np.clip(l_corrected, 0, 255).astype(np.uint8)
            
            # Merge lại
            lab_corrected = cv2.merge([l_corrected, a, b])
            result = cv2.cvtColor(lab_corrected, cv2.COLOR_LAB2RGB)
        else:
            result = img
        
        return result, shadow_mask
    
    def illumination_invariant(self, img: np.ndarray) -> np.ndarray:
        """
        Tạo ảnh bất biến với ánh sáng (Illumination Invariant)
        Sử dụng log-chromaticity space
        """
        # Chuyển sang float và tránh log(0)
        img_float = img.astype(float) + 1e-6
        
        # Log chromaticity
        log_img = np.log(img_float)
        
        # Tính geometric mean
        geo_mean = np.exp(np.mean(log_img, axis=2, keepdims=True))
        
        # Normalize
        invariant = log_img - np.log(geo_mean)
        
        # Scale về [0, 255]
        invariant = ((invariant - invariant.min()) / 
                    (invariant.max() - invariant.min()) * 255)
        
        return invariant.astype(np.uint8)

shadow_remover = ShadowRemoval()
