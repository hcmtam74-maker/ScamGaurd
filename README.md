

# II. PHÂN CÔNG CHI TIẾT CHO 5 THÀNH VIÊN



| STT | Tên                 | Nhiệm Vụ     |
| --- | ------------------- | ------------ |
| 1   | Hoàng Công Minh Tâm | thành viên 1 |
| 2   | Lương Quốc Khánh    | thành viên 2 |
| 3   | Nguyễn Ngô Gia Bảo  | thành viên 3 |
| 4   | Võ Thành Ngữ        | thành viên 4 |
| 5   | Hà Anh Tú           | thành viên 5 |



## THÀNH VIÊN 1: PHÁT TRIỂN GIAO DIỆN VÀ QUẢN LÝ TỔNG THỂ HỆ THỐNG

**Vai trò:** Frontend Developer + System Analyst.

### 1. Công việc nghiên cứu

- Nghiên cứu các ứng dụng bảo mật và chống lừa đảo hiện nay.
- Tìm hiểu nguyên tắc thiết kế giao diện thân thiện, dễ sử dụng.
- Phân tích yêu cầu chức năng của ScamGuard.
- Xác định cách các module trong hệ thống hoạt động và kết nối với nhau.

### 2. Công việc lập trình

Trực tiếp xây dựng giao diện ứng dụng bằng Kotlin và Jetpack Compose.

Các chức năng cần thực hiện:

- Thiết kế màn hình chính Dashboard.
- Xây dựng màn hình giới thiệu ứng dụng.
- Xây dựng màn hình kiểm tra SMS.
- Xây dựng màn hình kiểm tra URL.
- Xây dựng màn hình hiển thị kết quả phân tích.
- Xây dựng màn hình thống kê và lịch sử cảnh báo.
- Xây dựng màn hình cài đặt.
- Kết nối giao diện với các API do thành viên 3 phát triển.

### 3. Công việc kiểm thử

- Kiểm tra giao diện trên các kích thước màn hình Android.
- Kiểm tra các nút chức năng.
- Kiểm tra việc hiển thị kết quả từ Backend.
- Kiểm tra trường hợp không có Internet hoặc API bị lỗi.

### 4. Công việc viết báo cáo

Viết các nội dung:

- Giới thiệu giao diện ứng dụng ScamGuard.
- Phân tích yêu cầu giao diện người dùng.
- Công nghệ sử dụng để phát triển Android.
- Mô tả chức năng từng màn hình.
- Hình ảnh giao diện thực tế.
- Kết quả kiểm thử giao diện.

**Sản phẩm bàn giao:**

- Mã nguồn Android.
- Bộ giao diện ứng dụng.
- File APK.
- Báo cáo thiết kế và phát triển giao diện.



---



## THÀNH VIÊN 2: PHÁT TRIỂN BACKEND VÀ CƠ SỞ DỮ LIỆU

**Vai trò:** Backend Developer + Database Developer.

### 1. Công việc nghiên cứu

- Tìm hiểu kiến trúc Client – Server.
- Nghiên cứu Python và FastAPI.
- Tìm hiểu cách xây dựng RESTful API.
- Nghiên cứu PostgreSQL và thiết kế cơ sở dữ liệu.
- Tìm hiểu phương pháp bảo mật API.

### 2. Công việc lập trình

Trực tiếp xây dựng hệ thống Backend bằng Python và FastAPI.

Các chức năng cần thực hiện:

- Khởi tạo dự án Backend.
- Xây dựng cấu trúc thư mục và quản lý mã nguồn.
- Tạo API tiếp nhận nội dung SMS.
- Tạo API tiếp nhận URL.
- Xây dựng API trả kết quả phân tích.
- Xây dựng API lưu lịch sử kiểm tra.
- Xây dựng API truy xuất lịch sử.
- Thiết kế và kết nối PostgreSQL.
- Tích hợp module AI của thành viên 4.
- Tích hợp module URL Detection của thành viên 5.
- Xử lý lỗi và kiểm tra dữ liệu đầu vào.

### 3. Công việc kiểm thử

- Kiểm tra API bằng Postman.
- Kiểm tra khả năng gửi và nhận dữ liệu.
- Kiểm tra kết nối Database.
- Kiểm tra các trường hợp API lỗi.
- Kiểm tra khả năng kết nối giữa Android và Backend.

### 4. Công việc viết báo cáo

Viết các nội dung:

- Kiến trúc Backend của ScamGuard.
- Công nghệ và môi trường phát triển.
- Thiết kế cơ sở dữ liệu.
- Mô tả các API.
- Quy trình xử lý dữ liệu.
- Hình ảnh kiểm thử API.
- Kết quả xây dựng Backend.

