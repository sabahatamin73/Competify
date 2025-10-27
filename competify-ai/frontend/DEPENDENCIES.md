# Frontend Dependencies for Pricing Intelligence

## Required Packages

### 1. Recharts (Charts Library)
```bash
npm install recharts
```

Version: Latest (^2.10.0 recommended)

### 2. React (if not already installed)
```bash
npm install react react-dom
```

## package.json Dependencies

Add these to your `package.json`:

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "recharts": "^2.10.0"
  }
}
```

## Optional Enhancements

### For Better Fonts (Inter)
Add to your `public/index.html`:
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
```

### For Icons (Optional)
```bash
npm install @heroicons/react
# or
npm install react-icons
```

## Full Installation Steps

1. **Install dependencies**
   ```bash
   cd frontend
   npm install recharts
   ```

2. **Copy component files**
   ```bash
   # Copy to your src/components folder
   - PricingIntelligence.jsx
   - PricingIntelligence.css
   ```

3. **Import and use**
   ```jsx
   import PricingIntelligence from './components/PricingIntelligence';

   function App() {
     return <PricingIntelligence />;
   }
   ```

4. **Start backend API**
   ```bash
   cd ../backend
   ./venv/Scripts/python.exe -m uvicorn main:app --reload
   ```

5. **Start frontend**
   ```bash
   cd ../frontend
   npm start
   ```

## Troubleshooting

### CORS Issues
Make sure your backend has CORS enabled for `localhost:3000`:
```python
# In main.py
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### API Connection Issues
- Backend should be running on `http://localhost:8000`
- Frontend should be on `http://localhost:3000`
- Check browser console for fetch errors

### Recharts Not Rendering
- Make sure `ResponsiveContainer` has a defined height
- Parent container should have dimensions
- Check browser console for warnings
