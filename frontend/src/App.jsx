import { Routes, Route, Link } from 'react-router-dom'
import ConvertPage from './pages/ConvertPage.jsx'
import JobsPage from './pages/JobsPage.jsx'

function App() {
  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">
          <Link to="/">LegalDoc Converter</Link>
        </div>
        <div className="nav-links">
          <Link to="/">Convert</Link>
          <Link to="/jobs">History</Link>
        </div>
      </nav>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<ConvertPage />} />
          <Route path="/jobs" element={<JobsPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
