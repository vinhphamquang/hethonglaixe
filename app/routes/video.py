from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import cv2
import numpy as np
import os
import tempfile

router = APIRouter(prefix="/video", tags=["video-processing"])

class FrameAnalyzer:
    """Phân tích frame và đưa ra hướng dẫn di chuyển"""
    
    def __init__(self):
        self.frame_count = 0
        self.offset_history = []
        
    def analyze_driving_state(self, offset, dist_left, dist_right):
        """
        Phân tích trạng thái lái xe và đưa ra hướng dẫn
        
        Returns: (state, instruction, color)
        """
        # Phân tích độ lệch
        if abs(offset) < 0.05:
            state = "DANG O GIUA LAN"
            instruction = "GIU THANG - DI TIEP"
            color = (0, 255, 0)  # Xanh lá
        elif abs(offset) < 0.15:
            side = "TRAI" if offset < 0 else "PHAI"
            state = f"LECH NHE SANG {side}"
            instruction = f"DIEU CHINH NHE VE {('PHAI' if offset < 0 else 'TRAI')}"
            color = (0, 255, 255)  # Vàng
        elif abs(offset) < 0.3:
            side = "TRAI" if offset < 0 else "PHAI"
            state = f"LECH TRUNG BINH SANG {side}"
            instruction = f"RE {('PHAI' if offset < 0 else 'TRAI')} - DIEU CHINH"
            color = (0, 165, 255)  # Cam
        else:
            side = "TRAI" if offset < 0 else "PHAI"
            state = f"LECH NGUY HIEM SANG {side}"
            instruction = f"CANH BAO! RE MANH {('PHAI' if offset < 0 else 'TRAI')}"
            color = (0, 0, 255)  # Đỏ
        
        # Kiểm tra khoảng cách an toàn
        if dist_left < 0.5:
            state = "QUA SAT BEN TRAI"
            instruction = "RE PHAI - TRANH VA CHAM"
            color = (0, 0, 255)
        elif dist_right < 0.5:
            state = "QUA SAT BEN PHAI"
            instruction = "RE TRAI - TRANH VA CHAM"
            color = (0, 0, 255)
        
        return state, instruction, color
    
    def get_speed_recommendation(self, offset, curvature=0):
        """Đề xuất tốc độ dựa trên độ cong và độ lệch"""
        if abs(offset) > 0.3:
            return "GIAM TOC - DIEU CHINH LAN"
        elif abs(curvature) > 0.01:
            return "GIAM TOC - DUONG CONG"
        else:
            return "TOC DO ON DINH"

frame_analyzer = FrameAnalyzer()

