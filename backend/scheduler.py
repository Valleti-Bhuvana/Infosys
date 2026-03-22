"""
scheduler.py - Background Automation Engine
Runs every 15 minutes: fetches data, runs predictions, sends email alerts.
In production deploy this alongside app.py in the cloud (Render, Railway, etc.)
"""

import logging
import smtplib
import json
import os
import sys
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler

# Add parent dir so we can import from app.py
sys.path.insert(0, str(Path(__file__).parent))
from app import get_all_predictions, STOCKS, load_subscribers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Path(__file__).parent / "scheduler.log")
    ]
)
logger = logging.getLogger(__name__)

# ─── Email Config ────────────────────────────────────────────────────────────
# Fill in your Gmail credentials here (use App Password for Gmail)
EMAIL_SENDER = os.getenv("ALERT_EMAIL", "your_gmail@gmail.com")
EMAIL_PASSWORD = os.getenv("ALERT_PASSWORD", "your_app_password")

def send_email(to_email: str, subject: str, body_html: str):
    """Send email alert to subscriber."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = EMAIL_SENDER
        msg["To"] = to_email
        msg.attach(MIMEText(body_html, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, to_email, msg.as_string())
        logger.info(f"✅ Email sent to {to_email}: {subject}")
    except Exception as e:
        logger.error(f"❌ Failed to send email to {to_email}: {e}")

def build_alert_email(signals: list[dict]) -> str:
    """Build a nicely formatted HTML email with stock signals."""
    rows = ""
    for s in signals:
        color = "#00ff88" if s["signal"] == "BUY" else "#ff4444" if s["signal"] == "SELL" else "#f0c040"
        rows += f"""
        <tr>
          <td style="padding:10px;color:#fff;font-weight:bold;">{s['name']}</td>
          <td style="padding:10px;color:#aaa;">{s['ticker']}</td>
          <td style="padding:10px;color:#f0f0f0;">₹{s['price']:.2f}</td>
          <td style="padding:10px;color:{color};font-weight:bold;font-size:16px;">{s['signal']}</td>
          <td style="padding:10px;color:#aaa;">{s['confidence']*100:.1f}%</td>
        </tr>"""

    return f"""
    <html><body style="background:#0a0a0f;font-family:sans-serif;margin:0;padding:20px;">
    <div style="max-width:600px;margin:0 auto;background:#13131f;border-radius:12px;overflow:hidden;">
      <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:24px 28px;">
        <h1 style="margin:0;color:#fff;font-size:22px;">📈 AI Stock Signal Alert</h1>
        <p style="margin:6px 0 0;color:#e0d9ff;font-size:13px;">{datetime.now().strftime('%B %d, %Y %I:%M %p IST')}</p>
      </div>
      <div style="padding:24px;">
        <p style="color:#aaa;font-size:13px;">The following signals have been detected by our AI model:</p>
        <table style="width:100%;border-collapse:collapse;">
          <tr style="background:#1e1e2e;">
            <th style="padding:10px;color:#7c7c9a;text-align:left;">Company</th>
            <th style="padding:10px;color:#7c7c9a;text-align:left;">Ticker</th>
            <th style="padding:10px;color:#7c7c9a;text-align:left;">Price</th>
            <th style="padding:10px;color:#7c7c9a;text-align:left;">Signal</th>
            <th style="padding:10px;color:#7c7c9a;text-align:left;">Confidence</th>
          </tr>
          {rows}
        </table>
        <p style="color:#555;font-size:11px;margin-top:20px;">
          ⚠️ This is an AI-generated signal and not financial advice. Always do your own research.
        </p>
        <p style="color:#444;font-size:11px;">To unsubscribe, contact support.</p>
      </div>
    </div></body></html>"""

# ─── Main Job ─────────────────────────────────────────────────────────────────

def run_prediction_job():
    logger.info("=" * 60)
    logger.info(f"🔄 Running prediction job at {datetime.now()}")

    predictions = get_all_predictions()
    subscribers = load_subscribers()

    logger.info(f"📊 Predictions fetched for {len(predictions)} stocks")
    logger.info(f"👥 Found {len(subscribers)} subscribers")

    for email, sub_data in subscribers.items():
        subscribed_stocks = sub_data.get("stocks", list(STOCKS.keys()))

        # Filter to actionable signals only (BUY or SELL)
        alerts = [
            pred for ticker, pred in predictions.items()
            if ticker in subscribed_stocks and pred["signal"] in ("BUY", "SELL")
        ]

        if alerts:
            body = build_alert_email(alerts)
            send_email(
                to_email=email,
                subject=f"🚨 AI Stock Alert: {len(alerts)} Signal(s) Detected",
                body_html=body
            )
        else:
            logger.info(f"  ℹ️ No actionable signals for {email}, skipping email.")

    logger.info("✅ Job completed.\n")

# ─── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logger.info("🚀 Background Scheduler starting...")
    logger.info("⏱️  Will run every 15 minutes.")

    # Run once immediately on startup
    run_prediction_job()

    scheduler = BlockingScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(run_prediction_job, "interval", minutes=15, id="prediction_job")
    logger.info("📅 Scheduler started. Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("🛑 Scheduler stopped.")
