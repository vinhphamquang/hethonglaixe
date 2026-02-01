from fastapi import APIRouter, HTTPException
from app.models import VehicleState, VehicleStatus, VehicleCommand
from typing import Dict

router = APIRouter(prefix="/vehicle", tags=["vehicle"])

# Trạng thái xe (trong thực tế sẽ lưu trong database)
vehicle_state = {
    "status": VehicleStatus.IDLE,
    "position": {"lat": 21.0285, "lon": 105.8542},  # Hà Nội
    "speed": 0.0,
    "heading": 0.0,
    "detected_objects": []
}

@router.get("/status", response_model=Dict)
async def get_vehicle_status():
    """Lấy trạng thái hiện tại của xe"""
    return vehicle_state

@router.post("/mode/{mode}")
async def set_vehicle_mode(mode: VehicleStatus):
    """Chuyển chế độ lái: manual, autonomous, emergency_stop"""
    vehicle_state["status"] = mode
    return {"message": f"Chế độ đã chuyển sang {mode}", "status": mode}

@router.post("/command")
async def send_vehicle_command(command: VehicleCommand):
    """Gửi lệnh điều khiển trực tiếp đến xe"""
    if vehicle_state["status"] == VehicleStatus.AUTONOMOUS:
        raise HTTPException(
            status_code=400, 
            detail="Không thể điều khiển thủ công khi đang ở chế độ tự động"
        )
    
    return {
        "message": "Lệnh đã được gửi",
        "command": command.dict()
    }

@router.post("/emergency-stop")
async def emergency_stop():
    """Dừng khẩn cấp"""
    vehicle_state["status"] = VehicleStatus.EMERGENCY_STOP
    vehicle_state["speed"] = 0.0
    return {"message": "Đã kích hoạt dừng khẩn cấp"}
