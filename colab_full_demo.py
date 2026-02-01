# ==========================================
# HỆ THỐNG PHÁT HIỆN LÀN ĐƯỜNG - ADAS
# Chạy trên Google Colab
# ==========================================

# BƯỚC 1: CÀI ĐẶT
import cv2
import numpy as np
from moviepy.editor import VideoFileClip, vfx
from google.colab.patches import cv2_imshow
from IPython.display import HTML
from base64 import b64encode
from google.colab import files
from PIL import Image, ImageDraw, ImageFont

# BƯỚC 2: LỚP XỬ LÝ LÀN ĐƯỜNG
class AdvancedVietnameseLaneDetector:
    def __init__(self):
        self.ym_per_pix = 30 / 720
        self.xm_per_pix = 3.7 / 700
        self.buffer_size = 15
        self.left_fits = []
        self.right_fits = []
        self.font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        self.lane_detected = False
    
    def draw_text_vietnamese(self, img, text, position, font_size, color):
        img_pil = Image.fromarray(img)
        draw = ImageDraw.Draw(img_pil)
        font = ImageFont.truetype(self.font_path, font_size)
        draw.text(position, text, font=font, fill=color)
        return np.array(img_pil)
    
    def preprocess(self, img):
        hls = cv2.cvtColor(img, cv2.COLOR_RGB2HLS)
        l_channel = hls[:,:,1]
        s_channel = hls[:,:,2]
        
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        l_norm = clahe.apply(l_channel)
        
        sobelx = cv2.Sobel(l_norm, cv2.CV_64F, 1, 0, ksize=3)
        abs_sobelx = np.absolute(sobelx)
        scaled_sobel = np.uint8(255 * abs_sobelx / np.max(abs_sobelx))
        
        binary = np.zeros_like(s_channel)
        binary[((s_channel > 120) & (s_channel <= 255)) | 
               ((scaled_sobel > 35) & (scaled_sobel <= 255))] = 1
        
        return binary
    
    def get_perspective(self, img):
        h, w = img.shape[:2]
        src = np.float32([[w * 0.05, h * 0.95], [w * 0.95, h * 0.95],
                         [w * 0.43, h * 0.62], [w * 0.57, h * 0.62]])
        dst = np.float32([[w * 0.2, h], [w * 0.8, h], 
                         [w * 0.2, 0], [w * 0.8, 0]])
        M = cv2.getPerspectiveTransform(src, dst)
        Minv = cv2.getPerspectiveTransform(dst, src)
        return cv2.warpPerspective(img, M, (w, h)), Minv

    
    def find_lane_pixels(self, binary_warped):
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
            if len(l_ids) > 50: lc = int(np.mean(nzx[l_ids]))
            if len(r_ids) > 50: rc = int(np.mean(nzx[r_ids]))
        
        lx = nzx[np.concatenate(l_inds)]
        ly = nzy[np.concatenate(l_inds)]
        rx = nzx[np.concatenate(r_inds)]
        ry = nzy[np.concatenate(r_inds)]
        
        if len(lx) < 800 or len(rx) < 800:
            return None, None, None, None
        
        return lx, ly, rx, ry
    
    def process_frame(self, frame):
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (20, 20), (620, 260), (30, 30, 30), -1)
        result = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        result = self.draw_text_vietnamese(result, "HỆ THỐNG PHÂN TÍCH GIAO THÔNG", 
                                          (40, 30), 22, (255, 255, 0))
        
        try:
            binary = self.preprocess(frame)
            warped, Minv = self.get_perspective(binary)
            lx, ly, rx, ry = self.find_lane_pixels(warped)
            
            if lx is None:
                self.lane_detected = False
                result = self.draw_text_vietnamese(result, 
                    "TRẠNG THÁI: KHÔNG XÁC ĐỊNH VẠCH KẺ", (40, 80), 20, (0, 0, 255))
                cv2.rectangle(result, (w//2-350, h//2-60), 
                            (w//2+350, h//2+60), (0, 0, 255), -1)
                result = self.draw_text_vietnamese(result, 
                    "CẢNH BÁO: MẤT DẤU VẠCH KẺ ĐƯỜNG!", 
                    (w//2-320, h//2-25), 30, (255, 255, 255))
                return result
            
            self.lane_detected = True
            l_fit = np.polyfit(ly, lx, 2)
            r_fit = np.polyfit(ry, rx, 2)
            self.left_fits.append(l_fit)
            self.right_fits.append(r_fit)
            
            if len(self.left_fits) > self.buffer_size:
                self.left_fits.pop(0)
                self.right_fits.pop(0)
            
            l_fit = np.mean(self.left_fits, axis=0)
            r_fit = np.mean(self.right_fits, axis=0)
            
            l_base = l_fit[0]*h**2 + l_fit[1]*h + l_fit[2]
            r_base = r_fit[0]*h**2 + r_fit[1]*h + r_fit[2]
            offset = ((w/2) - (l_base + r_base)/2) * self.xm_per_pix
            dist_l = abs(w/2 - l_base) * self.xm_per_pix
            dist_r = abs(w/2 - r_base) * self.xm_per_pix
            
            py = np.linspace(0, h-1, h)
            l_fx = l_fit[0]*py**2 + l_fit[1]*py + l_fit[2]
            r_fx = r_fit[0]*py**2 + r_fit[1]*py + r_fit[2]
            
            canvas = np.zeros_like(frame)
            pts = np.hstack((np.array([np.transpose(np.vstack([l_fx, py]))]),
                           np.array([np.flipud(np.transpose(np.vstack([r_fx, py])))])))
            cv2.fillPoly(canvas, np.int_([pts]), (0, 255, 100))
            new_warp = cv2.warpPerspective(canvas, Minv, (w, h))
            result = cv2.addWeighted(result, 1, new_warp, 0.4, 0)
            
            side = "TRÁI" if offset < 0 else "PHẢI"
            info = [
                (f"1. TRẠNG THÁI: ĐÃ NHẬN DIỆN VẠCH", (0, 255, 0)),
                (f"2. ĐỘ LỆCH TÂM: {abs(offset):.2f}m sang {side}", (0, 255, 255)),
                (f"3. KHOẢNG CÁCH TRÁI: {dist_l:.2f}m", (255, 165, 0)),
                (f"4. KHOẢNG CÁCH PHẢI: {dist_r:.2f}m", (255, 165, 0))
            ]
            
            for i, (txt, col) in enumerate(info):
                result = self.draw_text_vietnamese(result, txt, 
                                                  (40, 80 + i*40), 19, col)
            
            if abs(offset) > 0.5:
                cv2.rectangle(result, (w//2-300, h//2-50), 
                            (w//2+300, h//2+50), (0, 165, 255), -1)
                result = self.draw_text_vietnamese(result, 
                    "CẢNH BÁO: CHỆCH LÀN ĐƯỜNG!", 
                    (w//2-250, h//2-20), 28, (255, 255, 255))
            
            return result
            
        except:
            cv2.rectangle(result, (w//2-350, h//2-60), 
                        (w//2+350, h//2+60), (0, 0, 255), -1)
            result = self.draw_text_vietnamese(result, 
                "CẢNH BÁO: LỖI PHÂN TÍCH DỮ LIỆU!", 
                (w//2-320, h//2-25), 30, (255, 255, 255))
            return result

# BƯỚC 3: CHẠY HỆ THỐNG
print("Upload video để xử lý:")
uploaded = files.upload()

if uploaded:
    input_file = list(uploaded.keys())[0]
    detector = AdvancedVietnameseLaneDetector()
    clip = VideoFileClip(input_file)
    processed = clip.fl_image(detector.process_frame).fx(vfx.speedx, 0.5)
    processed.write_videofile("advanced_vietnamese_adas.mp4", audio=False, fps=15)
    
    mp4 = open("advanced_vietnamese_adas.mp4",'rb').read()
    data_url = "data:video/mp4;base64," + b64encode(mp4).decode()
    display(HTML(f'<video width=850 controls autoplay><source src="{data_url}" type="video/mp4"></video>'))
