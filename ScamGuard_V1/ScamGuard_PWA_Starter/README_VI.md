# ScamGuard PWA – Premium Security

Dự án web app mới, tách biệt hoàn toàn với thư mục Android hiện tại.

## Yêu cầu
- Windows 10/11
- Node.js LTS (khuyến nghị Node 20 hoặc 22)
- Python 3.11+

## Chạy lần đầu
1. Giải nén thư mục `ScamGuard_PWA_Starter` vào `D:\ScamGuard\scamguard-pwa`.
2. Mở PowerShell tại thư mục vừa giải nén.
3. Chạy `.\start-dev.ps1`.
4. Mở trình duyệt trên Windows tại `http://localhost:5173`.

Script sẽ tạo môi trường Python, cài dependencies, khởi động FastAPI và Vite.

## Mở trên iPhone cùng Wi-Fi
1. Đảm bảo iPhone và PC cùng một mạng Wi-Fi.
2. Tìm IPv4 của PC bằng `ipconfig`.
3. Mở Safari trên iPhone: `http://IP_CUA_PC:5173`.
4. Để thêm lên màn hình chính: nút Share > Add to Home Screen.

Lưu ý:
- Truy cập bằng HTTP qua IP LAN chỉ dùng để thử nghiệm cùng mạng; một số tính năng PWA/offline cần HTTPS hoặc localhost.
- Không nhập SMS, OTP, mật khẩu hoặc dữ liệu nhạy cảm thật trong bản thử nghiệm.
- Bộ phân tích hiện là quy tắc heuristic được chuyển từ `Scanner.kt`, không phải xác minh an toàn tuyệt đối.
- Backend chỉ lưu lịch sử scan, không lưu nội dung gốc.

## Cấu trúc
- `frontend/`: React + TypeScript + Vite + PWA
- `backend/`: FastAPI + SQLite + bộ quy tắc Scanner chuyển từ Kotlin
- `start-dev.ps1`: chạy cả backend và frontend trên Windows

## Android
Không có file Android nào bị sửa trong quá trình tạo dự án này. Giữ thư mục `D:\ScamGuard\android` nguyên trạng.


## Tài khoản ScamGuard (bản cập nhật)

- Mở ứng dụng sẽ yêu cầu Đăng nhập hoặc Đăng ký.
- Đăng ký bằng email và mật khẩu tối thiểu 8 ký tự.
- Mật khẩu được băm PBKDF2-HMAC-SHA256 trước khi lưu vào SQLite; không lưu mật khẩu dạng rõ.
- API phát hành token đăng nhập có thời hạn 7 ngày. Token được lưu trong localStorage của trình duyệt.
- Lịch sử quét mới được gắn với tài khoản đang đăng nhập và mỗi tài khoản chỉ đọc/xóa lịch sử của chính mình.
- Các bản ghi lịch sử cũ trước khi nâng cấp vẫn nằm trong SQLite nhưng chưa được gắn với tài khoản nên không hiển thị trong tài khoản mới.
- Khóa ký token được tạo tự động trong `backend/.auth_secret`. Không xóa file này khi đang sử dụng tài khoản; cần bảo vệ file này khi triển khai máy chủ.
- Bản này phù hợp để thử nghiệm nội bộ. Trước khi đưa lên Internet cần dùng HTTPS, đặt `SCAMGUARD_SECRET` bằng secret ngẫu nhiên an toàn, bổ sung giới hạn đăng nhập, xác minh email và quy trình đặt lại mật khẩu.


## Màn hình chào ScamGuard
Bản cập nhật này hiển thị màn hình giới thiệu toàn màn hình bằng tiếng Việt khi người dùng chưa đăng nhập. Nút Bắt đầu ngay (vùng nút trên ảnh) mở màn hình đăng nhập/đăng ký hiện có. Sau khi đăng nhập thành công, ứng dụng chuyển vào Dashboard. Ảnh giao diện nằm tại `frontend/public/scamguard-welcome.png`.

## Cập nhật màn hình chào
- Màn hình chào đã được thu gọn trong khung tỷ lệ 16:9, tối đa 1120px trên máy tính.
- Nút Bắt đầu ngay là nút HTML thật, có vùng nhấn riêng, hỗ trợ chuột và cảm ứng; nhấn sẽ mở màn hình đăng nhập.
- Nếu màn hình cũ vẫn còn trong trình duyệt, hãy tải lại cứng bằng Ctrl + F5.

## Backend Android (PostgreSQL)
Backend Android được đặt riêng trong `android_backend/`; backend PWA hiện tại vẫn dùng SQLite và không bị thay đổi. Dịch vụ Android chạy trên cổng `8001` để tránh xung đột với API PWA ở cổng `8000`.

Yêu cầu Docker Desktop. Mở PowerShell tại thư mục `android_backend` rồi chạy:

```powershell
py setup_env.py
docker compose up --build -d
```

Mở `http://localhost:8001/docs` để thử API, hoặc `http://localhost:8001/health` để kiểm tra dịch vụ. Dừng dịch vụ bằng `docker compose stop` tại thư mục `android_backend`.

Khi gọi từ Android Emulator, dùng `http://10.0.2.2:8001/`; điện thoại cùng Wi-Fi dùng `http://IP_CUA_PC:8001/`. Dữ liệu PostgreSQL được lưu trong Docker volume riêng `postgres_data`. Backend này lưu nội dung SMS được gửi lên; chỉ dùng dữ liệu thử nghiệm cho đến khi nhóm thống nhất chính sách đồng ý và lưu trữ dữ liệu.
