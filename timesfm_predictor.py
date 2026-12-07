import numpy
import timesfm

class TimesFMPredictor:
    def __init__(self):
        print("Завантаження моделі TimesFM...")
        self.model = timesfm.TimesFM_2p5_200M_torch.from_pretrained("google/timesfm-2.5-200m-pytorch", torch_compile=False)
        self.model.compile(
            timesfm.ForecastConfig(
                max_context=512,
                max_horizon=30,
                normalize_inputs=True,
                per_core_batch_size=1,
                use_continuous_quantile_head=False
            )
        )
        print("Модель успішно завантажена!")

    def predict(self, historical_prices, prediction_length=5):
        historical_prices = numpy.asarray(historical_prices, dtype=numpy.float32)
        point_forecast, quantile_forecast = self.model.forecast(horizon=prediction_length, inputs=[historical_prices])
        predictions = point_forecast[0].tolist()
        return predictions