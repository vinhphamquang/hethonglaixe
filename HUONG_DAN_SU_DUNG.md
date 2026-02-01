# 📖 HƯỚNG DẪN SỬ DỤNG HỆ THỐNG

## 🚀 CÁCH KHỞI ĐỘNG

### Bước 1: Mở File Explorer
1. Nhấn **Windows + E** để mở File Explorer
2. Điều hướng đến thư mục dự án: `D:\bcXULYANH`
3. Bạn sẽ thấy các file:
   - `install.bat` ⚙️
   - `start.bat` 🚀
   - `HUONG_DAN.txt` 📄

### Bước 2: Cài đặt (Chỉ lần đầu tiên)
1. **Double-click** vào file `install.bat`
2. Cửa sổ Command Prompt sẽ mở
3. Đợi cài đặt hoàn tất (khoảng 1-2 phút)
4. Nhấn phím bất kỳ để đóng

### Bước 3: Chạy hệ thống
1. **Double-click** vào file `start.bat`
2. Sẽ mở 2 cửa sổ Command Prompt:
   - Cửa sổ 1: Backend Server (màu đen)
   - Cửa sổ 2: Frontend Server (màu đen)
3. Trình duyệt sẽ **tự động mở** trang web
4. Nếu không tự mở, vào trình duyệt gõ: `http://localhost:8080`

### ⚠️ LƯU Ý:
- **KHÔNG ĐÓNG** 2 cửa sổ Command Prompt khi đang sử dụng
- Muốn tắt hệ thống: Đóng 2 cửa sổ Command Prompt

---

## 🖥️ GIAO DIỆN WEB - HƯỚNG DẪN SỬ DỤNG

### 1️⃣ Phần Header (Đầu trang)
```
🚗 HỆ THỐNG PHÁT HIỆN LÀN ĐƯỜNG
Xử lý video với công nghệ lái xe tự động tiên tiến
```

### 2️⃣ Phần Tính Năng Hệ Thống (Bên trái)
Hiển thị 4 tính năng chính:
- 🛣️ **Phát hiện làn đường**: Xác định vị trí vạch kẻ
- 🧭 **Hướng dẫn di chuyển**: Chỉ dẫn rẽ trái/phải/thẳng
- ⚠️ **Cảnh báo an toàn**: Cảnh báo lệch làn
- 📊 **Phân tích chi tiết**: Theo dõi từng frame

### 3️⃣ Phần Yêu Cầu Video (Bên trái, dưới tính năng)
**⚠️ Yêu Cầu Video Đầu Vào**

**Video phải đáp ứng:**
- 📹 **Format**: MP4, AVI, MOV | HD (720p+) | 30 FPS
- 🎥 **Góc Quay**: Camera phía trước xe, góc 0-15°
- 🛣️ **Vạch Kẻ**: Phải có vạch kẻ rõ ràng 2 bên
- ☀️ **Ánh Sáng**: Ban ngày, đủ sáng, không mưa to

**Video Lý Tưởng:**
- ✅ Cao tốc/quốc lộ có vạch kẻ
- ✅ Ban ngày, thời tiết tốt
- ✅ Camera ổn định
- ✅ Vạch kẻ rõ ràng

**Không Xử Lý:**
- ❌ Đường đất không vạch
- ❌ Ban đêm tối
- ❌ Mưa to
- ❌ Video rung lắc

### 4️⃣ Phần Upload Video (Bên phải)
**📤 Upload & Xử Lý Video**

**Cách upload:**
1. **Cách 1**: Click vào vùng "Kéo thả video vào đây"
2. **Cách 2**: Kéo file video từ File Explorer vào vùng này

**Sau khi chọn video:**
- Hiển thị tên file và kích thước
- Video gốc sẽ hiển thị bên dưới
- Nút "🚀 Bắt Đầu Xử Lý" sẽ sáng lên

### 5️⃣ Phần Quy Trình Xử Lý (Bên phải, dưới upload)
**📋 Quy Trình Xử Lý**

4 bước được hiển thị:
1. **Upload Video**: Chọn video lái xe
2. **Xử Lý**: Nhấn nút bắt đầu
3. **Xem Kết Quả**: Video với hướng dẫn
4. **Tải Xuống**: Lưu video đã xử lý

**Video đã xử lý sẽ hiển thị:**
- ✅ Trạng thái xe: Giữa làn / Lệch trái / Lệch phải
- ✅ Hướng dẫn: Giữ thẳng / Rẽ trái / Rẽ phải
- ✅ Mũi tên chỉ hướng: Trực quan, dễ theo dõi
- ✅ Cảnh báo màu: Đỏ (nguy hiểm) / Vàng (chú ý)

### 6️⃣ Phần Kết Quả (Xuất hiện sau khi xử lý)
**📹 Video Gốc**
- Hiển thị video bạn vừa upload

**✨ Video Đã Xử Lý**
- Video có overlay làn đường
- Có hướng dẫn di chuyển
- Có thông số chi tiết
- Nút "💾 Tải Video Xuống"

---

## 🎬 QUY TRÌNH SỬ DỤNG CHI TIẾT

### Bước 1: Chuẩn bị video
1. Tìm video lái xe trên máy tính
2. Kiểm tra video có đáp ứng yêu cầu:
   - ✅ Có vạch kẻ đường rõ ràng
   - ✅ Quay ban ngày
   - ✅ Format MP4/AVI/MOV
   - ✅ Độ phân giải ≥ 720p

### Bước 2: Upload video
1. Mở trình duyệt tại `http://localhost:8080`
2. Click vào vùng upload (có icon 🎥)
3. Chọn file video từ máy tính
4. Đợi video load (hiển thị video gốc)

### Bước 3: Xử lý video
1. Nhấn nút **"🚀 Bắt Đầu Xử Lý"**
2. Thanh progress bar sẽ chạy (0% → 100%)
3. Đợi xử lý hoàn tất (có thể mất 1-5 phút tùy video)
4. Thông báo "✅ Xử lý video thành công!"

### Bước 4: Xem kết quả
1. Cuộn xuống phần "✨ Video Đã Xử Lý"
2. Nhấn Play để xem video
3. Quan sát:
   - Vạch kẻ được highlight màu xanh
   - Hướng dẫn di chuyển ở góc trên
   - Mũi tên chỉ hướng
   - Thông số độ lệch, khoảng cách

### Bước 5: Tải video xuống
1. Nhấn nút **"💾 Tải Video Xuống"**
2. Video sẽ được lưu vào thư mục Downloads
3. Tên file: `lane_detection_processed.mp4`
4. Mở bằng **VLC Media Player** để xem

---

## 🔧 CÁC TÍNH NĂNG TRONG VIDEO ĐÃ XỬ LÝ

### 1. Overlay Làn Đường
- **Màu xanh lá**: Vùng an toàn giữa 2 vạch kẻ
- **Độ trong suốt**: 40% để vẫn thấy mặt đường
- **Cập nhật real-time**: 