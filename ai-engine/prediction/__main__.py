"""CLI thử nhanh:  python -m prediction "nội dung tin nhắn"   (chạy từ thư mục ai-engine)"""
import json
import sys

from prediction.detector import analyze_sms

if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or sys.stdin.read()
    print(json.dumps(analyze_sms(text), ensure_ascii=False, indent=2))
