from fastapi import APIRouter
from app.models import NavigationRequest, VehicleCommand
from app.services.planning import planning_service
from app.services.control import control_service
from typing import List, Tuple

router = APIRouter(prefix="/navigation", tags=["navigation"])

@router.post("/route")
async def set_route(nav_request: NavigationRequest):
    """Đặt tuyến đường từ A đến B"""
    waypoints = planning_service.calculate_route(nav_request)
    
    return {
        "message": "Đã tính toán tuyến đường",
        "waypoints": waypoints,
        "distance_km": len(waypoints) * 0.5  # Giả lập
    }

@router.get("/waypoints")
async def get_waypoints() -> List[Tuple[float, float]]:
    """Lấy danh sách waypoints hiện tại"""
    return planning_service.waypoints

@router.post("/drive")
async def autonomous_drive():
    """
    Thực hiện lái tự động theo tuyến đường đã đặt
    Trả về lệnh điều khiển tiếp theo
    """
    from app.routes.vehicle import vehicle_state
    
    if not planning_service.waypoints:
        return {"error": "Chưa có tuyến đường. Vui lòng đặt tuyến đường trước."}
    
    # Lấy waypoint tiếp theo
    current_pos = (
        vehicle_state["position"]["lat"],
        vehicle_state["position"]["lon"]
    )
    target_waypoint = planning_service.waypoints[0]
    
    # Lập kế hoạch cục bộ
    local_path = planning_service.plan_local_path(
        current_pos,
        vehicle_state["detected_objects"],
        target_waypoint
    )
    
    # Quyết định hành vi
    behavior = planning_service.decide_behavior(
        vehicle_state["detected_objects"],
        vehicle_state["speed"]
    )
    
    # Tính toán heading đến waypoint
    target_heading = 45.0  # Giả lập
    
    # Tạo lệnh điều khiển
    command = control_service.generate_command(
        current_heading=vehicle_state["heading"],
        target_heading=target_heading,
        current_speed=vehicle_state["speed"],
        target_speed=50.0,  # km/h
        behavior=behavior
    )
    
    return {
        "behavior": behavior,
        "command": command.dict(),
        "local_path": local_path
    }
