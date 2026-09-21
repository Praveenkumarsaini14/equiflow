# EquiFlow — Working & Logic Deep Dive

## Table of Contents
1. [Application Bootstrap](#1-application-bootstrap)
2. [Borrower Selection Flow](#2-borrower-selection-flow)
3. [Cash-Flow Chart Rendering Logic](#3-cash-flow-chart-rendering-logic)
4. [Flex Tolerance Slider Logic](#4-flex-tolerance-slider-logic)
5. [AI Schedule Generation Logic](#5-ai-schedule-generation-logic)
6. [Dynamic EMI Calculation](#6-dynamic-emi-calculation)
7. [Weather Shock Simulation Logic](#7-weather-shock-simulation-logic)
8. [XAI Evidence Mapping](#8-xai-evidence-mapping)
9. [Schedule Comparison — Bar Chart & Table](#9-schedule-comparison--bar-chart--table)
10. [Toast Notification System](#10-toast-notification-system)
11. [Component Interaction Map](#11-component-interaction-map)

---

## 1. Application Bootstrap

```
index.html loads in browser
        │
        ├─ CDN scripts load in order:
        │   1. react@18/umd/react.development.js     → window.React
        │   2. react-dom@18/umd/react-dom.development.js → window.ReactDOM
        │   3. @babel/standalone@7.23.2/babel.min.js → window.Babel
        │
        └─ <script type="text/babel"> detected by Babel
                │
                ├─ Babel transpiles JSX → React.createElement() calls
                │
                ├─ DATA object constructed (3 borrowers, all 12-month data)
                │
                ├─ Component functions defined:
                │   AreaChart, BarChart, Toast, App
                │
                └─ ReactDOM.createRoot(document.getElementById('root'))
                           .render(React.createElement(App))
                   → First render with bid='A', all defaults
```

---

## 2. Borrower Selection Flow

### Trigger
User selects a different option in the `<select id="borrower-select">` dropdown.

### Step-by-Step Logic

```
User changes dropdown
        │
        ▼
handleBorrower(event) called
        │
        ├─ setBid(event.target.value)     → triggers re-render with new borrower data
        ├─ setGen(false)                  → reset generated state (old schedule invalid)
        ├─ setShock(false)                → reset weather shock
        ├─ setKey(k => k + 1)            → force chart components to re-mount
        └─ notify(`Profile loaded: ${name}`, 'info') → show info toast
        │
        ▼
React re-renders entire App
        │
        ├─ b = DATA[bid]                  → new borrower data reference
        ├─ dynEMI = computeDyn()          → recompute dynamic schedule
        ├─ scoreClr, stressColor, etc.    → recalculated from new borrower
        │
        ├─ AreaChart remounts (key changed)
        │   → fresh SVG with new cf[] data, new stressIdx[]
        │
        └─ All UI updates:
            • Name, type, location, credit score badge
            • Stress tag and color
            • All 4 metric cards
            • Monthly table
            • XAI evidence cards (4 new signals)
            • Comparison chart (reset to grey/unfilled bars)
```

---

## 3. Cash-Flow Chart Rendering Logic

### SVG Coordinate Calculation

```javascript
// Chart dimensions
const W = 500, H = 180
const padL=52, padR=12, padT=10, padB=28
const innerW = W - padL - padR  // = 436
const innerH = H - padT - padB  // = 142

// Data preparation (shock applied here if active)
const cfVals = data.map((v, i) =>
  shock && shockIdx.includes(i) ? Math.round(v * 0.35) : v
)

// Scale functions
const maxV = Math.max(...cfVals, emi) * 1.12   // 12% headroom above max
const scaleY = v => padT + innerH - ((v / maxV) * innerH)
              // maps ₹ value → SVG Y coordinate (inverted, 0 = top)
const scaleX = i => padL + (i / 11) * innerW
              // maps index 0–11 → SVG X coordinate
```

### Path Generation

```javascript
// Generate SVG points for cash flow line
const pts = cfVals.map((v, i) => [scaleX(i), scaleY(v)])

// Convert to SVG path string: "M x0,y0 L x1,y1 L x2,y2..."
const toPath = (points) =>
  points.map((p,i) => `${i===0?'M':'L'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ')

// Area fill path: line path + close to bottom of chart
const cfPath = toPath(pts)
const cfArea = cfPath
  + ` L${pts[pts.length-1][0]},${padT+innerH}`   // bottom-right corner
  + ` L${pts[0][0]},${padT+innerH} Z`             // bottom-left corner, close

// EMI horizontal line (constant y value)
const emiY = scaleY(emi)
const emiPath = `M${padL},${emiY} L${padL+innerW},${emiY}`
```

### Stress Zone Rendering

```javascript
// For each stress month index, draw a red-tinted rectangle
{stressIdx.map(si => {
  const x0 = scaleX(si) - (innerW / 11) * 0.5  // half-bar left
  const x1 = scaleX(si) + (innerW / 11) * 0.5  // half-bar right
  return <rect x={x0} y={padT} width={x1-x0} height={innerH}
               fill="rgba(239,68,68,0.13)" rx="2"/>
})}
```

### Hover Tooltip Logic

```javascript
// onMouseMove on the SVG element
const handleMouseMove = (e) => {
  const rect = svgRef.current.getBoundingClientRect()
  
  // Convert screen px → SVG coordinate space
  const mx = (e.clientX - rect.left) * (W / rect.width) - padL
  
  // Find nearest data point (round to nearest index)
  const idx = Math.round((mx / innerW) * 11)
  
  if (idx >= 0 && idx < 12) {
    setTip({ idx, x: e.clientX - rect.left, y: e.clientY - rect.top })
  }
}

// Tooltip position: flip to left side if near right edge
const tx = tip.x > 320 ? tip.x - 165 : tip.x + 12
```

---

## 4. Flex Tolerance Slider Logic

### Values & Meaning

| Slider Value | Label | fmult | Behaviour |
|---|---|---|---|
| `0` | Low / Conservative | `0.75` | Smaller surge payments, higher interest floor |
| `1` | Balanced | `1.0` | Default dynamic schedule (no scaling) |
| `2` | Aggressive | `1.25` | Larger surge payments, lower interest floor |

### State Change Flow

```
User drags slider
        │
        ▼
onChange → setFlex(+e.target.value)
         → setGen(false)    ← reset: new tolerance = new schedule needed
        │
        ▼
React re-renders
        │
        ├─ fmult recalculated: flex===0 → 0.75, flex===2 → 1.25, else 1.0
        ├─ dynEMI = computeDyn() → new array of 12 adjusted values
        ├─ totalDyn updated → summary chip changes
        ├─ Bar chart bars turn grey (generated=false)
        └─ Generate button required again before approval unlocks
```

---

## 5. AI Schedule Generation Logic

### What Happens When Button is Clicked

```
User clicks "Generate AI Restructured Schedule"
        │
        ▼
handleGen() called
        │
        ├─ setLoading(true)  → button shows spinner "Analysing Cash Patterns…"
        │
        └─ setTimeout(1900ms)  ← simulates AI model inference time
                │
                ▼
           setLoading(false)
           setGen(true)       → bar chart now shows coloured EquiFlow bars
           setKey(k => k+1)  → forces chart re-mount (smooth animation)
           notify(...)        → success toast with borrower name + tolerance
```

### What "Generated" Unlocks

```
generated = true
        │
        ├─ Bar chart: dynamic bars colored by type (surge=green, interest=red, etc.)
        ├─ Approve button: opacity 1, cursor pointer, clickable
        └─ Toast on approve: "Schedule approved! SMS sent to borrower."
```

---

## 6. Dynamic EMI Calculation

### Core Algorithm

```javascript
const fmult = flex===0 ? 0.75 : flex===2 ? 1.25 : 1.0

const computeDyn = () => DATA[bid].dyn.map((baseValue, i) => {
  let output = baseValue                    // start with designed value
  
  switch(DATA[bid].types[i]) {
    
    case 'surge':
      // Harvest/peak months: scale by flex multiplier
      // Aggressive → pay more in good months (shorter loan)
      // Conservative → pay less in good months (spread over longer)
      output = Math.round(baseValue * fmult)
      break
    
    case 'interest':
      // Stress months: inverse relationship
      // Conservative → ₹800×1.4 = ₹1,120 (borrower pays more minimum)
      // Aggressive   → ₹800×0.6 = ₹480  (borrower gets max relief)
      output = Math.round(baseValue * (flex===0 ? 1.4 : flex===2 ? 0.6 : 1))
      break
    
    case 'reduced':
    case 'normal':
      // No adjustment based on flex
      output = baseValue
      break
  }
  
  return Math.max(500, output)   // ₹500 absolute floor = covers interest cost
})
```

### EMI Type Classification Rules

| Type | Condition | Borrower A Example |
|---|---|---|
| `interest` | Cash Available < 20% of EMI | Jun, Jul, Aug: ₹900–1100 vs ₹4800 EMI |
| `reduced` | Cash < EMI but > 40% | Mar, Apr, May: moderate shortfall |
| `normal` | Cash ≈ EMI or slightly above | Jan, Feb, Sep: sustainable |
| `surge` | Cash >> EMI (2× or more) | Oct, Nov, Dec: harvest windfall |

---

## 7. Weather Shock Simulation Logic

### Trigger

User clicks `"Simulate Weather Shock"` button.

### Step-by-Step

```
handleShock() called
        │
        ├─ setShock(true)
        ├─ setKey(k => k+1)   → chart re-mounts to animate the change
        └─ notify(message, 'danger')  → red toast with ⚡ icon
        │
        ▼
React re-renders
        │
Both chart and table apply shock in render:
        │
        ├─ AreaChart receives shock=true
        │   Inside AreaChart:
        │   cfVals = data.map((v, i) =>
        │     shock && shockIdx.includes(i) ? Math.round(v * 0.35) : v
        │   )
        │   → affected months drop to 35% of original value
        │   → chart line dramatically dips in shockIdx months
        │   → new cash values may now dip BELOW existing stress zones
        │
        └─ MonthlyTable recomputes actualCa with same formula
            → More months show red "▼ Deficit" indicators
```

### Shock Index Per Borrower

| Borrower | shockIdx (0-based) | Months Affected |
|---|---|---|
| Ramesh (Seasonal) | [5,6,7,8] | Jun, Jul, Aug, Sep |
| Sunita (Erratic) | [6,7,8] | Jul, Aug, Sep |
| Vikas (Urban) | [7,8] | Aug, Sep |

---

## 8. XAI Evidence Mapping

### Data Structure

```javascript
xai: [
  {
    icon: '🌾',
    t: 'Harvest Cycle Detected',
    b: 'Agricultural harvest cycle indicates 4.2× cash surge in Q4...'
  },
  // ... 3 more
]
```

### Rendering Logic

```javascript
// XAI panel renders all 4 evidence items
DATA[bid].xai.map((r, i) => (
  <div className="xai-card" key={i}>
    <span>{r.icon}</span>
    <div>
      <div>Evidence {i+1}: {r.t}</div>  // ← i+1 = human-readable number
      <div>{r.b}</div>
    </div>
  </div>
))
```

When `bid` changes → entire `xai[]` array switches → all 4 cards update to borrower-specific reasoning.

---

## 9. Schedule Comparison — Bar Chart & Table

### Tab Toggle

```javascript
const [tab, setTab] = useState('chart')  // 'chart' | 'table'

// Tab buttons:
onClick={() => setTab('chart')}   → shows BarChart SVG
onClick={() => setTab('table')}   → shows comparison table
```

### Bar Chart Bar Colors

```javascript
const typeColors = {
  normal:   '#22d3ee',   // cyan    — normal month
  reduced:  '#fbbf24',   // amber   — reduced payment
  interest: '#f87171',   // red     — interest-only (hardship month)
  surge:    '#10b981',   // green   — catch-up / surplus month
}

// dynamic bar color:
const dynColor = generated
  ? (typeColors[types[i]] || '#22d3ee')   // colored if generated
  : '#334155'                              // grey if not yet generated
```

### Comparison Table Delta Column

```javascript
const delta = dynEMI[i] - orig[i]

// Display:
delta < 0 → green  → "−₹2,000"  (borrower pays less = relief)
delta > 0 → amber  → "+₹3,400"  (borrower pays more = catch-up)
delta = 0 → grey   → "—"        (no change)
```

---

## 10. Toast Notification System

### Component

```javascript
function Toast({ msg, type, onClose }) {
  // Auto-dismiss after 4.8 seconds
  useEffect(() => {
    const t = setTimeout(onClose, 4800)
    return () => clearTimeout(t)   // cleanup on unmount
  }, [onClose])

  // Render: fixed position, top-right, animated slide-up
  // Colors by type: success=green, danger=red, info=cyan, warning=amber
}
```

### Dismiss Flow

```
Toast mounts → 4.8s timer starts
                      │
        User clicks ✕ OR timer fires
                      │
                      ▼
             onClose() = () => setToast(null)
                      │
                      ▼
             toast state = null → Toast unmounts
```

---

## 11. Component Interaction Map

```
                    ┌─────────────────────────────────────────┐
                    │                  App                    │
                    │  State: bid, flex, generated, shock...  │
                    └───────────────────┬─────────────────────┘
                                        │ props / callbacks
                    ┌───────────────────┼──────────────────────┐
                    │                  │                       │
              ┌─────▼──────┐   ┌──────▼──────┐   ┌──────────▼──┐
              │  AreaChart  │   │   BarChart   │   │    Toast    │
              │             │   │             │   │             │
              │ data=cf[]   │   │ orig=orig[] │   │ msg, type   │
              │ stressIdx   │   │ dyn=dyn[]   │   │ onClose     │
              │ shock       │   │ generated   │   └─────────────┘
              │ emi         │   │ types[]     │
              │             │   │             │
              │ Internal:   │   │ Internal:   │
              │ tip state   │   │ tip state   │
              │ svgRef      │   │ svgRef      │
              └─────────────┘   └─────────────┘

User interactions → App state changes → prop changes → child re-renders

BorrowerSelector  ──onChange──► handleBorrower ──► setBid, setGen, setShock, setKey++
FlexSlider        ──onChange──► setFlex, setGen(false)
GenerateButton    ──onClick───► loading(true) → 1.9s → generated(true), key++
ShockButton       ──onClick───► setShock(true), key++
ApproveButton     ──onClick───► notify (only if generated)
ExportButton      ──onClick───► notify (always)
TabButtons        ──onClick───► setTab('chart'|'table')
```
