from data_manager import DataManager
from chronos_predictor import ChronosPredictor
from toto_predictor import TotoPredictor
import pandas
import matplotlib.pyplot as pyplot
import math
import time
import os

manager = DataManager()
predictors = {
    "Chronos": None,
    "Toto": None
}

def get_predictor(model_name):
    if predictors[model_name] is None:
        if model_name == "Chronos":
            predictors[model_name] = ChronosPredictor()
        else:
            predictors[model_name] = TotoPredictor()

    return predictors[model_name]

while True:
    print("1. Завантажити історичні дані")
    print("2. Прогнозувати вартість акцій")
    print("3. Перевірити точність моделей (Backtesting)")
    print("4. Побудувати графіки")
    print("5. Вихід")
    choice = input("\nОберіть дію: ")

    if choice == "1":
        manager.download_all()

    elif choice == "2":
        print("\nОберіть компанію:")
        companies = list(manager.companies.items())
        for number, (company, ticker) in enumerate(companies, start=1):
            print(f"{number}. {company} ({ticker})")
        try:
            company_choice = int(input("\nВаш вибір: ")) - 1
        except ValueError:
            print("Неправильний вибір")
            continue
        if company_choice < 0 or company_choice >= len(companies):
            print("Неправильний вибір компанії")
            continue
        company, ticker = companies[company_choice]
        print("\nОберіть модель:")
        print("1. Chronos (Amazon)")
        print("2. Toto (Datadog)")
        model_choice = input("\nВаш вибір: ")
        models = {
            "1": "Chronos",
            "2": "Toto"
        }
        if model_choice not in models:
            print("Неправильний вибір моделі")
            continue
        model_name = models[model_choice]
        print("\nОберіть період прогнозування:")
        print("1. 5 торгових днів")
        print("2. 10 торгових днів")
        print("3. 30 торгових днів")
        period_choice = input("\nВаш вибір: ")
        periods = {
            "1": 5,
            "2": 10,
            "3": 30
        }
        if period_choice not in periods:
            print("Неправильний період")
            continue
        prediction_length = periods[period_choice]
        manager.download_data(company, ticker)
        training_data, testing_data, prices, last_date = manager.prepare_data(ticker)
        predictor = get_predictor(model_name)
        predictions = predictor.predict(prices, prediction_length)
        prediction_dates = pandas.bdate_range(
            start=last_date + pandas.Timedelta(days=1),
            periods=prediction_length
        )
        last_price = prices[-1]
        print(f"\nПрогноз для {company} ({ticker})")
        print(f"Модель: {model_name}")
        print(f"Остання фактична ціна: {last_price:.2f} $")
        prediction_data = []
        print("\nРезультати прогнозування:")
        for date, price in zip(prediction_dates, predictions):
            change = price - last_price
            percentage = (change / last_price) * 100
            print(f"\nДата: {date.strftime('%Y-%m-%d')}")
            print(f"Прогнозована ціна: {price:.2f} $")
            print(f"Зміна: {change:+.2f} $")
            print(f"Зміна у відсотках: {percentage:+.2f}%")
            prediction_data.append({
                "Company": company,
                "Ticker": ticker,
                "Model": model_name,
                "Prediction date": last_date.strftime("%Y-%m-%d"),
                "Last actual price": last_price,
                "Forecast date": date.strftime("%Y-%m-%d"),
                "Predicted price": price,
                "Actual price": None,
                "Error": None
            })
        os.makedirs("results", exist_ok=True)
        prediction_file = "results/stock_predictions.csv"
        new_data = pandas.DataFrame(prediction_data)
        if os.path.exists(prediction_file):
            old_data = pandas.read_csv(prediction_file)
            new_data = pandas.concat(
                [old_data, new_data],
                ignore_index=True
            )
        new_data.to_csv(prediction_file, index=False)
        print("\nПрогнози збережено у stock_predictions.csv")
    elif choice == "3":
        results = []
        for company, ticker in manager.companies.items():
            manager.download_data(company, ticker)
            training_data, testing_data, prices, last_date = manager.prepare_data(ticker)
            if len(testing_data) < 30:
                print(f"\nНедостатньо тестових даних для {company}")
                continue
            actual_prices = testing_data[:30]
            for model_name in ["Chronos", "Toto"]:
                print(f"\nПеревірка {model_name} для {company}...")
                predictor = get_predictor(model_name)
                start_time = time.perf_counter()
                predictions = predictor.predict(training_data, 30)
                execution_time = time.perf_counter() - start_time
                errors = [
                    predicted - actual
                    for predicted, actual in zip(predictions, actual_prices)
                ]
                mae = sum(abs(error) for error in errors) / len(errors)
                rmse = math.sqrt(
                    sum(error ** 2 for error in errors) / len(errors)
                )
                mape = sum(
                    abs(error / actual) * 100
                    for error, actual in zip(errors, actual_prices)
                    if actual != 0
                ) / len(errors)
                results.append({
                    "Company": company,
                    "Ticker": ticker,
                    "Model": model_name,
                    "MAE": mae,
                    "RMSE": rmse,
                    "MAPE": mape,
                    "Execution time (seconds)": execution_time
                })
                print(f"MAE: {mae:.4f}")
                print(f"RMSE: {rmse:.4f}")
                print(f"MAPE: {mape:.2f}%")
                print(f"Час виконання: {execution_time:.4f} с")
        os.makedirs("results", exist_ok=True)
        results_data = pandas.DataFrame(results)
        results_data.to_csv("results/backtest_results.csv", index=False)
        if not results_data.empty:
            comparison = results_data.groupby("Model")[
                ["MAE", "RMSE", "MAPE", "Execution time (seconds)"]
            ].mean().reset_index()
            comparison.to_csv(
                "results/model_comparison.csv",
                index=False
            )
            print("\nПорівняння моделей:")
            print(comparison.to_string(index=False))
        print("\nРезультати збережено:")
        print("backtest_results.csv")
        print("model_comparison.csv")
    elif choice == "4":
        os.makedirs("plots", exist_ok=True)
        for company, ticker in manager.companies.items():
            print(f"\nСтворення графіків для {company}...")
            manager.download_data(company, ticker)
            data = pandas.read_csv(f"data/{ticker}.csv")
            data["Date"] = pandas.to_datetime(data["Date"], utc=True)
            data = data.sort_values("Date")
            dates = data["Date"]
            prices = data["Close"].tolist()
            history_dates = dates.iloc[-180:]
            history_prices = prices[-180:]
            prediction_dates = pandas.bdate_range(
                start=dates.iloc[-1] + pandas.Timedelta(days=1),
                periods=30
            )
            chronos_predictions = get_predictor("Chronos").predict(
                prices, 30
            )
            toto_predictions = get_predictor("Toto").predict(
                prices, 30
            )
            pyplot.figure(figsize=(12, 6))
            pyplot.plot(history_dates, history_prices)
            pyplot.title(f"{company} — Історичні ціни")
            pyplot.xlabel("Дата")
            pyplot.ylabel("Ціна ($)")
            pyplot.grid()
            pyplot.tight_layout()
            pyplot.savefig(f"plots/{ticker}_history.png")
            pyplot.close()
            for model_name, predictions in [
                ("Chronos", chronos_predictions),
                ("Toto", toto_predictions)
            ]:
                pyplot.figure(figsize=(12, 6))
                pyplot.plot(
                    prediction_dates,
                    predictions,
                    marker="o"
                )
                pyplot.title(f"{company} — Прогноз {model_name}")
                pyplot.xlabel("Дата")
                pyplot.ylabel("Прогнозована ціна ($)")
                pyplot.grid()
                pyplot.tight_layout()
                pyplot.savefig(
                    f"plots/{ticker}_{model_name.lower()}_forecast.png"
                )
                pyplot.close()
            pyplot.figure(figsize=(12, 6))
            pyplot.plot(
                history_dates,
                history_prices,
                label="Історичні ціни"
            )
            pyplot.plot(
                prediction_dates,
                chronos_predictions,
                marker="o",
                label="Chronos"
            )
            pyplot.plot(
                prediction_dates,
                toto_predictions,
                marker="o",
                label="Toto"
            )
            pyplot.axvline(
                x=prediction_dates[0],
                linestyle="--",
                label="Початок прогнозу"
            )
            pyplot.title(f"{company} — Порівняння прогнозів")
            pyplot.xlabel("Дата")
            pyplot.ylabel("Ціна ($)")
            pyplot.legend()
            pyplot.grid()
            pyplot.tight_layout()
            pyplot.savefig(f"plots/{ticker}_comparison.png")
            pyplot.close()
            print(f"Графіки для {company} збережено!")
        print("\nУсі графіки збережено у папці plots")
    elif choice == "5":
        print("\nЗавершення роботи програми.")
        break
    else:
        print("\nНеправильний вибір. Спробуйте ще раз.")
