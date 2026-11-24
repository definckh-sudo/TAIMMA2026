# Điểm còn mở trước khi gắn tag v1.0

Cập nhật theo Feedback 4 (mục 4.2, 4.3) và hồ sơ chuyên gia bản final. Phần A là các điểm thầy đã chốt.
Phần B là các điểm code đã cài theo một cách hiểu, nhưng **nhóm cần xác nhận trước khi chạy chính thức**.
Phần C là việc của thành viên khác.

## A. Đã chốt (Feedback 4 mục 4.3)
| Hạng mục | Quyết định | Vị trí trong code |
|---|---|---|
| λ theo giai đoạn khởi hành | Giữ (khớp bộ số kiểm thử), ghi rõ trong bài | `engine/round_runner.py` step8 |
| Nhiễu giá Asia – Europe | Độc lập trong v1.0, nêu ở phần hạn chế | `engine/scenario_engine.py` |
| σ baseline | 0,03 | `config/scenarios/baseline.json` |
| Sự kiện siết xuất khẩu (Proposal A3) | Không đưa vào v1.0; thể hiện qua phí xuất khẩu 15% ở GĐ2 | `config/scenarios/pandemic.json` (`notes`) |
| Debrief phản thực tế (D18) | Để sau khi nộp | `analysis/debrief.py` |
| ERD v0.1 | Đủ cho pilot; sự kiện UI ghi vào bảng `event` | `docs/erd.md` |

## B. Cần nhóm xác nhận (code đã cài theo cách hiểu ghi dưới đây)
| # | Điểm | Cách đã cài | Phương án khác / lý do cần chốt |
|---|---|---|---|
| B1 | Cơ sở tính salvage (D8) | Lô bị từ chối thu `salvage × P_E,arr × Q0 × s_T`; không thuế nhập khẩu; LC giữ nguyên | Thu hồi theo giá vốn `salvage × C_acq` |
| B2 | Thước đo "giá trị mất do hư hỏng" cho H2 (hồ sơ A8-C1) | Báo cáo **tách hai cột**: `spoilage_value = P_E·Q0·(1−s_T)` (do suy giảm) và `rejected_value = P_E·Q0·s_T·(1−salvage)` (do bị từ chối) | Gộp làm một chỉ số; hoặc đo theo lượng thay vì giá trị |
| B3 | Tiêu chí H1 | Ủng hộ khi chiến lược đứng đầu (theo lợi nhuận TB) khác nhau giữa hai điều kiện **và** ở mỗi điều kiện, chiến lược đứng đầu hơn chiến lược kia với KTC 95% ghép cặp không chứa 0. So sánh (i) baseline vs pandemic ở từng t_d, (ii) t_d = 2 vs 5 trong pandemic | Ở t_d = 2 thứ hạng đổi từ S2 sang S3 (đều là xuất khẩu): có tính là "đảo thứ hạng" không, hay chỉ tính khi đổi nhóm chiến lược (nội địa ↔ xuất khẩu)? |
| B4 | Tiêu chí H2 chính (pandemic, t_d = 2) | Cần **cả hai**: KTC của P(lỗ) S3 − S2 nằm hẳn dưới 0 và KTC của CVaR5% S3 − S2 nằm hẳn trên 0. Kiểm tra baseline: cận dưới KTC của lợi nhuận TB S3 − S2 ≤ 0 | Ở t_d = 2, P(lỗ) chỉ khoảng 1% so với 2%; với N = 10.000 KTC có thể vẫn chạm 0. Có chấp nhận chỉ cần CVaR không? |
| B5 | "Mức lỗ trung bình" (H2 ở t_d = 5) | `E[π \| π < 0]` | Có thể là `E[min(π, 0)]` |
| B6 | Heatmap E3 áp vào giai đoạn nào | Ghi đè hệ số cước và λ của **giai đoạn khởi hành của t_d** (t_d = 5 → GĐ2, ô v1.0 = 2,5 × 1,5; t_d = 2 → GĐ1, ô v1.0 = 1,05 × 1,0) | Nếu cố định GĐ2 thì heatmap ở t_d = 2 không có tác dụng gì, vì cước và λ tính theo giai đoạn khởi hành |
| B7 | Quy ước thời gian vận chuyển (E3 "cách làm tròn T") | Proposal A4: 6 × 1,10/1,60/1,25 = 6,6/9,6/7,5. Biến thể: **v1.0 = 6/10/8** (D5), **ceil = 7/10/8**, **round = 7/10/8** (trùng ceil), **floor = 6/9/7**. Chỉ áp cho pandemic | v1.0 không phải ceil, cũng không phải round (GĐ1 = 6 là làm tròn xuống). Giữ 6 cho GĐ1 như D5, hay đổi thành 7 cho nhất quán? Nếu đổi thì E1 ở t_d = 2 cũng đổi |
| B8 | Phạm vi độ nhạy một chiều | Chỉ dùng hai đầu mút: s_min 0,80/0,90; α 0,1/0,5; r_c 0/0,5%; salvage 0/30/50%; δ_port 1/2; σ × 0,5 (mọi giai đoạn, cả hai kịch bản) | Có thể dùng lưới dày hơn (vd. s_min 0,80–0,90 bước 0,025), tốn thời gian chạy hơn |
| B9 | Tiêu chí H3 khi có nhiễu | Giá bán `P = 14·exp(ε − σ²/2)`, σ = 0,10. "Vẫn nằm trong miền lựa chọn" = argmax của E[π(Δ)] nằm trong khoảng [p5; p95] của Δ*(P) theo từng lần bốc | Vì E[π] tuyến tính theo P nên argmax lý thuyết bằng đúng Δ*; giá trị chính của biến thể này là rủi ro tại Δ* (SD, P(lỗ) ≈ 5%) |
| B10 | Lưới E2 | Bước 10 USDG như Feedback 3 (lệch so với Δ* ≤ 0,3%, trong ±1%). Test UT-05 vẫn dùng bước 0,5 | — |
| B11 | Ngân sách trong E1 | Chạy B = 100/500/1.000; bảng chính và kiểm định dùng B = 500; hai mức còn lại cho phụ lục | Bỏ 100 và 1.000 để giảm thời gian chạy 3 lần |
| B12 | Giấy phép mã nguồn | Chưa thêm LICENSE | Nhóm chọn (vd. MIT cho mã, CC BY 4.0 cho dữ liệu kết quả) trước khi công khai |
| B13 | Gắn tag v1.0 | `MODEL_VERSION = "1.0.0rc1"` | Sau khi chốt B1–B12: đổi thành `"1.0.0"`, commit, `git tag v1.0`, rồi chạy E1–E3 chính thức |

## C. Việc của thành viên khác
| Hạng mục | Người phụ trách | Ghi chú cho code |
|---|---|---|
| Kịch bản COVID 15 vòng | adao | `pandemic.json` còn `scenario_version = "v1.0-draft"`, giá trị này được ghi vào metadata mọi kết quả |
| ERD / data dictionary | adao | `schema_version` vẫn là 0.1.0 |
| Giao diện + log hành vi | qnhu | Gọi `GameSession.log_ui(round, EventType.QUOTE_VIEW / DASHBOARD_VIEW / HINT_VIEW / ACTION_CANCEL, payload)` |
