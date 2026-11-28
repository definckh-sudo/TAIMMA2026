# AgriSim Global – lõi mô phỏng (bản tiếng Việt; README.md ở gốc là bản tiếng Anh)

Một nguồn công thức duy nhất (`src/agrisim/core`) dùng chung cho: chạy ván chơi, Monte Carlo, test và đối chiếu Excel.

## Chạy nhanh
```bash
pip install -r requirements.txt
python -m pytest -q                       # toàn bộ test (AMM, NPC, D7, luồng ván, tái lập, port/hint, E3, H1/H2)
python scripts/run_demo.py                # S1–S4 trên cùng diễn biến baseline và đại dịch
python scripts/run_game.py --strategy S3  # một ván 15 vòng, ghi SQLite + CSV event log
python scripts/run_mc.py --n 200          # E1 + E2 (bỏ --n để chạy N = 10.000); thêm --workers 8 để chạy song song
python scripts/run_e3.py --n 60           # E3 độ vững (bỏ --n để chạy N = 2.000 mỗi ô)
python scripts/reproduce.py --list        # mỗi bảng/hình trong bài một lệnh
python scripts/run_d7_cases.py            # tình huống COVID theo D7, khớp excel/D7_COVID_tinh_huong.xlsx
```

## Phân lớp
`config/` (tham số, kịch bản, thí nghiệm) → `core/` (công thức) → `domain/` (đối tượng) → `engine/` (luồng 9 bước/vòng)
→ `agents/` (S1–S4) → `storage/` (SQLite, CSV) → `sim/` (Monte Carlo) → `analysis/` (bảng, hình, debrief).
Quy tắc: lớp dưới không import lớp trên; `sim/` và `scripts/` không tự viết công thức.

Nhật ký quyết định (Feedback 4, biên bản 12 điểm, các điểm chốt sau đó): `docs/open_items.md`.

Kết quả chạy chính thức v1.0 (tag `v1.0`, dùng cho bài): `data/release_v1.0/` – xem README trong thư mục đó.
