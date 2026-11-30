"""Kiểu sự kiện chuẩn cho event log (ĐT 9.1, GAME04). Mỗi event có state_before/after."""
from dataclasses import dataclass, field, asdict
from enum import Enum

class EventType(str, Enum):
    PHASE_CHANGE = "phase_change"
    POOL_DEPTH_SHOCK = "pool_depth_shock"
    MARKET_PRICE_UPDATE = "market_price_update"
    PORT_EVENT = "port_event"
    HINT_DISPLAYED = "hint_displayed"
    SWAP_CONFIRM = "swap_confirm"
    LOCAL_SALE = "local_sale"
    SHIPMENT_CREATE = "shipment_create"
    SHIPMENT_UPDATE = "shipment_update"
    SHIPMENT_SETTLEMENT = "shipment_settlement"
    NPC_ARBITRAGE = "npc_arbitrage"
    ACTION_REJECTED = "action_rejected"
    ROUND_SNAPSHOT = "round_snapshot"
    # Sự kiện hành vi giao diện (Feedback 4 mục 4.2) – để tính chỉ số pilot, vd. "xem dashboard trước khi xác nhận"
    QUOTE_VIEW = "quote_view"            # người chơi mở quote (lượng gạo, phí, price impact) trước khi mua
    DASHBOARD_VIEW = "dashboard_view"    # mở dashboard rủi ro / landed cost ước tính
    HINT_VIEW = "hint_view"              # mở xem hint xu hướng giá / cảnh báo cảng
    ACTION_CANCEL = "action_cancel"      # hủy một lệnh đang soạn (không đổi trạng thái thật)

# Các loại sự kiện chỉ ghi nhận hành vi, không làm đổi trạng thái game – giao diện gọi qua GameSession.log_ui
UI_EVENTS = frozenset({EventType.QUOTE_VIEW, EventType.DASHBOARD_VIEW, EventType.HINT_VIEW, EventType.ACTION_CANCEL})

@dataclass
class Event:
    run_id: str
    round: int
    seq: int
    event_type: EventType
    actor: str
    payload: dict = field(default_factory=dict)
    state_before: dict = field(default_factory=dict)
    state_after: dict = field(default_factory=dict)

    def to_row(self):
        d = asdict(self); d["event_type"] = self.event_type.value
        return d
