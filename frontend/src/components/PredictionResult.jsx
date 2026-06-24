import React from 'react'
import './PredictionResult.css'

function PredictionResult({ result }) {
  const { prediction, confidence, real_probability, fake_probability, explanation } = result
  const isPredictionFake = prediction === 'FAKE'

  return (
    <div className={`prediction-result ${isPredictionFake ? 'fake' : 'real'}`}>
      <div className="result-header">
        <div className="result-badge">
          {isPredictionFake ? '⚠️ FAKE NEWS' : '✅ LIKELY REAL'}
        </div>
        <div className="confidence">
          Confidence: <strong>{confidence.toFixed(1)}%</strong>
        </div>
      </div>

      <div className="confidence-chart">
        <div className="chart-item">
          <div className="label">FAKE</div>
          <div className="bar-row">
            <div className="bar-container">
              <div
                className="bar fake-bar"
                style={{ width: `${Math.min(fake_probability, 100)}%` }}
              >
                {fake_probability > 0.1 && (
                  <span>{Math.min(fake_probability, 100).toFixed(1)}%</span>
                )}
              </div>
            </div>
            <div className="bar-value">{Math.min(fake_probability, 100).toFixed(1)}%</div>
          </div>
        </div>

        <div className="chart-item">
          <div className="label">REAL</div>
          <div className="bar-row">
            <div className="bar-container">
              <div
                className="bar real-bar"
                style={{ width: `${Math.min(real_probability, 100)}%` }}
              >
                {real_probability > 0.1 && (
                  <span>{Math.min(real_probability, 100).toFixed(1)}%</span>
                )}
              </div>
            </div>
            <div className="bar-value">{Math.min(real_probability, 100).toFixed(1)}%</div>
          </div>
        </div>
      </div>

      <div className="explanation">
        <h3>📝 Analysis:</h3>
        <p>{explanation}</p>
      </div>
    </div>
  )
}

export default PredictionResult
