"""Chuẩn bị môi trường cho mọi script: thêm src/ vào sys.path và in UTF-8 (tiếng Việt, ký hiệu π)
kể cả khi chuyển hướng output ra file trên Windows (mặc định cp1252)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except AttributeError:      # stream đã bị thay thế, không hỗ trợ reconfigure
        pass
