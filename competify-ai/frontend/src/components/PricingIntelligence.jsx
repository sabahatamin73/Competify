import React, { useState, useEffect } from 'react';
import {
  BarChart, Bar, ScatterChart, Scatter, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, Cell, ZAxis
} from 'recharts';
import './PricingIntelligence.css';

const PricingIntelligence = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchPricingData();
  }, []);

  const fetchPricingData = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/pricing/charts');
      const result = await response.json();
      setData(result);
      setLoading(false);
    } catch (err) {
      setError('Failed to load pricing data');
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="pricing-intelligence-loading">
        <div className="spinner"></div>
        <p>Analyzing market data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="pricing-intelligence-error">
        <p>{error}</p>
        <button onClick={fetchPricingData} className="btn-retry">Retry</button>
      </div>
    );
  }

  if (!data) return null;

  const { histogram, scatter, heatmap, summary } = data;

  const getRatingColor = (category) => {
    const colors = {
      high: '#4CAF50',
      medium: '#FF9800',
      low: '#F44336'
    };
    return colors[category] || '#9E9E9E';
  };

  const getHeatmapColor = (count, maxCount) => {
    if (count === 0) return '#F5F5F5';
    const intensity = count / maxCount;
    if (intensity > 0.7) return '#0D3A5F';
    if (intensity > 0.4) return '#1976D2';
    if (intensity > 0.2) return '#42A5F5';
    return '#E3F2FD';
  };

  const priceRanges = ['<$20', '$20-40', '$40-60', '$60-100', '$100-150', '>$150'];
  const ratingRanges = ['4.5-5.0', '4.0-4.5', '3.5-4.0', '3.0-3.5', '<3.0'];

  const heatmapMatrix = priceRanges.map(priceRange => {
    return ratingRanges.map(ratingRange => {
      const cell = heatmap.find(h => h.price_range === priceRange && h.rating_range === ratingRange);
      return cell ? cell.count : 0;
    });
  });

  const maxCount = Math.max(...heatmap.map(h => h.count));

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="tooltip-title">{data.name || data.price_range}</p>
          {data.price && <p>Price: ${data.price.toFixed(2)}</p>}
          {data.rating && <p>Rating: {data.rating}/5</p>}
          {data.reviews !== undefined && <p>Reviews: {data.reviews.toLocaleString()}</p>}
          {data.count !== undefined && <p>Products: {data.count}</p>}
          {data.avg_rating && <p>Avg Rating: {data.avg_rating.toFixed(2)}/5</p>}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="pricing-intelligence">
      <div className="pi-header">
        <h1 className="pi-title">
          <span className="pi-icon"></span>
          Pricing Intelligence
        </h1>
        <p className="pi-subtitle">AI-Powered Competitive Analysis</p>
      </div>

      <div className="pi-summary-cards">
        <div className="summary-card card-primary">
          <div className="card-icon"></div>
          <div className="card-content">
            <p className="card-label">Recommended Price</p>
            <p className="card-value">${summary.recommended_price?.toFixed(2)}</p>
            <p className="card-detail">
              Range: ${summary.recommended_range?.min.toFixed(2)} - ${summary.recommended_range?.max.toFixed(2)}
            </p>
          </div>
        </div>

        <div className="summary-card card-secondary">
          <div className="card-icon"></div>
          <div className="card-content">
            <p className="card-label">Market Average</p>
            <p className="card-value">${summary.price_stats?.avg.toFixed(2)}</p>
            <p className="card-detail">Median: ${summary.price_stats?.median.toFixed(2)}</p>
          </div>
        </div>

        <div className="summary-card card-success">
          <div className="card-icon"></div>
          <div className="card-content">
            <p className="card-label">Confidence</p>
            <p className="card-value">{summary.confidence?.toUpperCase()}</p>
            <p className="card-detail">{summary.total_products} products analyzed</p>
          </div>
        </div>

        <div className="summary-card card-info">
          <div className="card-icon"></div>
          <div className="card-content">
            <p className="card-label">Price Range</p>
            <p className="card-value">
              ${summary.price_stats?.min.toFixed(2)} - ${summary.price_stats?.max.toFixed(2)}
            </p>
            <p className="card-detail">Std Dev: ${summary.price_stats?.std_dev.toFixed(2)}</p>
          </div>
        </div>
      </div>

      <div className="pi-charts-grid">
        <div className="chart-card col-span-6">
          <div className="chart-header">
            <h2 className="chart-title">Price Distribution Histogram</h2>
            <p className="chart-subtitle">Product count by price range, color-coded by average rating</p>
          </div>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={histogram} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E0E0E0" />
              <XAxis
                dataKey="price_range"
                angle={-45}
                textAnchor="end"
                height={100}
                tick={{ fill: '#616161', fontSize: 12 }}
              />
              <YAxis tick={{ fill: '#616161' }} label={{ value: 'Number of Products', angle: -90, position: 'insideLeft' }} />
              <Tooltip content={<CustomTooltip />} />
              <Legend
                wrapperStyle={{ paddingTop: '20px' }}
                content={() => (
                  <div style={{ display: 'flex', justifyContent: 'center', gap: '20px', fontSize: '14px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <div style={{ width: 16, height: 16, background: '#4CAF50', borderRadius: '3px' }}></div>
                      <span>High (4.3+)</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <div style={{ width: 16, height: 16, background: '#FF9800', borderRadius: '3px' }}></div>
                      <span>Medium (3.5-4.3)</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <div style={{ width: 16, height: 16, background: '#F44336', borderRadius: '3px' }}></div>
                      <span>Low (&lt;3.5)</span>
                    </div>
                  </div>
                )}
              />
              <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                {histogram.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={getRatingColor(entry.rating_category)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card col-span-6">
          <div className="chart-header">
            <h2 className="chart-title">Price vs Rating Scatter Plot</h2>
            <p className="chart-subtitle">Bubble size represents review count</p>
          </div>
          <ResponsiveContainer width="100%" height={400}>
            <ScatterChart margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E0E0E0" />
              <XAxis
                type="number"
                dataKey="price"
                name="Price"
                unit="$"
                tick={{ fill: '#616161' }}
                label={{ value: 'Price ($)', position: 'insideBottom', offset: -10 }}
              />
              <YAxis
                type="number"
                dataKey="rating"
                name="Rating"
                domain={[0, 5]}
                tick={{ fill: '#616161' }}
                label={{ value: 'Rating', angle: -90, position: 'insideLeft' }}
              />
              <ZAxis type="number" dataKey="reviews" range={[50, 1000]} name="Reviews" />
              <Tooltip content={<CustomTooltip />} />
              <Scatter name="Products" data={scatter} fill="#1976D2" fillOpacity={0.6} />
            </ScatterChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card col-span-12">
          <div className="chart-header">
            <h2 className="chart-title">Competition Heatmap</h2>
            <p className="chart-subtitle">Product clustering by price and rating ranges</p>
          </div>
          <div className="heatmap-container">
            <table className="heatmap-table">
              <thead>
                <tr>
                  <th className="heatmap-corner">Price \ Rating</th>
                  {ratingRanges.map(range => (
                    <th key={range} className="heatmap-header">{range}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {priceRanges.map((priceRange, i) => (
                  <tr key={priceRange}>
                    <td className="heatmap-row-header">{priceRange}</td>
                    {heatmapMatrix[i].map((count, j) => (
                      <td
                        key={`${i}-${j}`}
                        className="heatmap-cell"
                        style={{ backgroundColor: getHeatmapColor(count, maxCount) }}
                        title={`${priceRange}, ${ratingRanges[j]}: ${count} products`}
                      >
                        {count > 0 ? count : ''}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="heatmap-legend">
              <span className="legend-label">Low</span>
              <div className="legend-gradient"></div>
              <span className="legend-label">High</span>
            </div>
          </div>
        </div>
      </div>

      <div className="pi-footer">
        <p className="footer-text">
          Powered by <strong>Competify.AI</strong> | Last updated: {new Date().toLocaleString()}
        </p>
      </div>
    </div>
  );
};

export default PricingIntelligence;
