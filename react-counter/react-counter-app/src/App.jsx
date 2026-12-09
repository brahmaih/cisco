import { useState } from 'react'
import './App.css'

function App() {
  const [count, setCount] = useState(0)

  return (
    <main className="counter-page">
      <section className="counter-panel" aria-labelledby="counter-title">
        <p className="eyebrow">A little arithmetic</p>
        <h1 id="counter-title">Counter</h1>
        <output className="count" aria-live="polite" aria-label="Current count">
          {count}
        </output>
        <div className="controls" aria-label="Counter controls">
          <button
            className="control-button secondary"
            type="button"
            onClick={() => setCount((currentCount) => currentCount - 1)}
            aria-label="Decrease count"
          >
            −
          </button>
          <button
            className="control-button primary"
            type="button"
            onClick={() => setCount((currentCount) => currentCount + 1)}
            aria-label="Increase count"
          >
            +
          </button>
        </div>
        <button
          className="reset-button"
          type="button"
          onClick={() => setCount(0)}
          disabled={count === 0}
        >
          Reset
        </button>
      </section>
    </main>
  )
}

export default App
