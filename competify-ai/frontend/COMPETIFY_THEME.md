# Competify.AI Design System

## Brand Identity

**Name:** Competify.AI
**Tagline:** "Compete Smarter, Price Better"
**Mission:** Empower businesses with AI-powered competitive intelligence

---

## Color Palette

### Primary Colors (Competitive Blue)
```css
--primary-900: #0A2540;    /* Deep navy - headers, important text */
--primary-800: #0D3A5F;    /* Dark blue - primary buttons */
--primary-700: #114F7E;    /* Primary blue */
--primary-600: #1565A8;    /* Main brand color */
--primary-500: #1976D2;    /* Interactive elements */
--primary-400: #42A5F5;    /* Hover states */
--primary-300: #64B5F6;    /* Light accents */
--primary-200: #90CAF9;    /* Subtle backgrounds */
--primary-100: #BBDEFB;    /* Very light blue */
--primary-50:  #E3F2FD;    /* Lightest blue */
```

### Secondary Colors (Intelligence Purple)
```css
--secondary-900: #4A148C;  /* Deep purple */
--secondary-800: #6A1B9A;  /* Dark purple */
--secondary-700: #7B1FA2;  /* Purple */
--secondary-600: #8E24AA;  /* Main secondary */
--secondary-500: #9C27B0;  /* AI/Tech accent */
--secondary-400: #AB47BC;  /* Light purple */
--secondary-300: #BA68C8;  /* Lighter purple */
--secondary-200: #CE93D8;  /* Subtle purple */
--secondary-100: #E1BEE7;  /* Very light purple */
--secondary-50:  #F3E5F5;  /* Lightest purple */
```

### Success Colors (High Performance Green)
```css
--success-900: #1B5E20;    /* Dark green */
--success-700: #388E3C;    /* Green */
--success-500: #4CAF50;    /* Main success */
--success-300: #81C784;    /* Light green */
--success-100: #C8E6C9;    /* Very light green */
```

### Warning Colors (Competitive Yellow)
```css
--warning-900: #E65100;    /* Dark orange */
--warning-700: #F57C00;    /* Orange */
--warning-500: #FF9800;    /* Main warning */
--warning-300: #FFB74D;    /* Light orange */
--warning-100: #FFE0B2;    /* Very light orange */
```

### Error Colors (Alert Red)
```css
--error-900: #B71C1C;      /* Dark red */
--error-700: #D32F2F;      /* Red */
--error-500: #F44336;      /* Main error */
--error-300: #E57373;      /* Light red */
--error-100: #FFCDD2;      /* Very light red */
```

### Neutral Colors (Professional Gray)
```css
--gray-900: #212121;       /* Almost black */
--gray-800: #424242;       /* Dark gray */
--gray-700: #616161;       /* Gray */
--gray-600: #757575;       /* Medium gray */
--gray-500: #9E9E9E;       /* Main gray */
--gray-400: #BDBDBD;       /* Light gray */
--gray-300: #E0E0E0;       /* Lighter gray */
--gray-200: #EEEEEE;       /* Very light gray */
--gray-100: #F5F5F5;       /* Off white */
--gray-50:  #FAFAFA;       /* Almost white */
--white:    #FFFFFF;       /* Pure white */
```

### Chart-Specific Colors
```css
/* Rating color coding */
--rating-high: #4CAF50;    /* Green - 4.3+ stars */
--rating-medium: #FF9800;  /* Orange - 3.5-4.3 stars */
--rating-low: #F44336;     /* Red - <3.5 stars */

/* Price range colors */
--price-budget: #42A5F5;   /* Light blue */
--price-mid: #1976D2;      /* Medium blue */
--price-premium: #9C27B0;  /* Purple */
--price-luxury: #7B1FA2;   /* Deep purple */

/* Heatmap gradient */
--heat-cold: #E3F2FD;      /* Light blue */
--heat-warm: #42A5F5;      /* Medium blue */
--heat-hot: #1976D2;       /* Dark blue */
--heat-extreme: #0D3A5F;   /* Very dark blue */
```

