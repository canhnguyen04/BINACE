 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/alert_ai/anomaly_detector.py b/alert_ai/anomaly_detector.py
new file mode 100644
index 0000000000000000000000000000000000000000..acf8be177a8a64b6e8e8515467e95be837f3b4c1
--- /dev/null
+++ b/alert_ai/anomaly_detector.py
@@ -0,0 +1,8 @@
+class AnomalyDetector:
+    def detect(self, metrics: dict) -> list[str]:
+        alerts: list[str] = []
+        if metrics.get("slippage_bps", 0.0) > 25:
+            alerts.append("high_slippage")
+        if metrics.get("drawdown", 0.0) > 0.1:
+            alerts.append("drawdown_warning")
+        return alerts
 
EOF
)
