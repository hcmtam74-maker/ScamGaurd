# Báo cáo — Module AI phát hiện tin nhắn lừa đảo (ScamGuard)

**Vai trò:** AI Engineer / ML Developer · **Mã nguồn:** `ai-engine/` · **Kiểm thử:** `testing/ai-engine/`

## 1. Tổng quan về AI và NLP
Phát hiện SMS lừa đảo là bài toán **phân loại văn bản** (text classification) thuộc xử lý ngôn ngữ tự nhiên (NLP): biến một chuỗi ký tự thành vector đặc trưng rồi để mô hình học ranh giới giữa tin bình thường và tin lừa đảo. Đặc thù tiếng Việt trong SMS: nhiều tin **không dấu**, viết tắt, lỗi gõ, và kẻ lừa đảo cố ý tách chữ (“O T P”) để né bộ lọc. Vì vậy hệ thống chuẩn hoá về dạng không dấu và dùng thêm n‑gram ký tự để bền với lỗi gõ.

## 2. Phương pháp phát hiện
Hệ thống dùng 2 lớp bổ sung nhau (đúng định hướng “không phụ thuộc hoàn toàn vào AI hay danh sách đen” của tài liệu ScamGuard):
1. **Bộ luật (rule engine)** — ~45 mẫu câu/từ khoá theo nhóm: giả ngân hàng, yêu cầu OTP, giao hàng, trúng thưởng, và nhóm khác (giả công an, vay tiền, việc làm, người thân cần tiền, cắt điện, khoá SIM...). Mỗi luật có trọng số và lý do hiển thị; các luật được gộp bằng noisy‑OR. Có xử lý **phủ định** (“không chia sẻ OTP” không bị coi là đòi OTP) và **ngữ cảnh hợp lệ** (OTP chính chủ, biến động số dư, giao hàng thông thường, lời cảnh báo lừa đảo) để giảm cảnh báo nhầm.
2. **Heuristic URL** — link rút gọn, đuôi tên miền rủi ro, IP thay tên miền, punycode, và đặc biệt **giả mạo thương hiệu** (tên miền chứa `vcb`, `bidv`, `ghtk`... nhưng không phải tên miền chính chủ).
3. **Mô hình ML** — TF‑IDF (từ 1–2 gram + ký tự 2–5 gram) + Logistic Regression, 6 lớp (normal + 5 nhóm lừa đảo). Điểm ML = 1 − P(normal).
4. **Chấm điểm rủi ro** — `điểm = 0.85·max(ML, luật) + 0.15·min(ML, luật)`, giảm theo ngữ cảnh hợp lệ nếu không có tín hiệu mạnh; chia 4 mức SAFE/LOW/MEDIUM/HIGH; nhóm lừa đảo chọn bằng 0.65·luật + 0.35·ML; trả về tối đa 6 lý do và khuyến nghị.

## 3. Thu thập và tiền xử lý dữ liệu
**Dữ liệu.** Không có kho SMS thật có nhãn trong môi trường phát triển, và SMS thật chứa thông tin cá nhân. Vì vậy `datasets/generate_dataset.py` sinh **4.285 tin tổng hợp** từ 91 “mẫu lõi” dựa trên kịch bản lừa đảo phổ biến tại Việt Nam: 1.850 tin bình thường (gồm nhiều **ca khó**: OTP hợp lệ, cảnh báo lừa đảo, biến động số dư, khuyến mãi thật, chuyển tiền gia đình) và 2.435 tin lừa đảo (bank 540, OTP 500, other 495, prize 450, delivery 450). Mỗi mẫu được biến thể hoá: tên ngân hàng/đơn vị, số tiền, tên miền giả, 45% bỏ dấu, viết hoa, lỗi gõ, tách chữ “O.T.P”.
Ngoài ra có **52 tin viết tay** (`sms_handwritten_test.csv`, 25 lừa đảo / 27 bình thường) với cách diễn đạt khác mẫu sinh, **không dùng để huấn luyện**.

**Tiền xử lý** (`preprocessing/text_cleaner.py`): chuẩn hoá Unicode → bỏ dấu (đ→d) → chữ thường → gộp ký tự kéo dài → gộp kiểu tách chữ → che URL/SĐT/số tiền/mã số thành token (`urltoken`, `phonetoken`, `moneytoken`, `codetoken`) để mô hình học “có link / có số tiền” thay vì giá trị cụ thể.

## 4. Mô hình AI được sử dụng
So sánh 3 ứng viên: Multinomial Naive Bayes (từ), Logistic Regression (từ+ký tự), LinearSVC có hiệu chỉnh xác suất (từ+ký tự). Chọn Logistic Regression vì điểm cao nhất và cho xác suất đáng tin để chấm rủi ro.

## 5. Quy trình huấn luyện và kiểm thử
- **Chia theo mẫu lõi** (GroupShuffleSplit): train 3.210 tin / 68 mẫu; test 1.075 tin / 23 mẫu **mô hình chưa từng thấy** — tránh rò rỉ vì các tin sinh từ cùng mẫu rất giống nhau.
- Chọn mô hình bằng GroupKFold 4 phần trên tập train (macro‑F1, 6 nhóm).
- Kiểm thử: tin bình thường, tin lừa đảo, **cặp tin cùng từ khoá khác ngữ cảnh** (vd. “trúng tuyển” vs “trúng thưởng”, “không chia sẻ OTP” vs “gửi lại OTP”), tin rỗng/rất dài/emoji, tính tương thích có dấu–không dấu; 33 unit test (pytest) đều đạt.

## 6. Các chỉ số đánh giá
Lớp dương là *lừa đảo*. **Precision** = TP/(TP+FP) — trong tin bị báo lừa đảo, bao nhiêu là thật (FP cao → phiền người dùng). **Recall** = TP/(TP+FN) — bắt được bao nhiêu tin lừa đảo (FN cao → bỏ sót, nguy hiểm hơn). **F1** = trung bình điều hoà của hai chỉ số. **Accuracy** = tỉ lệ đúng chung. Ngoài ra báo macro‑F1 theo 6 nhóm.

## 7. Kết quả thực nghiệm và nhận xét
**Chọn mô hình (CV theo mẫu, macro‑F1 6 nhóm):** NB 0.589 · LinearSVC 0.656 · **Logistic Regression 0.684**.

**Lần chạy đầu (trước khi sửa luật)** — số liệu “sạch” hơn vì chưa chỉnh theo lỗi:

| Tập | Cấu hình | Acc | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Held‑out 1.075 tin | Chỉ ML | 0.928 | 0.998 | 0.864 | 0.926 |
| | Chỉ luật | 0.938 | 0.949 | 0.930 | 0.940 |
| | **Lai** | 0.945 | 0.950 | 0.945 | 0.947 |
| Viết tay 52 tin | Chỉ ML | 0.942 | 0.958 | 0.920 | 0.939 |
| | Chỉ luật | 0.962 | 1.000 | 0.920 | 0.958 |
| | **Lai** | 0.981 | 1.000 | 0.960 | 0.980 |

**Phân tích lỗi và cải thiện.** Lỗi lần đầu: (1) tin nhắc nhở “giữ kín mật khẩu và OTP, đừng gửi cho ai” bị báo nhầm (28 FP) vì phủ định nằm *bên trong* cụm khớp → sửa kiểm tra phủ định; (2) tin giả danh người thân “con đang cần gấp… chuyển vào số tài khoản” bị bỏ sót (31 FN) → thêm luật chuyển tiền gấp; (3) tin khoá SIM/Facebook bị xếp nhầm nhóm ngân hàng → tách luật khoá tài khoản; ML được hạ trọng số khi chọn nhóm vì macro‑F1 nhóm của ML (0.655) thấp hơn luật (0.93).

**Sau khi sửa:** Held‑out: Acc 0.997, P 0.998, R 0.996, F1 0.997 (FP 1, FN 2). Viết tay: Acc/P/R/F1 = 1.000 (52/52). Độ chính xác nhóm trên các tin phát hiện đúng: 0.90 (held‑out), 0.96 (viết tay). Nhóm “other_scam” còn lẫn sang bank/prize/delivery (51/225 tin held‑out, kể cả 2 tin bị coi là bình thường) do các mẫu có link nên bị kéo về nhóm theo link.

**Nhận xét quan trọng — đọc trước khi dùng số liệu:**
- Các luật sửa ở trên được viết **sau khi xem lỗi trên chính hai tập test**, nên số “sau khi sửa” là *lạc quan* và không còn là ước lượng độc lập. Số của **lần chạy đầu** (F1 ≈ 0.95 / 0.98) là con số đáng tin hơn.
- Dữ liệu là **tổng hợp** và bộ luật do cùng người viết nên có xu hướng khớp kịch bản; tập viết tay chỉ 52 tin — quá nhỏ để kết luận. Hiệu năng trên SMS thực tế (nhiều biến thể, tiếng lóng, tin nhắn dài) chắc chắn thấp hơn.
- ML thuần bỏ sót mẫu lạ (recall 0.864 trên mẫu chưa thấy) → cần cả luật; ngược lại luật dễ cảnh báo nhầm với nội dung thật có từ khoá → cần ML và ngữ cảnh hợp lệ.
- Ca khó vẫn tồn tại: người quen thật nhờ chuyển khoản gấp sẽ bị chấm điểm cao; tin lừa đảo viết rất khác mẫu có thể lọt.

**Hướng cải thiện:** thu thập SMS thật đã ẩn danh (từ người dùng đồng ý, báo cáo spam của nhà mạng) và gán nhãn lại; đánh giá lại trên tập thật *chưa từng dùng để chỉnh luật*; thử PhoBERT/mô hình đa ngôn ngữ nhỏ cho lớp 3 trên máy chủ; thêm phản hồi người dùng (“tin này nhầm”) vào vòng huấn luyện; đối chiếu URL với nguồn dữ liệu độc hại cập nhật (module `url-detection/`).

## 8. Sản phẩm bàn giao
Bộ dữ liệu `datasets/sms_dataset.csv` + `sms_handwritten_test.csv` · mã nguồn `ai-engine/` · mô hình `models/sms_classifier.joblib` · module tích hợp `prediction/detector.py` + `backend/app/services/ai_service.py` · báo cáo này và `ai-engine/reports/`.