**Sản phẩm bàn giao:**

- Mã nguồn Backend.
- Cơ sở dữ liệu PostgreSQL.
- Các API hoạt động.
- Tài liệu API.
- Báo cáo phát triển Backend.



---



## THÀNH VIÊN 3: PHÁT TRIỂN AI PHÂN TÍCH VÀ NHẬN DIỆN TIN NHẮN LỪA ĐẢO

**Vai trò:** AI Engineer / Machine Learning Developer.

### 1. Công việc nghiên cứu

- Tìm hiểu các hình thức lừa đảo qua SMS.
- Nghiên cứu xử lý ngôn ngữ tự nhiên (NLP).
- Tìm hiểu các mô hình phân loại văn bản.
- Nghiên cứu phương pháp nhận diện nội dung đáng ngờ.
- Tìm hiểu cách đánh giá độ chính xác của mô hình AI.

### 2. Công việc lập trình

Trực tiếp sử dụng Python để xây dựng module AI phát hiện tin nhắn lừa đảo.

Các chức năng cần thực hiện:

- Thu thập dữ liệu SMS phục vụ nghiên cứu và kiểm thử.
- Phân loại dữ liệu thành tin nhắn bình thường và tin nhắn lừa đảo.
- Tiền xử lý dữ liệu văn bản.
- Xây dựng bộ nhận diện từ khóa và mẫu câu đáng ngờ.
- Phát triển mô hình AI phân loại nội dung tin nhắn.
- Nhận diện các nhóm lừa đảo như giả mạo ngân hàng, giao hàng, trúng thưởng và yêu cầu OTP.
- Xây dựng cơ chế đánh giá mức độ nguy hiểm.
- Trả về lý do khiến tin nhắn bị đánh giá đáng ngờ.
- Tạo module Python để Backend có thể gọi và sử dụng.

### 3. Công việc kiểm thử

- Kiểm tra với tin nhắn bình thường.
- Kiểm tra với tin nhắn lừa đảo.
- Kiểm tra với tin nhắn có nội dung tương tự nhưng ngữ cảnh khác nhau.
- Đánh giá Accuracy, Precision, Recall và F1-score.
- Ghi nhận các trường hợp nhận diện sai để cải thiện mô hình.

### 4. Công việc viết báo cáo

Viết các nội dung:

- Tổng quan về AI và NLP.
- Phương pháp phát hiện tin nhắn lừa đảo.
- Quy trình thu thập và tiền xử lý dữ liệu.
- Mô hình AI được sử dụng.
- Quy trình huấn luyện và kiểm thử.
- Các chỉ số đánh giá mô hình.
- Kết quả thực nghiệm và nhận xét.

**Sản phẩm bàn giao:**

- Bộ dữ liệu SMS kiểm thử.
- Mã nguồn AI.
- Mô hình phân loại tin nhắn.
- Module AI tích hợp Backend.
- Báo cáo kết quả thực nghiệm.



---



## THÀNH VIÊN 4: PHÁT TRIỂN HỆ THỐNG PHÂN TÍCH VÀ PHÁT HIỆN ĐƯỜNG LINK LỪA ĐẢO

**Vai trò:** URL Security Developer.

### 1. Công việc nghiên cứu

- Tìm hiểu các hình thức lừa đảo qua website và đường link.
- Nghiên cứu phương thức giả mạo tên miền.
- Tìm hiểu website phishing.
- Nghiên cứu các đặc điểm của URL độc hại.
- Tìm hiểu các dịch vụ cung cấp dữ liệu website nguy hiểm như Google Safe Browsing.

### 2. Công việc lập trình

Trực tiếp sử dụng Python để xây dựng module phân tích URL.

Các chức năng cần thực hiện:

- Tiếp nhận URL cần kiểm tra.
- Phân tích cấu trúc đường link.
- Trích xuất tên miền.
- Phát hiện tên miền có dấu hiệu giả mạo thương hiệu.
- Kiểm tra các ký tự bất thường trong URL.
- Nhận diện URL rút gọn.
- Phân tích các bước chuyển hướng đáng ngờ.
- Đối chiếu URL với nguồn dữ liệu website độc hại.
- Đánh giá mức độ rủi ro của đường link.
- Trả về lý do và khuyến nghị an toàn.

Ví dụ kết quả:

```
{
  "url": "https://example.com",
  "risk_level": "HIGH",
  "is_suspicious": true,
  "reasons": [
    "Suspicious domain",
    "Potential phishing behavior"
  ],
  "recommendation": "Do not enter personal information"
}
```

Đây là dữ liệu minh họa cho định dạng kết quả, không phải kết luận về một website thực tế.

### 3. Công việc kiểm thử

