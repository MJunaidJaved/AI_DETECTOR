import { useState, useEffect } from 'react'
import axios from 'axios'
import EventList from '../components/EventList'
import './Home.css'

const API_URL = 'http://localhost:4000/api'

function Home() {
  const [simulatorRunning, setSimulatorRunning] = useState(false)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(false)
  const [apiKey] = useState('ec73c2bcfcc0b927668e75fde5a8ace9aa9073e020e8cad1b9a1d43a58e897de')

  // Check simulator status on mount and periodically
  useEffect(() => {
    checkSimulatorStatus()
    const interval = setInterval(checkSimulatorStatus, 2000)
    return () => clearInterval(interval)
  }, [])

  // Load events on mount and when simulator status changes
  useEffect(() => {
    loadEvents()
    if (simulatorRunning) {
      const interval = setInterval(loadEvents, 3000)
      return () => clearInterval(interval)
    }
  }, [simulatorRunning])

  const checkSimulatorStatus = async () => {
    try {
      const response = await axios.get(`${API_URL}/sim/status`)
      setSimulatorRunning(response.data.status.running || false)
    } catch (error) {
      console.error('Error checking simulator status:', error)
    }
  }

  const loadEvents = async () => {
    try {
      const response = await axios.get(`${API_URL}/events/recent?limit=50`)
      setEvents(response.data.events || [])
    } catch (error) {
      console.error('Error loading events:', error)
    }
  }

  const startSimulator = async () => {
    setLoading(true)
    try {
      await axios.post(`${API_URL}/sim/start`)
      setSimulatorRunning(true)
      await loadEvents()
    } catch (error) {
      console.error('Error starting simulator:', error)
      alert('Failed to start simulator: ' + (error.response?.data?.error || error.message))
    } finally {
      setLoading(false)
    }
  }

  const stopSimulator = async () => {
    setLoading(true)
    try {
      await axios.post(`${API_URL}/sim/stop`)
      setSimulatorRunning(false)
    } catch (error) {
      console.error('Error stopping simulator:', error)
      alert('Failed to stop simulator: ' + (error.response?.data?.error || error.message))
    } finally {
      setLoading(false)
    }
  }

  const copyApiKey = () => {
    navigator.clipboard.writeText(apiKey)
    alert('API key copied to clipboard!')
  }

  return (
    <div className="home-container">
      <header className="header">
        <h1>🔒 Client Site - Event Simulator</h1>
        <p>Simulate continuous user activity and forward events to prediction API</p>
      </header>

      <div className="controls-section">
        <div className="card">
          <h2>Simulator Controls</h2>
          <div className="button-group">
            <button
              onClick={startSimulator}
              disabled={simulatorRunning || loading}
              className="btn btn-primary"
            >
              ▶ Start Simulator
            </button>
            <button
              onClick={stopSimulator}
              disabled={!simulatorRunning || loading}
              className="btn btn-danger"
            >
              ⏹ Stop Simulator
            </button>
            <button
              onClick={loadEvents}
              className="btn btn-secondary"
            >
              🔄 Refresh Events
            </button>
          </div>
          <div className="status-indicator">
            <span className={`status-dot ${simulatorRunning ? 'running' : 'stopped'}`}></span>
            <span>Status: {simulatorRunning ? 'Running' : 'Stopped'}</span>
          </div>
        </div>

        <div className="card">
          <h2>API Key</h2>
          <div className="api-key-container">
            <code className="api-key">{apiKey}</code>
            <button onClick={copyApiKey} className="btn btn-small">
              📋 Copy
            </button>
          </div>
          <p className="help-text">
            This API key is used to forward events to the main prediction API at http://localhost:5000/api/predict
          </p>
        </div>
      </div>

      <div className="events-section">
        <div className="card">
          <h2>Recent Events ({events.length})</h2>
          <EventList events={events} />
        </div>
      </div>
    </div>
  )
}

export default Home

