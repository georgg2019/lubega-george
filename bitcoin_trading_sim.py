import pandas as pd
import numpy as np

def simulate_bitcoin_price(days=60, start_price=60000, mu=0.005, sigma=0.04):
    """
    Simulates Bitcoin price using Geometric Brownian Motion.
    mu: expected daily return
    sigma: daily volatility
    """
    np.random.seed(1)  # For reproducibility
    returns = np.random.normal(mu, sigma, days)
    price_ratios = np.exp(returns)
    prices = [start_price]
    for ratio in price_ratios:
        prices.append(prices[-1] * ratio)

    # We want exactly 60 days of data. The loop above gives 61 (start + 60 changes)
    return prices[:days]

def calculate_moving_averages(df):
    """
    Calculates 7-day and 30-day Moving Averages.
    """
    df['MA7'] = df['Price'].rolling(window=7).mean()
    df['MA30'] = df['Price'].rolling(window=30).mean()
    return df

def simulate_trading(df, initial_balance=10000):
    """
    Implements Golden Cross strategy and tracks portfolio.
    Buy when MA7 > MA30, Sell when MA7 < MA30.
    """
    balance = initial_balance
    btc_held = 0
    df['Action'] = 'Hold'
    df['Portfolio_Value'] = float(initial_balance)

    # We can only start trading when we have both MAs (day 30 onwards)
    for i in range(1, len(df)):
        if pd.isna(df.loc[i, 'MA30']):
            df.loc[i, 'Portfolio_Value'] = balance
            continue

        current_price = df.loc[i, 'Price']
        ma7 = df.loc[i, 'MA7']
        ma30 = df.loc[i, 'MA30']
        prev_ma7 = df.loc[i-1, 'MA7']
        prev_ma30 = df.loc[i-1, 'MA30']

        # Golden Cross: MA7 crosses above MA30
        if ma7 > ma30 and prev_ma7 <= prev_ma30:
            if balance > 0:
                btc_held = balance / current_price
                balance = 0
                df.loc[i, 'Action'] = f'BUY ({btc_held:.4f} BTC)'

        # Death Cross: MA7 crosses below MA30
        elif ma7 < ma30 and prev_ma7 >= prev_ma30:
            if btc_held > 0:
                balance = btc_held * current_price
                btc_held = 0
                df.loc[i, 'Action'] = f'SELL (Value: ${balance:.2f})'

        # Update portfolio value
        df.loc[i, 'Portfolio_Value'] = balance + (btc_held * current_price)

    return df

if __name__ == "__main__":
    # Parameters
    DAYS = 60
    INITIAL_BALANCE = 10000

    # 1. Simulate Price Data
    prices = simulate_bitcoin_price(DAYS)
    df = pd.DataFrame({"Price": prices})

    # 2. Calculate Moving Averages
    df = calculate_moving_averages(df)

    # 3. Run Trading Strategy
    df = simulate_trading(df, INITIAL_BALANCE)

    # 4. Print Daily Ledger
    print("\n--- DAILY TRADING LEDGER ---")
    print(f"{'Day':<5} | {'Price':<10} | {'MA7':<10} | {'MA30':<10} | {'Action':<20} | {'Portfolio Value':<15}")
    print("-" * 85)
    for i in range(len(df)):
        price = df.loc[i, 'Price']
        ma7 = df.loc[i, 'MA7']
        ma30 = df.loc[i, 'MA30']
        action = df.loc[i, 'Action']
        val = df.loc[i, 'Portfolio_Value']

        ma7_str = f"{ma7:.2f}" if not pd.isna(ma7) else "N/A"
        ma30_str = f"{ma30:.2f}" if not pd.isna(ma30) else "N/A"

        print(f"{i:<5} | {price:<10.2f} | {ma7_str:<10} | {ma30_str:<10} | {action:<20} | ${val:<14.2f}")

    # 5. Print Final Performance
    final_value = df.iloc[-1]['Portfolio_Value']
    profit_loss = final_value - INITIAL_BALANCE
    roi = (profit_loss / INITIAL_BALANCE) * 100

    print("\n--- FINAL PORTFOLIO PERFORMANCE ---")
    print(f"Initial Balance: ${INITIAL_BALANCE:.2f}")
    print(f"Final Balance:   ${final_value:.2f}")
    print(f"Profit/Loss:     ${profit_loss:.2f}")
    print(f"Return on Investment: {roi:.2f}%")
