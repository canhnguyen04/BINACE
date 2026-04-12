 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/README.md b/README.md
index fef6d5c391407c9c30563c2c7b5fb86a363ead37..b67a6a3bfad8038568f898820273a904e0da05da 100644
--- a/README.md
+++ b/README.md
@@ -1 +1,106 @@
-# BINACE
\ No newline at end of file
+# SunQuant AI Trading Bot — Production Refactor (Phase 1)
+
+Mục tiêu: chuyển SunQuant từ bot thử nghiệm sang kiến trúc **production-grade**: scale multi-symbol, audit/replay đầy đủ, fail-safe rõ ràng, và mở đường tự học (Intel-AI).
+
+## 1) Nguyên tắc kiến trúc đã áp dụng
+
+- **Strict SoC**: Signal / Risk / Execution tách lớp tuyệt đối.
+- **Event-driven**: WebSocket → EventBus → handlers bất đồng bộ.
+- **Stateless + Logging-first**: mọi sự kiện đi qua EventStore JSONL + structured log file + trade CSV.
+- **Fail-safe**: kill-switch + drawdown guard + REST circuit breaker + fallback orderbook.
+- **Multi-strategy ready**: giữ sẵn `strategies/` để mở rộng.
+
+## 2) Cấu trúc module production
+
+```text
+app.py                         # composition root
+core/
+  engine.py                    # orchestration only (không chứa logic trading)
+  event_bus.py                 # async dispatcher + observers
+  events.py                    # canonical event names
+  state_manager.py
+
+data/
+  websocket_client.py          # feed adapter
+  rest_client.py               # REST adapter + circuit breaker
+  data_normalizer.py
+  market_data_service.py       # chuyển raw stream -> BaseEvent
+
+pulse_ai/
+  oi_analyzer.py
+  cvd_analyzer.py
+  funding_analyzer.py
+  smart_money_tracker.py
+  signal_fusion.py
+  signal_service.py            # signal intelligence boundary
+
+risk_ai/
+  tp_sl_engine.py
+  position_sizing.py
+  drawdown_guard.py
+  kill_switch.py
+  risk_service.py              # risk boundary
+
+execution_ai/
+  order_manager.py
+  slippage_calculator.py
+  orderbook_analyzer.py
+  position_tracker.py
+  execution_service.py         # execution boundary
+
+intel_ai/
+  log_parser.py
+  performance_analyzer.py
+  strategy_evaluator.py
+  model_trainer.py
+  intel_service.py             # learning boundary
+
+alert_ai/
+  anomaly_detector.py
+  alert_engine.py
+  notifier.py
+  alert_service.py
+
+infra/
+  logging.py                   # JSON structured logging
+  storage.py                   # event/trade persistence
+```
+
+## 3) Flow hoạt động chuẩn production
+
+1. `MarketDataService` tạo `market.tick` event.
+2. `SignalService` tạo signal chuẩn (`Signal`).
+3. `RiskService` validate + size + TP/SL.
+4. `ExecutionService` quyết định order dựa trên risk + slippage/depth.
+5. Trade/result + mọi event được ghi xuống log/store.
+6. `AlertService` phát hiện anomaly.
+7. Kết thúc runtime, `IntelService` đọc `trades.csv` để evaluate/train.
+
+## 4) Run trên VPS
+
+```bash
+./scripts/run_bot.sh
+```
+
+hoặc:
+
+```bash
+python app.py
+```
+
+### Biến môi trường
+
+- `SUNQUANT_MODE` (mặc định: `paper`)
+- `SUNQUANT_SYMBOLS` (mặc định: `BTCUSDT,ETHUSDT`)
+- `SUNQUANT_MAX_DRAWDOWN` (mặc định: `0.15`)
+- `SUNQUANT_RISK_PER_TRADE` (mặc định: `0.01`)
+- `SUNQUANT_EQUITY_USDT` (mặc định: `10000`)
+- `SUNQUANT_EVENT_LOG` (mặc định: `logs/events.jsonl`)
+- `SUNQUANT_TRADE_LOG` (mặc định: `logs/trades.csv`)
+
+## 5) Lộ trình phase 2
+
+- Cắm Binance REST/WS thật với retry/backoff + auth signing.
+- Thêm idempotency key và order reconciliation loop.
+- Thêm integration tests cho multi-symbol + chaos tests API failure.
+- Thêm supervisor/systemd + healthcheck endpoint để chạy 24/7.
 
EOF
)
