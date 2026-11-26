# Nhật ký quyết định v1.0

Nguồn: Feedback 4 (mục 4.2, 4.3), hồ sơ chuyên gia bản final và **biên bản chốt 12 điểm của nhóm**
(AgriSim_v1.0_Decision_Memo_12_Items_Final). Sau khi chạy chính thức, mọi thay đổi tiêu chí hoặc mô hình phải
ghi thêm dòng vào đây, tăng version và chạy lại các thí nghiệm bị ảnh hưởng.

## A. Thầy đã chốt (Feedback 4 mục 4.3)
| Hạng mục | Quyết định | Vị trí trong code |
|---|---|---|
| λ theo giai đoạn khởi hành | Giữ (khớp bộ số kiểm thử), ghi rõ trong bài | `engine/round_runner.py` step8 |
| Nhiễu giá Asia – Europe | Độc lập trong v1.0, nêu ở phần hạn chế | `engine/scenario_engine.py` |
| σ baseline | 0,03 | `config/scenarios/baseline.json` |
| Sự kiện siết xuất khẩu (Proposal A3) | Không đưa vào v1.0; thể hiện qua phí xuất khẩu 15% ở GĐ2 | `config/scenarios/pandemic.json` (`notes`) |
| Debrief phản thực tế (D18) | Để sau khi nộp | `analysis/debrief.py` |
| ERD v0.1 | Đủ cho pilot; sự kiện UI ghi vào bảng `event` | `docs/erd.md` |

## B. Nhóm đã chốt (biên bản 12 điểm)
| # | Quyết định | Vị trí trong code |
|---|---|---|
| B7 | T_base = 6/10/8 (thiết kế v1.0; giá trị trước làm tròn 6,6/9,6/7,5); E3 thêm 7/10/8 và 6/9/7 | `config/experiments/e3_robustness.json` (`T_convention`), `sim/variants.py` |
| B3 | H1 xét danh tính chiến lược S1–S4; 3 so sánh; bảng leader + chiến lược kế tiếp có KTC; cột `route_change` | `analysis/hypotheses.py` (`h1`, `leaders`) |
| B4 | H2 chính cần đồng thời ΔP(loss) < 0 và ΔCVaR5 > 0 (KTC 95% không chứa 0); một trong hai = `partial` | `analysis/hypotheses.py` (`h2`) |
| B1 | Salvage = rate · P_E · Q_arrived, chỉ lô bị từ chối, không thuế; dòng riêng `salvage_recovery` | `core/ledger.py` |
| B2 | Tách `deterioration_loss_value` và `rejection_loss_value`; không cộng vào LC/π | `core/ledger.py`, `engine/game.py` |
| B5 | `mean_loss_cond` = mean(−π \| π < 0), độ lớn dương, N/A khi không lỗ | `core/metrics.py` |
| B6 | Heatmap theo giai đoạn khởi hành; mọi dòng ghi `departure_phase`, `c_ship_multiplier`, `lambda_multiplier`, `T_base_departure` | `sim/runner.py`, `sim/experiments.py` |
| B8 | s_min 0,80–0,90 bước 0,025; α, r_c hai đầu mút | `config/experiments/e3_robustness.json` |
| B9 | H3 nhiễu: Δhat_r vs Δ*_r theo từng lần bốc giá; median(Δhat) ∈ [P5, P95] của Δ*_r | `agents/arbitrage.py` (`noisy_trade_size`) |
| B10 | Lưới E2 bước 10 USDG | `config/experiments/e2_trade_size.json` |
| B11 | E1 chạy B = 100/500/1.000; thân bài B = 500 | `config/experiments/e1_strategies.json` |
| B12 | MIT cho mã, CC BY 4.0 cho kết quả mô phỏng, không công khai dữ liệu pilot | `LICENSE`, `DATA_LICENSE.md` |

## C. Còn chờ trước khi gắn tag v1.0
| Việc | Người | Ghi chú |
|---|---|---|
| Xác nhận `pandemic.json` đã chốt (`scenario_version` "v1.0-draft" → "v1.0", tên "Pandemic Shock") | adao | Biên bản Phần V.1 yêu cầu không để "draft" trong kết quả chính thức |
| Xác nhận chủ sở hữu bản quyền ghi trong `LICENSE` | Cả nhóm | Đang ghi "AgriSim Global research team" |
| Đổi `MODEL_VERSION` = "1.0.0", commit, `git tag v1.0`, chạy chính thức `python scripts/reproduce.py all --workers 10` | maku | Sau hai dòng trên |
| Giao diện gọi `GameSession.log_ui(round, EventType.X, payload, action_id=...)` cho QUOTE_VIEW / DASHBOARD_VIEW / HINT_VIEW / ACTION_CANCEL | qnhu | `log_ui` tự gắn session_id, phase, state_version, pseudonymous_player_id |
| Ghi chú cho phần phương pháp E2 | Người viết Mục 5 | Với σ = 0,10, khoảng 0,05% lần bốc giá rất cao làm Δ*_r vượt biên lưới 4.000 USDG; báo cáo cột `share_at_grid_edge` |
