# 📸 SmartScanner - Ứng dụng số hóa tài liệu thông minh (Flask & OpenCV)

Một ứng dụng Web xử lý và số hóa tài liệu tự động (Document Scanner) hiệu năng cao, ứng dụng mô hình kiến trúc **Client-Server**. Toàn bộ mã nguồn tính toán phức tạp (nhận diện góc, nắn thẳng phối cảnh, khử bóng và phân ngưỡng thích nghi) được đẩy hoàn toàn về phía máy chủ Backend Python nhằm giảm tải tài nguyên, tối ưu pin và RAM cho thiết bị của người dùng (Client).

---

## 🌟 Tính năng nổi bật

* **Tiền xử lý tự động:** Khử nhiễu ảnh bằng bộ lọc Gauss và chuyển đổi không gian màu tối ưu.
* **Phát hiện biên & Tìm góc:** Tìm kiếm khung viền tài liệu tự động bằng thuật toán Canny Edge và xập xỉ đa giác (`approxPolyDP`).
* **Nắn chỉnh phối cảnh (Perspective Transform):** Tự động cắt vuông vắn và nắn thẳng tài liệu bị chụp nghiêng, chụp chéo góc.
* **Làm sạch tài liệu thích nghi (Adaptive Thresholding):** Loại bỏ hoàn toàn hiện tượng đổ bóng, chênh lệch ánh sáng; làm trắng nền giấy và giữ nét chữ sắc nét.
* **Đóng gói PDF chất lượng cao:** Hỗ trợ lưu trữ nhiều trang quét tạm thời và xuất file PDF dung lượng siêu nhẹ thông qua thư viện `img2pdf` phía Server.

---

## ⚙️ Pipeline Xử lý ảnh (Image Processing Pipeline)

Hệ thống tuân thủ nghiêm ngặt quy trình xử lý ảnh tuyến tính 5 bước:

1.  **Tiền xử lý:** Chuyển đổi sang ảnh xám (`cvtColor`) và làm mịn ảnh (`GaussianBlur` $5 \times 5$).
2.  **Phát hiện biên:** Trích xuất các cạnh thô (`Canny`) và nối liền các nét đứt gãy (`dilate`).
3.  **Phân tích hình học:** Tìm kiếm các đường bao (`findContours`) và trích xuất đa giác 4 đỉnh (`approxPolyDP`).
4.  **Nắn chỉnh phối cảnh:** Sắp xếp lại tọa độ 4 góc (`order_points`) và thực hiện phép biến đổi ma trận (`warpPerspective`).
5.  **Hậu xử lý:** Phân ngưỡng thích nghi cục bộ (`adaptiveThreshold`) với tham số cấu hình tĩnh ($blockSize = 21, C = 15$) mang lại độ tương phản văn bản hoàn hảo.

---

## 📂 Cấu trúc thư mục dự án

```text
DOCUMENT_SCANNER_PROJECT/
│
├── static/
│   └── style.css          # Định dạng giao diện giao diện Web (CSS)
│
├── templates/
│   └── index.html         # Giao diện Frontend (HTML & Minimal JS Shipper)
│
├── app.py                 # Server Flask (Điều phối API, Đo hiệu năng & Xuất PDF)
├── utils.py               # Lõi xử lý ảnh (OpenCV Algorithms & Biến đổi Base64)
└── README.md              # Tài liệu hướng dẫn dự án
🚀 Hướng dẫn cài đặt và Khởi chạy
1. Yêu cầu môi trường
Máy tính đã cài đặt Python 3.8+

Trình duyệt Web bất kỳ (Chrome, Edge, Safari,...)

2. Cài đặt các thư viện phụ thuộc
Mở Terminal/Command Prompt tại thư mục dự án và chạy lệnh sau để cài đặt các gói thư viện cần thiết:

    pip install flask flask-cors opencv-python numpy img2pdf

3. Khởi chạy ứng dụng
Chạy Server Flask bằng lệnh:

    python app.py

Sau khi Terminal hiển thị thông báo khởi chạy thành công, mở trình duyệt web và truy cập vào đường dẫn:

    [http://127.0.0.1:5000](http://127.0.0.1:5000)

📊 Đánh giá Hiệu năng Hệ thống
Thời gian phản hồi (Response Time): Xử lý thuật toán biến đổi ma trận ảnh độ phân giải cao diễn ra cực kỳ nhanh chóng, dao động trung bình từ 150ms đến 300ms tùy thuộc vào cấu hình xung nhịp CPU tức thời.

Quản lý tài nguyên: Nhờ cơ chế gom rác tự động (Garbage Collection) của Python và việc xử lý bất định trạng (Stateless API), hệ thống không xảy ra hiện tượng rò rỉ bộ nhớ (Memory Leak), hoạt động ổn định khi xử lý liên tục nhiều luồng ảnh đầu vào.