import torch
from toto2 import Toto2Model

class TotoPredictor:
    def __init__(self):
        print("Завантаження моделі Toto 2.0...")
        self.device = torch.device("cpu")
        self.model = Toto2Model.from_pretrained("Datadog/Toto-2.0-22m")
        self.model = self.model.to(self.device).eval()
        print("Модель Toto успішно завантажена!")

    def predict(self, historical_prices, prediction_length=5):
        original_length = len(historical_prices)
        remainder = original_length % 32
        if remainder != 0:
            historical_prices = historical_prices[remainder:]
        target = torch.tensor(historical_prices, dtype=torch.float32, device=self.device).reshape(1, 1, -1)
        target_mask = torch.ones_like(target, dtype=torch.bool)
        series_ids = torch.zeros((1, 1), dtype=torch.long, device=self.device)
        with torch.inference_mode():
            forecast = self.model.forecast(
                {
                    "target": target,
                    "target_mask": target_mask,
                    "series_ids": series_ids
                },
                horizon=prediction_length,
                decode_block_size=None,
                has_missing_values=False
            )
        predictions = forecast[4, 0, 0, :].cpu().tolist()
        return predictions