- Kiểm tra các URL an toàn.
- Kiểm tra URL giả mạo.
- Kiểm tra URL rút gọn.
- Kiểm tra URL chuyển hướng.
- Đánh giá khả năng nhận diện tên miền đáng ngờ.
- Kiểm tra các trường hợp không thể truy cập nguồn dữ liệu.

### 4. Công việc viết báo cáo

Viết các nội dung:

- Tổng quan về phishing và website lừa đảo.
- Các phương pháp phân tích URL.
- Quy trình xử lý và đánh giá URL.
- Công nghệ và thư viện sử dụng.
- Nguồn dữ liệu bảo mật.
- Kết quả kiểm thử.
- Đánh giá hiệu quả của module.

**Sản phẩm bàn giao:**

- Mã nguồn URL Detection.
- Module phân tích đường link.
- Chức năng đánh giá rủi ro.
- Bộ dữ liệu URL kiểm thử.
- Báo cáo phát triển và kiểm thử URL.



---



## THÀNH VIÊN 5: PHÁT TRIỂN HỆ THỐNG CẢNH BÁO, BẢO MẬT VÀ KIỂM THỬ TỔNG THỂ

**Vai trò:** Security Developer + Notification Developer + QA Engineer.

### 1. Công việc nghiên cứu

- Nghiên cứu cơ chế thông báo trên Android.
- Tìm hiểu cách ứng dụng nhận biết và xử lý sự kiện SMS trong phạm vi quyền được cấp.
- Nghiên cứu quyền riêng tư và bảo mật dữ liệu trên Android.
- Tìm hiểu các phương pháp bảo vệ dữ liệu người dùng.
- Nghiên cứu quy trình kiểm thử phần mềm.

### 2. Công việc lập trình

Trực tiếp sử dụng Kotlin và Python để xây dựng module cảnh báo và hỗ trợ bảo mật.

Các chức năng cần thực hiện:

**A. Xây dựng hệ thống cảnh báo**

- Tạo hệ thống thông báo trên Android.
- Hiển thị cảnh báo khi Backend trả về kết quả có nguy cơ cao.
- Thiết kế nội dung cảnh báo dễ hiểu.
- Hiển thị nguyên nhân phát hiện nguy hiểm.
- Đưa ra khuyến nghị hành động cho người dùng.

**B. Xây dựng chức năng bảo vệ chủ động**

- Nghiên cứu và triển khai tiếp nhận SMS bằng cơ chế Android phù hợp.
- Xử lý sự kiện SMS mới trong phạm vi được cấp quyền.
- Gửi nội dung cần thiết đến Backend để phân tích.
- Tiếp nhận kết quả và hiển thị cảnh báo.
- Xây dựng chức năng bật/tắt bảo vệ.

**C. Xây dựng chức năng quản lý bảo mật**

- Kiểm tra quyền truy cập của ứng dụng.
- Xây dựng giao diện quản lý trạng thái bảo vệ.
- Hạn chế lưu trữ thông tin nhạy cảm.
- Hỗ trợ xóa lịch sử kiểm tra.
- Xử lý lỗi khi không thể kết nối máy chủ.

**D. Hỗ trợ kiểm thử tổng thể**

- Kiểm tra quy trình hoạt động từ Android đến Backend.
- Kiểm tra khả năng kết nối với AI và URL Detection.
- Kiểm tra các trường hợp cảnh báo sai.
- Ghi nhận và phân loại lỗi.
- Phối hợp các thành viên sửa lỗi.

### 3. Công việc kiểm thử

- Kiểm tra thông báo cảnh báo trên Android.
- Kiểm tra trường hợp phát hiện nguy cơ cao.
- Kiểm tra trường hợp không có nguy cơ.
- Kiểm tra trường hợp mất kết nối Internet.
- Kiểm tra các quyền truy cập.
- Kiểm thử bảo mật cơ bản.
- Tổng hợp kết quả kiểm thử toàn hệ thống.

### 4. Công việc viết báo cáo

Viết các nội dung:

- Cơ chế cảnh báo trên Android.
- Quy trình phát hiện và thông báo nguy cơ.
- Cơ chế tiếp nhận SMS trong phạm vi quyền được phép.
- Phương pháp bảo vệ quyền riêng tư.
- Quy trình kiểm thử phần mềm.
- Các lỗi phát hiện và cách khắc phục.
- Kết quả kiểm thử tổng thể.

**Sản phẩm bàn giao:**

- Mã nguồn hệ thống cảnh báo.
- Module tiếp nhận SMS theo quyền được cấp.
- Chức năng bật/tắt bảo vệ.
- Chức năng quản lý quyền riêng tư.
- Báo cáo kiểm thử tổng thể.



