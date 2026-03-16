import React from 'react';
import { X, ShieldAlert, TrendingDown, TrendingUp, Globe, FileText, Activity } from 'lucide-react';

const IntelReport = ({ conflict, onClose }) => {
  if (!conflict) return null;

  return (
    <div className={`intel-panel ${conflict ? 'active' : ''}`}>
      <button className="close-btn" onClick={onClose} style={{ top: '20px', right: '20px' }}><X /></button>
      
      <div className="intel-header">
        <div className="intel-tag">CONFIDENTIAL // SIGINT // ALPHA</div>
        <h2>INTEL REPORT</h2>
        <div className="terminal-text">STAMP: {new Date(conflict.event_date).toISOString()}</div>
      </div>

      <div className="data-field">
        <span className="label">PRIMARY TARGET</span>
        <div className="content" style={{ fontSize: '1.5rem', fontWeight: 800 }}>{conflict.title}</div>
      </div>

      <div className="data-field">
        <span className="label">GEOGRAPHIC COORDINATES</span>
        <div className="content terminal-text">LAT: {conflict.latitude.toFixed(4)} / LON: {conflict.longitude.toFixed(4)} ({conflict.country_name})</div>
      </div>

      <div className="data-field">
        <span className="label">THREAT ASSESSMENT</span>
        <div className="risk-row" style={{ marginTop: '10px' }}>
          <div className={`risk-badge risk-${conflict.risk_score > 75 ? 'high' : (conflict.risk_score > 40 ? 'mid' : 'low')}`} style={{ padding: '10px 20px', fontSize: '1rem' }}>
            RISK INDEX: {conflict.risk_score.toFixed(1)}
          </div>
          <div className="terminal-text">ESCALATION: {((conflict.escalation_likelihood || 0) * 100).toFixed(0)}%</div>
        </div>
      </div>

      <div className="data-field">
        <span className="label">SITUATION OVERVIEW</span>
        <div className="content">{conflict.description}</div>
      </div>

      <div className="data-field">
        <span className="label"><Activity size={14} /> ANALYST NOTE</span>
        <div className="content" style={{ fontStyle: 'italic', borderLeft: '2px solid var(--accent-gold)', paddingLeft: '15px' }}>
            {conflict.analyst_note || "Intelligence gathering in progress. Satellite imagery confirms troop movements. Awaiting confirmation from local ground assets."}
        </div>
      </div>

      <div className="data-field">
        <span className="label"><TrendingUp size={14} /> MARKET IMPACT CORRELATION</span>
        {conflict.affected_assets?.map(asset => (
            <div key={asset.ticker} className="asset-box">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: 800, color: 'var(--accent-gold)' }}>{asset.ticker}</span>
                    <span className={`sentiment ${asset.direction}`} style={{ fontSize: '0.8rem' }}>
                        {asset.direction === 'up' ? <TrendingUp size={12} /> : <TrendingDown size={12} />} {asset.direction.toUpperCase()}
                    </span>
                </div>
                <div style={{ fontSize: '0.8rem', marginTop: '5px', color: 'var(--text-secondary)' }}>
                    MAGNITUDE: {asset.magnitude.toFixed(2)} | REASON: {asset.reason}
                </div>
            </div>
        ))}
      </div>

      <div style={{ marginTop: 'auto', borderTop: '1px solid #333', paddingTop: '10px' }}>
         <div className="terminal-text" style={{ fontSize: '0.6rem', color: '#555' }}>
            SOURCE: {conflict.source} // ID: {conflict.source_id} <br/>
            ENCRYPTION: AES-256-GCM // AUTH: NVIDIA-LLAMA3-405B
         </div>
      </div>
    </div>
  );
};

export default IntelReport;
