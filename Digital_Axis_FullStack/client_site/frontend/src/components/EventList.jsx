import { useState } from 'react'
import './EventList.css'

function EventList({ events }) {
  const [expandedId, setExpandedId] = useState(null)

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleString()
  }

  const getStatusBadge = (event) => {
    if (!event.forwarded) {
      return <span className="badge badge-warning">Not Forwarded</span>
    }
    if (event.forward_status === 200) {
      const response = event.forward_response
      if (typeof response === 'object' && response.attack_detected) {
        return <span className="badge badge-danger">⚠ Attack Detected</span>
      }
      return <span className="badge badge-success">✓ Forwarded</span>
    }
    return <span className="badge badge-error">Error: {event.forward_status}</span>
  }

  if (events.length === 0) {
    return (
      <div className="empty-state">
        <p>No events yet. Start the simulator to generate events.</p>
      </div>
    )
  }

  return (
    <div className="event-list">
      {events.map((event) => (
        <div key={event.id} className="event-item">
          <div className="event-header" onClick={() => setExpandedId(expandedId === event.id ? null : event.id)}>
            <div className="event-info">
              <span className="event-id">#{event.id}</span>
              <span className="event-time">{formatTimestamp(event.timestamp)}</span>
              {getStatusBadge(event)}
            </div>
            <span className="expand-icon">{expandedId === event.id ? '▼' : '▶'}</span>
          </div>
          
          {expandedId === event.id && (
            <div className="event-details">
              <div className="detail-section">
                <h4>Payload:</h4>
                <pre>{JSON.stringify(event.payload, null, 2)}</pre>
              </div>
              {event.forward_response && (
                <div className="detail-section">
                  <h4>Prediction Response:</h4>
                  <pre>{JSON.stringify(event.forward_response, null, 2)}</pre>
                </div>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default EventList

