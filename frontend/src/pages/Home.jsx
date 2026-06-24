import React, { useState } from 'react'
import PredictionResult from '../components/PredictionResult'
import './Home.css'

function Home() {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handlePredict = async () => {
    if (!text.trim()) {
      setError('Please enter some news text')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text }),
      })

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`)
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err.message || 'Failed to get prediction')
      console.error('Prediction error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setText('')
    setResult(null)
    setError(null)
  }

  return (
    <div className="home">
      <div className="container">
        <div className="header">
          <h1>
            <span className="title-icon">🔍</span>
            <span className="title-plain">Fake News</span>
            <span className="title-gradient"> Detector</span>
          </h1>
          <p>AI-powered detection using XLM-RoBERTa and Grok</p>
        </div>

        <div className="input-section">
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste your news article here..."
            rows="8"
            disabled={loading}
          />

          <div className="button-group">
            <button
              onClick={handlePredict}
              disabled={loading || !text.trim()}
              className="btn btn-primary"
            >
              {loading ? 'Analyzing...' : 'Analyze News'}
            </button>
            <button
              onClick={handleClear}
              disabled={loading}
              className="btn btn-secondary"
            >
              Clear
            </button>
          </div>
        </div>

        {error && (
          <div className="error-message">
            ❌ Error: {error}
          </div>
        )}

        {result && (
          <PredictionResult result={result} />
        )}

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Analyzing your news article...</p>
          </div>
        )}

        <div className="footer">
          © 2026 Fake News Detector | Created by Rishika
        </div>
      </div>
    </div>
  )
}

export default Home
