import os
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import timedelta

# Function to process stock data and generate signals
def play():
    theYear = 2024
    sp500_data_dir = "sp500_stock_data"
    output_file = f"{theYear}_perf.csv"
    plot_dir = "plots"
    
    # Create plot directory if it doesn't exist
    if not os.path.exists(plot_dir):
        os.makedirs(plot_dir)
    
    # List all CSV files in the directory
    all_files = glob.glob(os.path.join(sp500_data_dir, "*.csv"))
    
    # List to store performance data
    performance_data = []
    
    # Process each stock CSV file
    for file in all_files:
        stock_data = pd.read_csv(file)
        
        # Filter data for the year 2024
        stock_data['Date'] = pd.to_datetime(stock_data['Date'])
        stock_data = stock_data[stock_data['Date'].dt.year == theYear]
        
        # Calculate the 100-day moving average of Adjusted Close
        stock_data['100_day_MA'] = stock_data['Adj Close'].rolling(window=100).mean()
        
        # Variables to track buy/sell signals
        buy_date, buy_price, buy_percentage = None, None, None
        sell_date, sell_price, sell_percentage = None, None, None
        days_since_buy = None
        
        # Iterate through the stock data and apply buy/sell logic
        for i in range(100, len(stock_data)):
            current_row = stock_data.iloc[i]
            prev_row = stock_data.iloc[i-1]
            
            # Buy signal: Adjusted Close is at least 30% below the 100-day moving average
            if buy_date is None and current_row['Adj Close'] <= 0.7 * current_row['100_day_MA']:
                buy_date = current_row['Date']
                buy_price = current_row['Adj Close']
                buy_percentage = ((current_row['100_day_MA'] - current_row['Adj Close']) / current_row['100_day_MA']) * 100
                days_since_buy = 0
            
            # Sell signal: One of the sell conditions is met
            elif buy_date is not None:
                # Sell if adjusted close is above the 100-day moving average
                if current_row['Adj Close'] > current_row['100_day_MA']:
                    sell_date = current_row['Date']
                    sell_price = current_row['Adj Close']
                    sell_percentage = ((sell_price - buy_price) / buy_price) * 100
                    days_between = (sell_date - buy_date).days
                    performance_data.append({
                        'Ticker': current_row['Ticker'],
                        'Buy Date': buy_date,
                        'Buy Price': buy_price,
                        'Adjusted Close % Below MA': buy_percentage,
                        'Sell Price': sell_price,
                        'Sell Date': sell_date,
                        'Percentage Gain': sell_percentage,
                        'Days Between': days_between
                    })
                    buy_date, buy_price, buy_percentage = None, None, None
                    days_since_buy = None
                
                # Sell if more than 40 trading days have passed
                elif days_since_buy >= 40:
                    sell_date = current_row['Date']
                    sell_price = current_row['Adj Close']
                    sell_percentage = ((sell_price - buy_price) / buy_price) * 100
                    days_between = (sell_date - buy_date).days
                    performance_data.append({
                        'Ticker': current_row['Ticker'],
                        'Buy Date': buy_date,
                        'Buy Price': buy_price,
                        'Adjusted Close % Below MA': buy_percentage,
                        'Sell Price': sell_price,
                        'Sell Date': sell_date,
                        'Percentage Gain': sell_percentage,
                        'Days Between': days_between
                    })
                    buy_date, buy_price, buy_percentage = None, None, None
                    days_since_buy = None

                # Sell if we reach the end of the year
                elif current_row['Date'].year == theYear and current_row['Date'].month == 12 and current_row['Date'].day == 31:
                    sell_date = current_row['Date']
                    sell_price = current_row['Adj Close']
                    sell_percentage = ((sell_price - buy_price) / buy_price) * 100
                    days_between = (sell_date - buy_date).days
                    performance_data.append({
                        'Ticker': current_row['Ticker'],
                        'Buy Date': buy_date,
                        'Buy Price': buy_price,
                        'Adjusted Close % Below MA': buy_percentage,
                        'Sell Price': sell_price,
                        'Sell Date': sell_date,
                        'Percentage Gain': sell_percentage,
                        'Days Between': days_between
                    })
                    buy_date, buy_price, buy_percentage = None, None, None
                    days_since_buy = None
            
            # Increment days since buy
            if buy_date is not None:
                days_since_buy += 1
        
        # If there are performance results, create the plot
        if len(performance_data) > 0:
            stock_data.set_index('Date', inplace=True)
            plt.figure(figsize=(10, 6))
            plt.plot(stock_data['Adj Close'], label="Adjusted Close", color='blue')
            plt.plot(stock_data['100_day_MA'], label="100-Day MA", color='orange')

            # Plot Buy/Sell signals
            for signal in performance_data:
                if signal['Ticker'] == current_row['Ticker']:
                    plt.axvline(x=signal['Buy Date'], color='green', linestyle='--', label="Buy Signal")
                    plt.axvline(x=signal['Sell Date'], color='red', linestyle='--', label="Sell Signal")
            
            plt.title(f"Stock Performance for {current_row['Ticker']} in {theYear}")
            plt.legend()
            plt.savefig(f"{plot_dir}/{current_row['Ticker']}_performance.png")
            plt.close()

    # Create DataFrame from performance data
    performance_df = pd.DataFrame(performance_data)
    
    # Sort by Buy Date
    performance_df.sort_values(by="Buy Date", inplace=True)
    
    # Save to CSV
    performance_df.to_csv(output_file, index=False)

    # Print version of GPT used for creating the code
    print("Code generated using GPT-4")