---



# III. BẢNG TỔNG HỢP PHÂN CÔNG

| **Thành viên** | **Module phụ trách** | **Công nghệ chính**              | **Nhiệm vụ code**                         | **Nhiệm vụ báo cáo**           |
| -------------- | -------------------- | -------------------------------- | ----------------------------------------- | ------------------------------ |
| 1              | Giao diện Android    | Kotlin, Jetpack Compose          | Lập trình giao diện, kết nối API          | Thiết kế và phát triển Android |
| 2              | Backend và Database  | Python, FastAPI, PostgreSQL      | Xây dựng API, Database                    | Kiến trúc Backend và Database  |
| 3              | AI nhận diện SMS     | Python, NLP, Scikit-learn        | Xây dựng mô hình AI                       | Phương pháp và kết quả AI      |
| 4              | Phân tích URL        | Python, Google Safe Browsing API | Xây dựng URL Detection                    | Phương pháp phát hiện URL      |
| 5              | Cảnh báo và bảo mật  | Kotlin, Python                   | Xây dựng cảnh báo, tiếp nhận SMS, bảo mật | Cảnh báo, bảo mật và kiểm thử  |



# IV. PHÂN CHIA CÔNG VIỆC VIẾT BÁO CÁO CHUNG

Ngoài báo cáo chuyên môn riêng, cả 5 thành viên phải tham gia xây dựng báo cáo tổng kết dự án.

| **Nội dung báo cáo**                      | **Người phụ trách chính** | **Người phối hợp** |
| ----------------------------------------- | ------------------------- | ------------------ |
| Chương 1: Tổng quan đề tài                | Thành viên 1              | Cả nhóm            |
| Chương 2: Cơ sở lý thuyết và công nghệ    | Thành viên 2              | Thành viên 3, 4, 5 |
| Chương 3: Phân tích và thiết kế hệ thống  | Thành viên 1              | Thành viên 2, 3    |
| Chương 4: Xây dựng và phát triển hệ thống | Cả 5 thành viên           | Cả nhóm            |
| Chương 5: Kiểm thử và đánh giá            | Thành viên 5              | Thành viên 2, 3, 4 |
| Chương 6: Kết luận và hướng phát triển    | Thành viên 1              | Cả nhóm            |



**Quy định:** Thành viên nào phụ trách module nào phải trực tiếp viết phần mô tả module đó trong Chương 4, cung cấp hình ảnh giao diện, sơ đồ, đoạn code minh họa và kết quả kiểm thử.



---



# V. KẾ HOẠCH THỰC HIỆN TRONG 8 TUẦN

| **Thời gian** | **Thành viên 1**                     | **Thành viên 2**                   | **Thành viên 3**            | **Thành viên 4**                | **Thành viên 5**                   |
| ------------- | ------------------------------------ | ---------------------------------- | --------------------------- | ------------------------------- | ---------------------------------- |
| Tuần 1        | Phân tích yêu cầu, thiết kế hệ thống | Nghiên cứu Android, dựng giao diện | Tạo Backend cơ bản          | Nghiên cứu AI, chuẩn bị dữ liệu | Nghiên cứu URL, Android SMS        |
| Tuần 2        | Hoàn thiện sơ đồ hệ thống            | Lập trình Dashboard                | Thiết kế Database, API      | Tiền xử lý dữ liệu              | Lập trình hệ thống cảnh báo cơ bản |
| Tuần 3        | Hỗ trợ tích hợp                      | Xây dựng URL/SMS Checker UI        | Xây dựng API phân tích      | Xây dựng mô hình AI             | Xây dựng module tiếp nhận SMS      |
| Tuần 4        | Kiểm tra tiến độ, viết báo cáo       | Kết nối API                        | Tích hợp AI và URL          | Hoàn thiện AI Detection         | Hoàn thiện Notification            |
| Tuần 5        | Kiểm tra luồng hệ thống              | Hoàn thiện giao diện               | Hoàn thiện lịch sử kiểm tra | Kiểm thử mô hình                | Phát triển bảo mật                 |
| Tuần 6        | Hỗ trợ tích hợp                      | Hoàn thiện Android                 | Hoàn thiện Backend          | Tối ưu AI                       | Kiểm thử tổng thể                  |
| Tuần 7        | Hoàn thiện báo cáo chung             | Kiểm thử giao diện                 | Kiểm thử API                | Đánh giá AI                     | Đánh giá bảo mật                   |
| Tuần 8        | Tổng hợp và thuyết trình             | Hoàn thiện APK                     | Hoàn thiện Backend          | Hoàn thiện báo cáo AI           | Hoàn thiện báo cáo kiểm thử        |
