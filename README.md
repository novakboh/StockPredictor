# AI Stock Predictor

Програма для прогнозування вартості акцій за допомогою моделей штучного інтелекту.

## Використані моделі

- [Chronos-Bolt-Small (Amazon)](https://huggingface.co/amazon/chronos-bolt-small)
- [Toto 2.0 (Datadog)](https://huggingface.co/Datadog/Toto-2.0-22m)

## Можливості

- Завантаження історичних даних акцій Apple, Microsoft та NVIDIA.
- Прогнозування вартості акцій на 5, 10 та 30 торгових днів.
- Побудова графіків історичних цін і прогнозів.
- Перевірка точності моделей за допомогою Backtesting.
- Порівняння моделей за MAE, RMSE, MAPE та часом виконання.
- Збереження результатів у CSV.

## Результати порівняння

| Модель | MAE | RMSE | MAPE | Час виконання |
|---|---:|---:|---:|---:|
| Chronos | 34.73 | 39.18 | 9.28% | 0.0519 с |
| Toto | **28.52** | **32.53** | **7.42%** | 0.0541 с |

**Висновок:** Toto продемонструвала кращу точність прогнозування, тоді як Chronos має незначну перевагу у швидкості виконання.

## Структура проєкту

```text
StockPredictor/
│
├── data/
│   ├── AAPL.csv
│   ├── MSFT.csv
│   └── NVDA.csv
│
├── plots/
│   └── графіки прогнозування
│
├── main.py
├── data_manager.py
├── chronos_predictor.py
├── toto_predictor.py
│
├── stock_predictions.csv
├── backtest_results.csv
├── model_comparison.csv
└── README.md
```

## Використані технології

- Python
- PyTorch
- Hugging Face
- Chronos
- Toto
- Pandas
- Matplotlib
- yfinance