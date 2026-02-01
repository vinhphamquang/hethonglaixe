from fastapi import APIRouter, UploadFile, File
import cv2
import numpy as np
from app.services.shadow_removal import shadow_remover
from app.services.object_detection import object_detector
from app.services.lane_detection import lane_detector

router = APIRouter(prefix="/advanced", tags=["advanced-detection"])

@router.post("/shadow-removal")
async def remove_shadow(file: UploadFile = File(...)):
    """Loại bỏ bóng từ ảnh"""
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Remove shadow
    result, shadow_mask = shadow_remover.remove_shadow_advanced(img_rgb)
    
    return {
        "success": True,
        "shadow_detected": bool(np.any(shadow_mask > 0)),
        "shadow_percentage": float(np.sum(shadow_mask > 0) / shadow_mask.size * 100)
    }

@router.post("/object-detection")
async def detect_objects(file: UploadFile = File(...)):
    """Phát hiện vật thể trong ảnh"""
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Detect objects
    objects = object_detector.detect_objects_simple(img_rgb)
    
    return {
        "success": True,
        "num_objects": len(objects),
        "objects": objects
    }

@router.post("/full-analysis")
async def full_analysis(file: UploadFile = File(...)):
    """
    Phân tích đầy đủ:
    1. Shadow removal
    2. Lane detection với Kalman filter
    3. Object detection
    """
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # 1. Shadow removal
    img_no_shadow, shadow_mask = shadow_remover.remove_shadow_advanced(img_rgb)
    
    # 2. Lane detection
    lane_info = lane_detector.detect_lanes(img_no_shadow)
    
    # 3. Object detection
    objects = object_detector.detect_objects_simple(img_no_shadow)
    
    return {
        "success": True,
        "shadow_removal": {
            "shadow_detected": bool(np.any(shadow_mask > 0)),
            "shadow_percentage": float(np.sum(shadow_mask > 0) / shadow_mask.size * 100)
        },
        "lane_detection": lane_info,
        "object_detection": {
            "num_objects": len(objects),
            "objects": objects
        }
    }

@router.get("/capabilities")
async def get_capabilities():
    """Liệt kê các khả năng của hệ thống"""
    return {
        "lane_detection": {
            "methods": [
                "HLS color space",
                "CLAHE normalization",
                "Sobel edge detection",
                "Perspective transform",
                "Sliding window",
                "Polynomial fitting",
                "Shadow removal",
                "Kalman filter"
            ],
            "features": [
                "Xác định vị trí vạch kẻ",
                "Loại bỏ bóng",
                "Ước lượng tâm di chuyển chính xác",
                "Temporal smoothing"
            ]
        },
        "object_detection": {
            "methods": [
                "Background subtraction",
                "HOG + SVM",
                "Contour detection",
                "Distance estimation"
            ],
            "features": [
                "Xác định vị trí vật thể",
                "Phân loại vật thể",
                "Ước lượng khoảng cách",
                "Object tracking"
            ]
        },
        "shadow_removal": {
            "methods": [
                "LAB color space",
                "HSV shadow detection",
                "Illumination correction",
                "Morphological operations"
            ]
        },
        "center_estimation": {
            "methods": [
                "Kalman Filter",
                "Velocity estimation",
                "Confidence calculation"
            ]
        }
    }
