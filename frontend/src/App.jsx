import React, { useState, useEffect, useRef } from 'react';
import Globe from 'react-globe.gl';
import axios from 'axios';
import { Shield, AlertTriangle, TrendingUp, BarChart2, List } from 'lucide-react';
import PortfolioImpact from './components/PortfolioImpact';
import RiskScoreChart from './components/RiskScoreChart';
import IntelReport from './components/IntelReport';
import './App.css';

const API_BASE = "http://localhost:8000/api";

function App() {
  const [conflicts, setConflicts] = useState([]);
  const [stats, setStats] = useState({});
  const [selectedConflict, setSelectedConflict] = useState(null);
  const [history, setHistory] = useState([
    { time: '10:00', score: 45 },
    { time: '10:15', score: 48 },
    { time: '10:30', score: 60 },
    { time: '10:45', score: 58 },
    { time: '11:00', score: 60 },
  ]);
  const globeRef = useRef();

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [confResp, statsResp] = await Promise.all([
        axios.get(`${API_BASE}/conflicts/`),
        axios.get(`${API_BASE}/stats/summary`)
      ]);
      setConflicts(confResp.data);
      setStats(statsResp.data);
    } catch (err) {
      console.error("Error fetching data:", err);
    }
  };

  const handleEventClick = (event) => {
    setSelectedConflict(event);
    // Smooth camera transition
    globeRef.current.pointOfView({ lat: event.latitude, lng: event.longitude, altitude: 0.8 }, 1000);
  };

  const globeData = conflicts.map(c => ({
    lat: c.latitude,
    lng: c.longitude,
    name: c.title,
    color: c.risk_score > 75 ? '#F85149' : (c.risk_score > 40 ? '#E3B341' : '#2EA043'),
    ...c
  }));

  const arcData = conflicts.flatMap(c => 
    (c.affected_assets || []).slice(0, 2).map(asset => ({
        startLat: c.latitude,
        startLng: c.longitude,
        endLat: asset.ticker === 'GC=F' ? 51.5074 : 40.7128,
        endLng: asset.ticker === 'GC=F' ? -0.1278 : -74.0060,
        color: asset.direction === 'up' ? ['#2EA043', '#E3B341'] : ['#F85149', '#E3B341']
    }))
  );

  return (
    <div className="app-container intel-overlay">
      {/* Sidebar - Left */}
      <div className="sidebar left glass-panel">
        <div className="sidebar-header">
          <Shield className="logo-icon" />
          <h1>WAR TRADE <span>INTEL</span></h1>
        </div>
        
        <div className="stats-grid">
          <div className="stat-card">
            <span className="label">GLOBAL RISK</span>
            <span className="value risk-high">{stats.global_risk_index?.toFixed(1) || '0.0'}</span>
          </div>
          <div className="stat-card">
            <span className="label">ACTIVE EVENTS</span>
            <span className="value">{stats.total_events || '0'}</span>
          </div>
        </div>

        <div className="panel-section">
          <h2><BarChart2 size={18} /> RISK TREND</h2>
          <RiskScoreChart data={history} />
        </div>

        <PortfolioImpact />
      </div>

      {/* Main Content - Globe */}
      <div className="globe-container">
        <Globe
          ref={globeRef}
          globeImageUrl="//unpkg.com/three-globe/example/img/earth-dark.jpg"
          bumpImageUrl="//unpkg.com/three-globe/example/img/earth-topology.png"
          backgroundColor="#0B0E14"
          htmlElementsData={globeData}
          htmlElement={d => {
            const el = document.createElement('div');
            el.innerHTML = `
                <div class="custom-marker" style="border-color: ${d.color}; border-width: 3px;">
                    <div style="position: absolute; top: 100%; left: 50%; transform: translateX(-50%); white-space: nowrap; color: white; font-size: 10px; font-weight: 800; text-shadow: 2px 2px 2px black; background: rgba(0,0,0,0.5); padding: 2px 5px; border: 1px solid ${d.color}">
                        ${d.name}
                    </div>
                </div>
            `;
            el.style.pointerEvents = 'auto';
            el.onclick = () => handleEventClick(d);
            return el;
          }}
          arcsData={arcData}
          arcColor='color'
          arcDashLength={0.4}
          arcDashGap={4}
          arcDashAnimateTime={1500}
          arcStroke={0.2}
          arcAltitudeAutoScale={0.3}
        />
      </div>

      {/* Sidebar - Right */}
      <div className="sidebar right glass-panel">
        <div className="panel-header">
          <h2><List size={18} /> EVENT FEED</h2>
        </div>
        <div className="event-feed">
          {conflicts.map(c => (
            <div key={c.id} className="feed-item" onClick={() => handleEventClick(c)}>
              <div className="feed-item-header">
                <span className="time">{new Date(c.event_date).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                <span className={`risk-dot ${c.risk_score > 75 ? 'high' : (c.risk_score > 40 ? 'mid' : 'low')}`}></span>
              </div>
              <div className="title">{c.title}</div>
              <div className="metadata">{c.country_name} • {c.source}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Intel Report Overlay */}
      <IntelReport conflict={selectedConflict} onClose={() => setSelectedConflict(null)} />
    </div>
  );
}

export default App;
