import yfinance as yf
import pandas as pd
import streamlit as st

# ==========================
# Funkcje pomocnicze
# ==========================
def get_fundamentals(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        pe = info.get("trailingPE", None)
        pb = info.get("priceToBook", None)
        roa = info.get("returnOnAssets", None)
        debt_equity = info.get("debtToEquity", None)

        return {
            "Ticker": ticker,
            "C/Z (P/E)": pe,
            "C/WK (P/BV)": pb,
            "ROA": roa,
            "Debt/Equity": debt_equity,
        }
    except Exception as e:
        return {"Ticker": ticker, "Error": str(e)}


def interpret_value(indicator, value):
    if value is None:
        return ("Brak danych", "gray")

    # progi uproszczone – można dopasować wg branży
    if indicator == "C/Z (P/E)":
        if value < 10:
            return ("Kupuj", "green")
        elif 10 <= value <= 20:
            return ("Trzymaj", "orange")
        else:
            return ("Sprzedaj", "red")

    if indicator == "C/WK (P/BV)":
        if value < 1:
            return ("Kupuj", "green")
        elif 1 <= value <= 3:
            return ("Trzymaj", "orange")
        else:
            return ("Sprzedaj", "red")

    if indicator == "ROA":
        if value > 0.1:
            return ("Kupuj", "green")
        elif 0.05 <= value <= 0.1:
            return ("Trzymaj", "orange")
        else:
            return ("Sprzedaj", "red")

    if indicator == "Debt/Equity":
        if value < 50:
            return ("Kupuj", "green")
        elif 50 <= value <= 150:
            return ("Trzymaj", "orange")
        else:
            return ("Sprzedaj", "red")

    return ("Brak danych", "gray")


# ==========================
# Aplikacja Streamlit
# ==========================
st.title("📊 Agent – Analiza fundamentalna spółek giełdowych")

user_input = st.text_area(
    "Podaj tickery spółek oddzielone przecinkami (np. AAPL, MSFT, TSLA)",
    "AAPL, MSFT, TSLA"
)

if st.button("Analizuj"):
    tickers = [t.strip() for t in user_input.split(",") if t.strip()]

    data = []
    for t in tickers:
        data.append(get_fundamentals(t))

    df = pd.DataFrame(data)

    # Dodaj interpretacje i kolory
    signals = []
    for idx, row in df.iterrows():
        signal_summary = []
        colors = []
        for col in ["C/Z (P/E)", "C/WK (P/BV)", "ROA", "Debt/Equity"]:
            decision, color = interpret_value(col, row[col])
            signal_summary.append(f"{col}: {decision}")
            colors.append(color)
        signals.append(", ".join(signal_summary))
    df["Sygnał"] = signals

    st.dataframe(df)
