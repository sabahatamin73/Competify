# Pricing Intelligence Dashboard

AI-Powered Competitive Pricing Analysis for Competify.AI

## Features

### 1. Price Distribution Histogram
- Bar chart showing product count per price range
- Color-coded by average rating:
  - 🟢 Green (High): 4.3+ stars
  - 🟠 Orange (Medium): 3.5-4.3 stars
  - 🔴 Red (Low): <3.5 stars

### 2. Price vs Rating Scatter Plot
- X-axis: Product price
- Y-axis: Customer rating
- Bubble size: Number of reviews
- Identifies the "sweet spot" for value

### 3. Competition Heatmap
- Rows: Price ranges (<$20, $20-40, $40-60, etc.)
- Columns: Rating ranges (4.5-5.0, 4.0-4.5, etc.)
- Color intensity: Number of products in each cell
- Quickly see where competition clusters

### 4. Smart Summary Cards
- Recommended Price (AI-calculated optimal price point)
- Market Average & Median
- Confidence Level
- Price Range Statistics

## Installation

### Prerequisites
```bash
npm install recharts
```

### Import Component
```jsx
import PricingIntelligence from './components/PricingIntelligence';

function App() {
  return (
    <div className="App">
      <PricingIntelligence />
    </div>
  );
}
```

## API Endpoint

The component fetches data from:
```
GET http://localhost:8000/pricing/charts
```

### Response Format
```json
{
  "histogram": [
    {
      "price_range": "$8.64 - $48.64",
      "min_price": 8.64,
      "max_price": 48.64,
      "count": 59,
      "percentage": 80.8,
      "avg_rating": 4.46,
      "rating_category": "high"
    }
  ],
  "scatter": [
    {
      "name": "kurdene Wireless Earbuds...",
      "price": 8.64,
      "rating": 4.3,
      "reviews": 65333,
      "brand": "kurdene"
    }
  ],
  "heatmap": [
    {
      "price_range": "<$20",
      "rating_range": "4.5-5.0",
      "count": 15
    }
  ],
  "summary": {
    "total_products": 73,
    "recommended_price": 16.44,
    "confidence": "high"
  }
}
```

## Theme Customization

The component uses the Competify.AI design system. To customize:

### Colors
Edit `PricingIntelligence.css`:
```css
:root {
  --primary-500: #1976D2;    /* Your brand color */
  --secondary-500: #9C27B0;  /* Accent color */
  --success-500: #4CAF50;    /* High ratings */
  --warning-500: #FF9800;    /* Medium ratings */
  --error-500: #F44336;      /* Low ratings */
}
```

### Chart Colors
Modify in `PricingIntelligence.jsx`:
```jsx
const getRatingColor = (category) => {
  const colors = {
    high: '#YOUR_COLOR',
    medium: '#YOUR_COLOR',
    low: '#YOUR_COLOR'
  };
  return colors[category];
};
```

## Usage Examples

### Basic Usage
```jsx
<PricingIntelligence />
```

### With Category Filter (Future Enhancement)
```jsx
<PricingIntelligence category="Amazon" />
```

## Component Structure

```
PricingIntelligence/
├── PricingIntelligence.jsx    # Main component
├── PricingIntelligence.css    # Styling (Competify.AI theme)
└── README.md                   # Documentation
```

## Features Breakdown

### Summary Cards
Four key metrics displayed prominently:
1. **Recommended Price**: AI-calculated optimal price
2. **Market Average**: Mean price across all products
3. **Confidence**: Analysis confidence (High/Medium/Low)
4. **Price Range**: Min-Max with standard deviation

### Histogram
- 8 price buckets for detailed distribution
- Color-coded bars based on average rating in each bucket
- Tooltips show product count, percentage, and avg rating
- Responsive design for mobile/tablet

### Scatter Plot
- Each bubble = one product
- Position shows price vs rating relationship
- Size indicates review count (larger = more reviews)
- Hover shows product name, price, rating, review count

### Heatmap
- 6 price ranges x 5 rating ranges = 30 cells
- Color gradient from light (few products) to dark (many products)
- Interactive hover shows exact counts
- Instantly reveals market gaps and opportunities

## Performance

- Fast loading with React hooks
- Responsive charts using Recharts
- Optimized for datasets of 50-1000 products
- Mobile-friendly responsive design

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS/Android)

## Future Enhancements

- [ ] Export charts as PNG/PDF
- [ ] Time-series price tracking
- [ ] Competitor comparison mode
- [ ] Custom date ranges
- [ ] Advanced filtering (brand, features)
- [ ] AI-powered insights panel
- [ ] Real-time data updates

## Support

For issues or questions:
- Backend API: `GET /pricing/charts`
- Frontend component: Check browser console for errors
- Styling: Inspect `PricingIntelligence.css`

## License

Part of Competify.AI platform
