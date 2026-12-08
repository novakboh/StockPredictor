import os
import pandas
from fastapi.middleware.cors import CORSMiddleware
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from data_manager import DataManager
from chronos_predictor import ChronosPredictor
from toto_predictor import TotoPredictor

app = FastAPI(
    title="AI Stock Predictor API",
    description="API для прогнозування вартості акцій за допомогою AI-моделей",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
data_manager = DataManager()
predictors = {
    "Chronos": None,
    "Toto": None
}

class ForecastRequest(BaseModel):
    ticker: str
    model: Literal["Chronos", "Toto"]
    horizon: Literal[5, 10, 30] = 5

def get_predictor(model_name):
    if predictors[model_name] is None:
        if model_name == "Chronos":
            predictors[model_name] = ChronosPredictor()
        else:
            predictors[model_name] = TotoPredictor()
    return predictors[model_name]

@app.get("/")
def home():
    return {
        "message": "AI Stock Predictor API is running",
        "documentation": "/docs"
    }

@app.get("/companies")
def get_companies():
    return [
        {
            "company": company,
            "ticker": ticker
        }
        for company, ticker in data_manager.companies.items()
    ]

@app.post("/download")
def download_data():
    data_manager.download_all()
    return {
        "message": "Historical data downloaded successfully"
    }

@app.post("/forecast")
def forecast(request: ForecastRequest):
    ticker = request.ticker.upper()
    companies = {
        ticker: company
        for company, ticker in data_manager.companies.items()
    }
    if ticker not in companies:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )
    file_path = f"data/{ticker}.csv"
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="Historical data not found. Download data first."
        )
    try:
        _, _, prices, last_date = data_manager.prepare_data(ticker)
        predictor = get_predictor(request.model)
        predictions = predictor.predict(
            prices,
            prediction_length=request.horizon
        )
        dates = pandas.bdate_range(
            start=last_date + pandas.Timedelta(days=1),
            periods=request.horizon
        )
        results = [
            {
                "date": date.strftime("%Y-%m-%d"),
                "predicted_price": round(float(price), 2)
            }
            for date, price in zip(dates, predictions)
        ]
        return {
            "company": companies[ticker],
            "ticker": ticker,
            "model": request.model,
            "last_actual_price": round(float(prices[-1]), 2),
            "last_date": last_date.strftime("%Y-%m-%d"),
            "forecast": results
        }
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )