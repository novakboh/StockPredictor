import yfinance
import pandas
import os

class DataManager:
    def __init__(self):
        self.companies = {"Apple": "AAPL", "Microsoft": "MSFT", "NVIDIA": "NVDA"}
        os.makedirs("data", exist_ok=True)

    def download_data(self, company, ticker):
        print(f"Завантаження даних {company}...")
        stock = yfinance.Ticker(ticker)
        data = stock.history(period="2y", interval="1d", auto_adjust=False)
        if data.empty:
            print(f"Не вдалося отримати дані {company}")
            return
        data = data.reset_index()
        data = data[["Date", "Open", "High", "Low", "Close", "Volume"]]
        data = data.sort_values("Date")
        data = data.dropna()
        data.to_csv(f"data/{ticker}.csv", index=False)
        print(f"Збережено {len(data)} записів для {company}")

    def download_all(self):
        for company, ticker in self.companies.items():
            self.download_data(company, ticker)

    def prepare_data(self, ticker):
        data = pandas.read_csv(f"data/{ticker}.csv")
        data["Date"] = pandas.to_datetime(data["Date"], utc=True)
        data = data.sort_values("Date")
        data = data.dropna(subset=["Close"])
        prices = data["Close"].tolist()
        last_date = data["Date"].iloc[-1]
        split_index = int(len(prices) * 0.8)
        training_data = prices[:split_index]
        testing_data = prices[split_index:]
        print(f"\n{ticker}:")
        print(f"Усього записів: {len(prices)}")
        print(f"Навчальних записів: {len(training_data)}")
        print(f"Тестових записів: {len(testing_data)}")
        return training_data, testing_data, prices, last_date