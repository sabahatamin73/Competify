# Working Queries for AI Insights

## Tested and Working Queries

### 1. Price Recommendation
**Query:** "What's the best price for wireless earbuds?"

**Works:** YES
**Visualization:** Recommendation Card
**Shows:**
- Recommended price: $16.44
- Optimal range: $8.64 - $27.49
- Confidence level
- Best value product example

---

### 2. Price Distribution
**Query:** "Show me price distribution for products under $50"

**Works:** YES
**Visualization:** Histogram
**Shows:**
- 8 price buckets
- Product count per bucket
- Percentage distribution
- Average rating per bucket
- Total: 55 products

---

### 3. Correlation Analysis
**Query:** "How does price correlate with ratings?"

**Works:** YES
**Visualization:** Scatter Plot
**Shows:**
- All 73 products plotted
- Correlation coefficient: -0.138 (weak negative)
- Interactive tooltips with product details
- Correlation strength badge

---

### 4. Value Analysis
**Query:** "Which products offer the best value?"

**Works:** Should work (not fully tested)
**Visualization:** Ranked Table
**Expected to show:**
- Top 10 products by value score
- Price, rating, reviews for each
- Calculated value score

---

### 5. Statistics
**Query:** "What are the price statistics?"

**Works:** Should work (not fully tested)
**Visualization:** Stats Cards
**Expected to show:**
- Min, max, average, median prices
- Standard deviation
- Total product count

---

### 6. Competitive Positioning
**Query:** "Show me a heatmap of competitive positioning"

**Works:** Should work (not fully tested)
**Visualization:** Heatmap
**Expected to show:**
- Price ranges × Rating ranges grid
- Product count in each cell
- Color-coded intensity

---

## Alternative Query Phrasings

### For Price Recommendation:
- "What should I price my earbuds at?"
- "Recommend a price"
- "Best price point"
- "Optimal pricing"

### For Distribution:
- "Show price histogram"
- "Price breakdown"
- "How are products priced?"
- "Price ranges"

### For Correlation:
- "Price vs rating relationship"
- "Does higher price mean better ratings?"
- "Correlation between price and quality"

### For Value:
- "Best deals"
- "Bang for buck"
- "Top value products"
- "Most affordable with good ratings"

### For Statistics:
- "Price stats"
- "Statistical summary"
- "Average price"
- "Price range info"

---

## Query Tips

### Works Best:
1. **Be specific about what you want**
   - Good: "Show price distribution under $50"
   - Bad: "Show me stuff"

2. **Use keywords the system recognizes**
   - Price, distribution, correlation, value, stats, heatmap
   - Under, above, below, over (for filtering)
   - Best, top, recommend (for recommendations)

3. **Include numbers when relevant**
   - "Products under $30"
   - "Top 5 best value"
   - "Rating above 4.0"

### Currently Doesn't Work:
1. Multi-tool queries (e.g., "Show pricing AND sentiment")
2. Brand-specific queries (e.g., "Compare Sony vs Bose")
3. Date range filters (e.g., "in the last 30 days")
4. Complex boolean logic (e.g., "under $50 OR above 4.5 rating")

---

## Troubleshooting

### If Query Doesn't Work:
1. **Check if it matches a known pattern**
   - Look at example queries above
   - Use similar keywords

2. **Try simpler phrasing**
   - Instead of: "I want to know what the optimal price point would be"
   - Try: "What's the best price?"

3. **Be explicit about the analysis type**
   - Add "distribution", "correlation", "stats", etc.

### If No Graph Shows:
1. Check browser console for errors (F12)
2. Verify backend is running (http://localhost:8000)
3. Make sure database has products (should have 70+)
4. Try refreshing the page

### If Wrong Graph Shows:
1. This might be due to keyword matching
2. Try using more specific keywords
3. Example: Use "histogram" instead of "show me prices"

---

## Data Limitations

Current dataset: ~73 wireless earbuds products

**Queries work best when:**
- Asking about wireless earbuds (current dataset)
- Price range: $8 - $328
- Rating range: 3.3 - 5.0
- Adequate sample size in filters (don't filter too narrow)

**Queries might fail when:**
- Asking about products not in database
- Filtering leaves 0 or very few products
- Using unsupported metrics (only price, rating, reviews work)

---

## Coming Soon

Features planned but not yet implemented:
1. Sentiment analysis queries
2. Trend detection over time
3. Brand comparison
4. Category filtering
5. Multi-tool orchestration
6. Natural language explanations

---

## How to Test

1. Open http://localhost:3000
2. Click "AI Insights" tab
3. Type or click an example query
4. Wait 2-7 seconds for analysis
5. View dynamic visualization

Expect:
- Price recommendation: ~6 seconds
- Distribution/Stats: ~2 seconds
- Correlation/Heatmap: ~3 seconds
- Value analysis: ~4 seconds
