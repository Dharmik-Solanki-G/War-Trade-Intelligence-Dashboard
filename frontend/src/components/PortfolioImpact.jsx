import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { TrendingUp, AlertTriangle } from 'lucide-react';

const API_BASE = "http://localhost:8000/api";

const PortfolioImpact = () => {
    const [impacts, setImpacts] = useState([]);

    useEffect(() => {
        fetchImpact();
        const interval = setInterval(fetchImpact, 45000);
        return () => clearInterval(interval);
    }, []);

    const fetchImpact = async () => {
        try {
            const resp = await axios.get(`${API_BASE}/market/impact`);
            setImpacts(resp.data);
        } catch (err) {
            console.error("Error fetching market impact:", err);
        }
    };

    return (
        <div className="panel-section">
            <h2><TrendingUp size={18} /> PORTFOLIO IMPACT</h2>
            <div className="asset-list">
                {impacts.length === 0 && <p className="empty-state">No major impacts detected</p>}
                {impacts.map(asset => (
                    <div key={asset.ticker} className="asset-item">
                        <div className="asset-main">
                            <span className="ticker">{asset.ticker}</span>
                            <span className={`sentiment ${asset.sentiment}`}>
                                {asset.sentiment.toUpperCase()}
                            </span>
                        </div>
                        <div className="asset-meta">
                            <span className="magnitude">
                                {asset.sentiment === 'bullish' ? '+' : '-'}{asset.cumulative_impact.toFixed(2)}
                            </span>
                        </div>
                    </div>
                ))}
            </div>
            
            {impacts.length > 0 && (
                <div className="impact-notice">
                    <AlertTriangle size={14} />
                    <span>Hedge required for {impacts.filter(i => i.sentiment === 'bearish').length} assets</span>
                </div>
            ) }
        </div>
    );
};

export default PortfolioImpact;
