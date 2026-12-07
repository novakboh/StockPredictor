import torch
from chronos import BaseChronosPipeline

class ChronosPredictor:
    def __init__(self):
        print("Завантаження моделі Chronos...")
        self.model = BaseChronosPipeline.from_pretrained("amazon/chronos-bolt-small", device_map="cpu")
        print("Модель успішно завантажена!")

    def predict(self, historical_prices, prediction_length=5):
        context = torch.tensor(historical_prices, dtype=torch.float32)
        forecast = self.model.predict(context, prediction_length=prediction_length)
        predictions = forecast[0, 4, :].tolist()
        return predictions