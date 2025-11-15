import React from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom'
import Playground from './pages/Playground'
import Analytics from './pages/Analytics'
import Models from './pages/Models'
import RoutingInsights from './pages/RoutingInsights'
import './App.css'

function Navigation() {
  const location = useLocation()

  const isActive = (path) => location.pathname === path

  return (
    <nav className="sidebar">
      <div className="logo">
        <h1>⚡ Nexus</h1>
        <p>Multi-LLM Router</p>
      </div>

      <div className="nav-links">
        <Link
          to="/"
          className={`nav-link ${isActive('/') ? 'active' : ''}`}
        >
          <span className="icon">🎮</span>
          Playground
        </Link>
        <Link
          to="/analytics"
          className={`nav-link ${isActive('/analytics') ? 'active' : ''}`}
        >
          <span className="icon">📊</span>
          Analytics
        </Link>
        <Link
          to="/models"
          className={`nav-link ${isActive('/models') ? 'active' : ''}`}
        >
          <span className="icon">🤖</span>
          Models
        </Link>
        <Link
          to="/insights"
          className={`nav-link ${isActive('/insights') ? 'active' : ''}`}
        >
          <span className="icon">🔍</span>
          Routing Insights
        </Link>
      </div>

      <div className="sidebar-footer">
        <p>v1.0.0</p>
      </div>
    </nav>
  )
}

function App() {
  return (
    <Router>
      <div className="app">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Playground />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/models" element={<Models />} />
            <Route path="/insights" element={<RoutingInsights />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