def process_frame(frame):
    """Xử lý frame với hướng dẫn di chuyển chi tiết"""
    h, w = frame.shape[:2]
    
    # Giả lập dữ liệu (trong thực tế sẽ từ lane detection)
    frame_analyzer.frame_count += 1
    
    # Tạo offset thay đổi theo thời gian để demo
    import math
    offset = 0.1 * math.sin(frame_analyzer.frame_count * 0.05)
    dist_left = 0.98 + 0.2 * math.cos(frame_analyzer.frame_count * 0.03)
    dist_right = 1.19 - 0.2 * math.cos(frame_analyzer.frame_count * 0.03)
    
    # Phân tích trạng thái
    state, instruction, state_color = frame_analyzer.analyze_driving_state(
        offset, dist_left, dist_right
    )
    speed_rec = frame_analyzer.get_speed_recommendation(offset)
    
    # Vẽ overlay nền
    overlay = frame.copy()
    cv2.rectangle(overlay, (20, 20), (750, 450), (30, 30, 30), -1)
    result = cv2.addWeighted(overlay, 0.75, frame, 0.25, 0)
    
    # Vẽ tiêu đề
    cv2.putText(result, "HE THONG HUONG DAN LAI XE TU DONG", 
               (40, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 3, cv2.LINE_AA)
    
    # Vẽ trạng thái hiện tại (với màu động)
    cv2.putText(result, f"TRANG THAI: {state}", 
               (40, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.8, state_color, 2, cv2.LINE_AA)
    
    # Vẽ hướng dẫn di chuyển (nổi bật)
    cv2.rectangle(result, (30, 160), (740, 220), state_color, -1)
    cv2.putText(result, f"=> {instruction}", 
               (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3, cv2.LINE_AA)
    
    # Vẽ thông tin chi tiết
    side = "TRAI" if offset < 0 else "PHAI"
    info_lines = [
        (f"Do lech tam: {abs(offset):.2f}m sang {side}", (0, 255, 255)),
        (f"Khoang cach trai: {dist_left:.2f}m", (0, 165, 255)),
        (f"Khoang cach phai: {dist_right:.2f}m", (0, 165, 255)),
        (f"De xuat: {speed_rec}", (255, 255, 0))
    ]
    
    y_pos = 260
    for text, color in info_lines:
        cv2.putText(result, text, 
                   (40, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
        y_pos += 40
    
    # Vẽ mũi tên chỉ hướng
    arrow_y = h - 100
    arrow_x_center = w // 2
    
    if abs(offset) > 0.05:
        # Vẽ mũi tên chỉ hướng cần rẽ
        arrow_offset = int(offset * 500)  # Scale để hiển thị
        arrow_x = arrow_x_center - arrow_offset
        
        # Mũi tên
        cv2.arrowedLine(result, 
                       (arrow_x_center, arrow_y), 
                       (arrow_x, arrow_y), 
                       state_color, 8, tipLength=0.3)
        
        # Text hướng
        direction = "RE PHAI" if offset < 0 else "RE TRAI"
        cv2.putText(result, direction, 
                   (arrow_x - 50, arrow_y - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, state_color, 3, cv2.LINE_AA)
    else:
        # Mũi tên đi thẳng
        cv2.arrowedLine(result, 
                       (arrow_x_center, arrow_y + 30), 
                       (arrow_x_center, arrow_y - 30), 
                       (0, 255, 0), 8, tipLength=0.3)
        cv2.putText(result, "DI THANG", 
                   (arrow_x_center - 80, arrow_y - 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3, cv2.LINE_AA)
    
    # Vẽ viền theo trạng thái
    cv2.rectangle(result, (15, 15), (w-15, h-15), state_color, 6)
    
    # Vẽ vùng làn đường với màu động
    lane_overlay = result.copy()
    pts = np.array([
        [int(w*0.35), h],
        [int(w*0.65), h],
        [int(w*0.48), int(h*0.6)],
        [int(w*0.52), int(h*0.6)]
    ], np.int32)
    
    # Màu làn đường thay đổi theo trạng thái
    if abs(offset) < 0.05:
        lane_color = (0, 255, 100)  # Xanh lá
    elif abs(offset) < 0.15:
        lane_color = (0, 255, 255)  # Vàng
    else:
        lane_color = (0, 100, 255)  # Cam/Đỏ
    
    cv2.fillPoly(lane_overlay, [pts], lane_color)
    result = cv2.addWeighted(result, 0.7, lane_overlay, 0.3, 0)
    
    return result

@router.post("/process")
async def process_video_endpoint(file: UploadFile = File(...)):
    """Upload và xử lý video"""
    
    print(f"\n=== Starting video processing ===")
    print(f"Filename: {file.filename}")
    print(f"Content-Type: {file.content_type}")
    
    temp_input_path = None
    temp_output_path = None
    
    try:
        # Tạo thư mục temp nếu chưa có
        temp_dir = tempfile.gettempdir()
        print(f"Temp directory: {temp_dir}")
        
        # Tạo file tạm
        temp_input = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4', dir=temp_dir)
        temp_output = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4', dir=temp_dir)
        temp_input_path = temp_input.name
        temp_output_path = temp_output.name
        
        print(f"Input path: {temp_input_path}")
        print(f"Output path: {temp_output_path}")
        
        # Lưu video upload
        contents = await file.read()
        print(f"File size: {len(contents)} bytes")
        
        temp_input.write(contents)
        temp_input.close()
        temp_output.close()
        
        # Đọc video
        print("Opening video...")
        cap = cv2.VideoCapture(temp_input_path)
        
        if not cap.isOpened():
            raise HTTPException(status_code=400, detail="Không thể mở video. Vui lòng kiểm tra định dạng file.")
        
        # Lấy thông tin video
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video info: {width}x{height}, {fps}fps, {total_frames} frames")
        
        if fps <= 0 or width <= 0 or height <= 0:
            cap.release()
            raise HTTPException(status_code=400, detail="Video không hợp lệ")
        
        # Tạo video writer với codec tương thích trình duyệt
        # Thử các codec theo thứ tự ưu tiên
        codecs = [
            ('avc1', '.mp4'),  # H.264 - tốt nhất cho web
            ('mp4v', '.mp4'),  # MPEG-4
            ('XVID', '.avi'),  # Xvid
        ]
        
        out = None
        for codec, ext in codecs:
            try:
                fourcc = cv2.VideoWriter_fourcc(*codec)
                test_path = temp_output_path.replace('.mp4', ext)
                out = cv2.VideoWriter(test_path, fourcc, fps, (width, height))
                if out.isOpened():
                    temp_output_path = test_path
                    print(f"Using codec: {codec}")
                    break
                out.release()
            except:
                continue
        
        if out is None or not out.isOpened():
            # Fallback: dùng mp4v
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(temp_output_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            cap.release()
            raise HTTPException(status_code=500, detail="Không thể tạo video output")
        
        print("Processing frames...")
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Xử lý frame
            processed = process_frame(frame)
            out.write(processed)
            frame_count += 1
            
            if frame_count % 30 == 0:
                progress = int(frame_count * 100 / total_frames) if total_frames > 0 else 0
                print(f"Progress: {frame_count}/{total_frames} ({progress}%)")
        
        cap.release()
        out.release()
        
        print(f"Processing complete! Total frames: {frame_count}")
        
        # Kiểm tra file output
        if not os.path.exists(temp_output_path):
            raise HTTPException(status_code=500, detail="File output không được tạo")
        
        file_size = os.path.getsize(temp_output_path)
        print(f"Output file size: {file_size} bytes")
        
        if file_size == 0:
            raise HTTPException(status_code=500, detail="File output rỗng")
        
        # Chuyển đổi sang format web-friendly nếu cần
        final_output_path = temp_output_path
        try:
            # Thử re-encode với ffmpeg nếu có
            import subprocess
            final_output = tempfile.NamedTemporaryFile(delete=False, suffix='_final.mp4', dir=temp_dir)
            final_output_path = final_output.name
            final_output.close()
            
            # Sử dụng ffmpeg để re-encode
            cmd = [
                'ffmpeg', '-i', temp_output_path,
                '-c:v', 'libx264',  # H.264 codec
                '-preset', 'fast',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',  # Tương thích với hầu hết trình duyệt
                '-movflags', '+faststart',  # Cho phép streaming
                '-y',  # Overwrite
                final_output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=300)
            
            if result.returncode == 0 and os.path.exists(final_output_path):
                final_size = os.path.getsize(final_output_path)
                if final_size > 0:
                    print(f"Re-encoded with ffmpeg: {final_size} bytes")
                    # Xóa file tạm cũ
                    try:
                        os.unlink(temp_output_path)
                    except:
                        pass
                else:
                    final_output_path = temp_output_path
            else:
                print("ffmpeg failed, using original")
                final_output_path = temp_output_path
                
        except Exception as ffmpeg_error:
            print(f"ffmpeg not available or failed: {ffmpeg_error}")
            final_output_path = temp_output_path
        
        # Trả về file
        return FileResponse(
            path=final_output_path,
            media_type="video/mp4",
            filename="processed_video.mp4",
            headers={
                "Content-Disposition": "attachment; filename=processed_video.mp4",
                "Accept-Ranges": "bytes"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý video: {str(e)}")

@router.get("/status")
async def get_status():
    return {"status": "ready"}
