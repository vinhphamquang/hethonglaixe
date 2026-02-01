from fastapi import APIRouter, UploadFile, File
from app.services.lane_detection import lane_detector
import cv2
import numpy as np
from typing import Dict

router = APIRouter(prefix="/lane", tags=["lane-detection"])

@router.post("/detect", response_model=Dict)
async def detect_lane(file: UploadFile = File(...)):
    """
    Upload ảnh để phát hiện làn đường
    Trả về thông tin làn đường
    """
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    result = lane_detector.detect_lanes(img_rgb)
    
    return result

@router.get("/status")
async def get_lane_status():
    """Lấy trạng thái phát hiện làn đường"""
    return {
        "lane_detected": lane_detector.lane_detected,
        "buffer_size": len(lane_detector.left_fits)
    }