---

## Typography

### Font Families
```css
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
--font-display: 'Inter', sans-serif;
```

### Font Sizes
```css
--text-xs: 0.75rem;     /* 12px */
--text-sm: 0.875rem;    /* 14px */
--text-base: 1rem;      /* 16px */
--text-lg: 1.125rem;    /* 18px */
--text-xl: 1.25rem;     /* 20px */
--text-2xl: 1.5rem;     /* 24px */
--text-3xl: 1.875rem;   /* 30px */
--text-4xl: 2.25rem;    /* 36px */
--text-5xl: 3rem;       /* 48px */
```

### Font Weights
```css
--font-light: 300;
--font-normal: 400;
--font-medium: 500;
--font-semibold: 600;
--font-bold: 700;
```

---

## Spacing System
```css
--space-1: 0.25rem;   /* 4px */
--space-2: 0.5rem;    /* 8px */
--space-3: 0.75rem;   /* 12px */
--space-4: 1rem;      /* 16px */
--space-5: 1.25rem;   /* 20px */
--space-6: 1.5rem;    /* 24px */
--space-8: 2rem;      /* 32px */
--space-10: 2.5rem;   /* 40px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
```

---

## Border Radius
```css
--radius-sm: 0.25rem;   /* 4px - small elements */
--radius-md: 0.5rem;    /* 8px - cards, buttons */
--radius-lg: 0.75rem;   /* 12px - larger cards */
--radius-xl: 1rem;      /* 16px - modals */
--radius-2xl: 1.5rem;   /* 24px - hero sections */
--radius-full: 9999px;  /* Circular */
```

---

## Shadows
```css
--shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
--shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
--shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
--shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
--shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.25);

/* Glow effects for AI/tech feel */
--glow-primary: 0 0 20px rgba(25, 118, 210, 0.3);
--glow-secondary: 0 0 20px rgba(156, 39, 176, 0.3);
```

---

## Component Styles

### Cards
```css
.card {
  background: var(--white);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  padding: var(--space-6);
  border: 1px solid var(--gray-200);
}

.card-hover:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
  transition: all 0.2s ease;
}
```

### Buttons
```css
.btn-primary {
  background: linear-gradient(135deg, var(--primary-600), var(--primary-500));
  color: var(--white);
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-md);
  font-weight: var(--font-semibold);
  box-shadow: var(--shadow-sm);
}

.btn-primary:hover {
  background: linear-gradient(135deg, var(--primary-700), var(--primary-600));
  box-shadow: var(--shadow-md);
}

.btn-secondary {
  background: linear-gradient(135deg, var(--secondary-600), var(--secondary-500));
  color: var(--white);
}
```

### Charts
```css
.chart-container {
  background: var(--white);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--gray-200);
}

.chart-title {
  font-size: var(--text-xl);
  font-weight: var(--font-semibold);
  color: var(--gray-900);
  margin-bottom: var(--space-4);
}
```

---

## Layout

### Dashboard Grid
```css
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: var(--space-6);
}

.col-span-6 { grid-column: span 6; }
.col-span-4 { grid-column: span 4; }
.col-span-12 { grid-column: span 12; }
```

---

## Dark Mode Support
```css
@media (prefers-color-scheme: dark) {
  :root {
    --bg-primary: #0A2540;
    --bg-secondary: #0D3A5F;
    --text-primary: #FFFFFF;
    --text-secondary: #90CAF9;
  }
}
```

---

## Usage Guidelines

### When to use Primary Blue
- Main CTAs and actions
- Navigation highlights
- Data visualization (default)
- Links and interactive elements

### When to use Secondary Purple
- AI/Intelligence features
- Premium features
- Advanced analytics
- Accent highlights

### When to use Success Green
- High ratings (4.3+)
- Positive trends
- Successful actions
- Recommended items

### When to use Warning Orange
- Medium ratings (3.5-4.3)
- Caution states
- Important notifications

### When to use Error Red
- Low ratings (<3.5)
- Errors and failures
- Critical alerts
- Negative trends
