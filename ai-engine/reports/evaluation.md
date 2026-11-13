# Kết quả đánh giá


## Tập `heldout` (1075 tin: 560 lừa đảo / 515 bình thường)

| Cấu hình | Accuracy | Precision | Recall | F1 | TP | FP | FN | TN | Macro-F1 (6 nhóm) |
|---|---|---|---|---|---|---|---|---|---|
| ml_only | 0.928 | 0.998 | 0.864 | 0.926 | 484 | 1 | 76 | 514 | 0.655 |
| rules_only | 0.996 | 0.998 | 0.995 | 0.996 | 557 | 1 | 3 | 514 | 0.930 |
| hybrid | 0.997 | 0.998 | 0.996 | 0.997 | 558 | 1 | 2 | 514 | 0.926 |

Lỗi của cấu hình lai: 58 tin (xem `reports/errors_heldout.csv`).
Độ chính xác nhóm lừa đảo trên các tin phát hiện đúng: 0.901

| Nhóm thật \ Nhóm dự đoán | bank_impersonation | delivery_scam | normal | other_scam | otp_request | prize_scam |
|---|---|---|---|---|---|---|
| bank_impersonation | 135 | 0 | 0 | 0 | 0 | 0 |
| delivery_scam | 0 | 50 | 0 | 0 | 0 | 0 |
| normal | 0 | 0 | 514 | 0 | 1 | 0 |
| other_scam | 18 | 11 | 2 | 174 | 0 | 20 |
| otp_request | 0 | 0 | 0 | 0 | 50 | 0 |
| prize_scam | 6 | 0 | 0 | 0 | 0 | 94 |

## Tập `handwritten` (52 tin: 25 lừa đảo / 27 bình thường)

| Cấu hình | Accuracy | Precision | Recall | F1 | TP | FP | FN | TN | Macro-F1 (6 nhóm) |
|---|---|---|---|---|---|---|---|---|---|
| ml_only | 0.942 | 0.958 | 0.920 | 0.939 | 23 | 1 | 2 | 26 | 0.859 |
| rules_only | 0.981 | 1.000 | 0.960 | 0.980 | 24 | 0 | 1 | 27 | 0.978 |
| hybrid | 1.000 | 1.000 | 1.000 | 1.000 | 25 | 0 | 0 | 27 | 0.963 |

Lỗi của cấu hình lai: 1 tin (xem `reports/errors_handwritten.csv`).
Độ chính xác nhóm lừa đảo trên các tin phát hiện đúng: 0.960

| Nhóm thật \ Nhóm dự đoán | bank_impersonation | delivery_scam | normal | other_scam | otp_request | prize_scam |
|---|---|---|---|---|---|---|
| bank_impersonation | 3 | 0 | 0 | 0 | 0 | 0 |
| delivery_scam | 0 | 4 | 0 | 0 | 0 | 0 |
| normal | 0 | 0 | 27 | 0 | 0 | 0 |
| other_scam | 1 | 0 | 0 | 6 | 0 | 0 |
| otp_request | 0 | 0 | 0 | 0 | 6 | 0 |
| prize_scam | 0 | 0 | 0 | 0 | 0 | 5 |