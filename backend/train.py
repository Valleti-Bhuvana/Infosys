"""
train.py - Model Training Script
Trains XGBoost models for 10 Indian stocks and saves them as .pkl files.
Features used: Ret, RSI, MA20, MA50, BB_Upper, BB_Lower, MACD
These same features will be used during prediction in the live scheduler.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import pickle
import os
from xgboost import XGBClassifier
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODEL_DIR, exist_ok=True)

STOCKS = [
    "RELIANCE.NS", "HDFCBANK.NS", "TCS.NS", "INFY.NS", "ICICIBANK.NS",
    "SBIN.NS", "BHARTIARTL.NS", "BAJFINANCE.NS", "HINDUNILVR.NS", "LT.NS"
]

def compute_features(df):
    """Compute technical indicator features - MUST match prediction features."""
    df = df.copy()
    df['Ret'] = df['Close'].pct_change()

    # RSI
    delta = df['Close'].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = -delta.clip(upper=0).rolling(14).mean()
    rs = gain / (loss + 1e-10)
    df['RSI'] = 100 - (100 / (1 + rs))

    # Moving Averages
    df['MA20'] = df['Close'].rolling(20).mean()
    df['MA50'] = df['Close'].rolling(50).mean()
    df['MA_Ratio'] = df['MA20'] / (df['MA50'] + 1e-10)

    # Bollinger Bands
    std20 = df['Close'].rolling(20).std()
    df['BB_Upper'] = df['MA20'] + 2 * std20
    df['BB_Lower'] = df['MA20'] - 2 * std20
    df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / (df['MA20'] + 1e-10)
    df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'] + 1e-10)

    # MACD
    ema12 = df['Close'].ewm(span=12, adjust=False).mean()
    ema26 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = ema12 - ema26
    df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

    # Volume ratio
    df['Vol_Ratio'] = df['Volume'] / (df['Volume'].rolling(20).mean() + 1e-10)

    # Momentum
    df['Mom5'] = df['Close'] / (df['Close'].shift(5) + 1e-10) - 1
    df['Mom10'] = df['Close'] / (df['Close'].shift(10) + 1e-10) - 1

    return df

FEATURES = [
    'Ret', 'RSI', 'MA_Ratio', 'BB_Width', 'BB_Position',
    'MACD_Hist', 'Vol_Ratio', 'Mom5', 'Mom10'
]

def train_model(ticker):
    print(f"\n[*] Training model for: {ticker}")
    df = yf.download(ticker, start="2015-01-01", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = compute_features(df)

    # Target: will price be higher 3 days from now?
    df['Target'] = (df['Close'].shift(-3) > df['Close']).astype(int)
    df.dropna(inplace=True)

    X = df[FEATURES]
    y = df['Target']

    split = int(len(df) * 0.85)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    scaler = RobustScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    model = XGBClassifier(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        tree_method='hist',
        eval_metric='logloss',
        random_state=42
    )
    model.fit(X_train_s, y_train, eval_set=[(X_test_s, y_test)], verbose=False)

    preds = model.predict(X_test_s)
    acc = accuracy_score(y_test, preds)
    print(f"  [OK] {ticker}: Accuracy = {acc*100:.2f}%")

    # Save model and scaler together
    bundle = {"model": model, "scaler": scaler, "features": FEATURES, "accuracy": acc}
    path = os.path.join(MODEL_DIR, f"{ticker.replace('.', '_')}.pkl")
    with open(path, "wb") as f:
        pickle.dump(bundle, f)
    print(f"  [SAVED] {path}")
    return acc

if __name__ == "__main__":
    print("[START] Starting model training for all 10 stocks...")
    results = {}
    for ticker in STOCKS:
        try:
            acc = train_model(ticker)
            results[ticker] = acc
        except Exception as e:
            print(f"  [ERROR] training {ticker}: {e}")
    print("\n[SUMMARY] Training Results:")
    for ticker, acc in results.items():
        print(f"  {ticker}: {acc*100:.2f}%")
    print("\nAll models saved to 'models/' directory.")
