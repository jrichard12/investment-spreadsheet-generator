import { useMemo } from 'react'
import InvestmentForm from './components/InvestmentForm'
import './App.css'

function App() {
  const isEmbedded = useMemo(() => {
    const params = new URLSearchParams(window.location.search)
    return params.has('embed')
  }, [])

  return (
    <div className={isEmbedded ? undefined : 'app'}>
      {!isEmbedded && (
        <div className="header">
          <h1>Investment Spreadsheet Generator</h1>
        </div>
      )}
      <InvestmentForm isEmbedded={isEmbedded} />
    </div>
  )
}

export default App
