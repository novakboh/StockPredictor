import { useEffect, useState, type FormEvent } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

type Company = {
  company: string
  ticker: string
}

type ForecastResult = {
  company: string
  ticker: string
  model: string
  last_actual_price: number
  last_date: string
  forecast: {
    date: string
    predicted_price: number
  }[]
}

function App() {
  const [companies, setCompanies] = useState<Company[]>([])
  const [ticker, setTicker] = useState('AAPL')
  const [model, setModel] = useState<'Chronos' | 'Toto'>('Chronos')
  const [horizon, setHorizon] = useState(5)
  const [result, setResult] = useState<ForecastResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadCompanies() {
      try {
        const response = await fetch(`${API_URL}/companies`)

        if (!response.ok) {
          throw new Error('Не вдалося отримати список компаній')
        }

        const data: Company[] = await response.json()

        setCompanies(data)

        if (data.length > 0) {
          setTicker(data[0].ticker)
        }
      } catch {
        setError('Не вдалося підключитися до сервера')
      }
    }

    loadCompanies()
  }, [])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(`${API_URL}/forecast`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ticker,
          model,
          horizon,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Помилка прогнозування')
      }

      setResult(data)
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : 'Не вдалося отримати прогноз'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="app">
      <section className="main-content">
        <div className="intro">
          <h1>Прогнозування акцій</h1>
        </div>

        <form className="forecast-card" onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="company">Компанія</label>
            <select
              id="company"
              value={ticker}
              onChange={(event) => setTicker(event.target.value)}
              disabled={companies.length === 0}
            >
              {companies.map((company) => (
                <option key={company.ticker} value={company.ticker}>
                  {company.company} ({company.ticker})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label>Модель прогнозування</label>
            <div className="model-options">
              <button
                type="button"
                className={`model-option ${model === 'Chronos' ? 'active' : ''}`}
                onClick={() => setModel('Chronos')}
              >
                <span className="model-name">Chronos</span>
                <span className="model-description">Amazon</span>
              </button>

              <button
                type="button"
                className={`model-option ${model === 'Toto' ? 'active' : ''}`}
                onClick={() => setModel('Toto')}
              >
                <span className="model-name">Toto</span>
                <span className="model-description">Datadog</span>
              </button>
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="horizon">Горизонт прогнозування</label>
            <select
              id="horizon"
              value={horizon}
              onChange={(event) => setHorizon(Number(event.target.value))}
            >
              <option value={5}>5 днів</option>
              <option value={10}>10 днів</option>
              <option value={30}>30 днів</option>
            </select>
          </div>

          <button
            type="submit"
            className="submit-button"
            disabled={loading || companies.length === 0}
          >
            {loading ? 'Виконується прогнозування...' : 'Отримати прогноз'}
            {!loading && <span>→</span>}
          </button>

          <div className="result-section">
            <div className="result-heading">
              <h2>Результат прогнозування</h2>
              <span className="result-status">
                {loading ? 'Обробка' : result ? 'Готово' : 'Очікування'}
              </span>
            </div>

            {error ? (
              <div className="result-message">{error}</div>
            ) : result ? (
              <div className="result-message">
                <p><strong>{result.company} ({result.ticker})</strong></p>
                <p>Модель: {result.model}</p>
                <p>Остання фактична ціна: ${result.last_actual_price}</p>
                <p>Дата останніх даних: {result.last_date}</p>

                <table className="forecast-table">
                  <thead>
                    <tr>
                      <th>Дата</th>
                      <th>Прогнозована ціна</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.forecast.map((item) => (
                      <tr key={item.date}>
                        <td>{item.date}</td>
                        <td>${item.predicted_price.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="result-placeholder">
                <p>Тут з'являться результати прогнозування</p>
                <span>Оберіть параметри та запустіть прогноз</span>
              </div>
            )}
          </div>
        </form>
      </section>
    </main>
  )
}

export default App