# ScamGuard — AI Engine (phát hiện SMS lừa đảo)

Module Python phân tích SMS tiếng Việt (có dấu / không dấu), trả về **mức nguy hiểm, nhóm lừa đảo, lý do và khuyến nghị**.
Kiến trúc lai: bộ luật từ khoá/mẫu câu + heuristic URL (`prediction/rules.py`, `url_heuristics.py`) ⊕ mô hình TF‑IDF + Logistic Regression (`training/train.py`) → `risk_scoring.py`.

## Chạy nhanh (từ thư mục `ai-engine`)
```bash
pip install -r requirements.txt
python datasets/generate_dataset.py     # sinh dữ liệu tổng hợp -> datasets/sms_dataset.csv
python training/train.py                # huấn luyện -> models/sms_classifier.joblib
python evaluate.py                      # đánh giá -> reports/evaluation.md, metrics.json, errors_*.csv
python -m prediction "Tai khoan bi khoa, xac thuc tai bit.ly/abc"   # thử 1 tin nhắn
python -m pytest ../testing/ai-engine -v
```

## Gọi từ Backend
```python
from prediction.detector import analyze_sms      # thêm <repo>/ai-engine vào sys.path
r = analyze_sms("VCB: tai khoan bi khoa, xac thuc tai vcb-xacthuc.top")
```
Với FastAPI: dùng `backend/app/services/ai_service.py` (`await check_sms(text, sender)`), schema gợi ý ở `ai_schemas_example.py`.

## Kết quả trả về
| Trường | Ý nghĩa |
|---|---|
| `is_scam`, `label` | `True/"scam"` khi `risk_level` ≥ MEDIUM |
| `risk_score` | 0–1 |
| `risk_level` | `SAFE` (<0.30), `LOW` (<0.50), `MEDIUM` (<0.75), `HIGH` |
| `category` | `normal`, `bank_impersonation`, `otp_request`, `delivery_scam`, `prize_scam`, `other_scam` |
| `reasons` | Tối đa 6 lý do tiếng Việt |
| `recommendation` | Hành động đề xuất |
| `urls`, `details` | URL tìm thấy; điểm ML, điểm luật, xác suất từng lớp, chế độ (`hybrid`/`rules_only`) |

Nếu chưa có file model, module tự chạy ở chế độ `rules_only`.

## Cấu trúc
```
datasets/      generate_dataset.py, sms_dataset.csv (synthetic), sms_handwritten_test.csv (viết tay, không dùng để train)
preprocessing/ text_cleaner.py  (bỏ dấu, che URL/SĐT/số tiền, chống né bộ lọc "O T P")
training/      train.py         (so sánh 3 mô hình bằng GroupKFold, lưu model tốt nhất)
prediction/    detector.py, rules.py, url_heuristics.py, risk_scoring.py
models/        sms_classifier.joblib, split_template_ids.json
reports/       evaluation.md, metrics.json, errors_*.csv
_legacy_v1/    bản triển khai cũ (8/11) đã được thay thế — có thể xoá
```

## Lưu ý quan trọng
Dữ liệu huấn luyện là **dữ liệu sinh theo mẫu**, chưa phải SMS thật. Điểm số trên tập này chỉ phản ánh khả năng với các kịch bản đã biết. Cần bổ sung SMS thật (đã ẩn danh) và huấn luyện lại trước khi tin cậy ngoài thực tế — xem báo cáo, mục 7.
