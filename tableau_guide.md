# Tableau Dashboard Blueprint & Calculated Fields Guide

This blueprint provides step-by-step instructions for constructing a production-ready **Zomato Restaurant Analytics Dashboard** in Tableau Desktop / Tableau Cloud.

---

## 1. Data Connection & Metadata Setup

1. Connect to `outputs/cleaned_zomato.csv`.
2. Ensure the following Data Types are assigned:
   - `rate`: Decimal (`#.#`)
   - `votes`: Whole Number (`#`)
   - `approx_cost(for_two_people)`: Decimal / Currency (`₹`)
   - `online_order`: Dimension / Discrete Binary (`1` = Yes, `0` = No)
   - `book_table`: Dimension / Discrete Binary (`1` = Yes, `0` = No)
   - `location`: Geographic Role -> City / Neighborhood

---

## 2. Tableau Calculated Fields (LOD Expressions & Analytics)

Create the following calculated fields in Tableau:

### 1. Weighted Average Rating (Level of Detail LOD)
```tableau
// Formulated to eliminate distortion from low-vote venues
SUM([rate] * [votes]) / SUM([votes])
```

### 2. Locality Average Rating (Fixed LOD)
```tableau
// Computes locality baseline rating regardless of view filters
{ FIXED [location] : AVG([rate]) }
```

### 3. Price Category Bins
```tableau
IF [approx_cost(for_two_people)] <= 300 THEN "1. Budget (<= 300)"
ELSEIF [approx_cost(for_two_people)] <= 600 THEN "2. Mid-Range (301-600)"
ELSEIF [approx_cost(for_two_people)] <= 1200 THEN "3. Premium (601-1200)"
ELSE "4. Fine Dining (> 1200)"
END
```

### 4. Service Tier Combination
```tableau
IF [online_order] = 1 AND [book_table] = 1 THEN "Both Online Order & Booking"
ELSEIF [online_order] = 1 AND [book_table] = 0 THEN "Online Order Only"
ELSEIF [online_order] = 0 AND [book_table] = 1 THEN "Table Booking Only"
ELSE "Neither Available"
END
```

### 5. High-Engagement Benchmark Flag
```tableau
IF [votes] >= 500 AND [rate] >= 4.0 THEN "Flagship Star"
ELSEIF [votes] >= 500 AND [rate] < 4.0 THEN "High Volume / Underperformer"
ELSEIF [votes] < 500 AND [rate] >= 4.0 THEN "Niche Quality Gem"
ELSE "Standard Outlet"
END
```

---

## 3. Worksheet Visual Layout & Chart Setup

### Sheet 1: Executive KPI Cards (Single Sheet / Container)
- **Rows**: Measure Names (`Total Outlets`, `Avg Rating`, `Weighted Rating`, `Avg Cost for Two`)
- **Text**: Measure Values
- **Marks**: Custom KPI Tiles with light gray border background.

### Sheet 2: Locality Density & Performance Matrix (Dual Axis Bar Chart)
- **Columns**: `SUM(votes)`, `AVG(rate)` (Dual Axis)
- **Rows**: `location` (Sorted descending by `SUM(votes)`)
- **Color**: `AVG(rate)` using color palette `Red-Yellow-Green Diverging`.

### Sheet 3: Price Elasticity Bubble Plot
- **Columns**: `approx_cost(for_two_people)`
- **Rows**: `rate`
- **Size**: `SUM(votes)`
- **Color**: `Price Category Bins`
- **Tooltip**: `Name`, `Location`, `Cuisines`, `Votes`, `Rate`.

### Sheet 4: Cuisine Breakdown Tree Map
- **Marks Card**: Tree Map
- **Size**: `COUNT(cleaned_zomato.csv)` (Outlet Count)
- **Color**: `[Weighted Average Rating]`

---

## 4. Tableau Dashboard Interactivity & Storyboard

1. **Top Container**: Filters for `Location`, `Listed In (Type)`, `Price Category Bins`.
2. **Dashboard Action (Filter Action)**:
   - *Source*: Locality Density Chart (`Sheet 2`)
   - *Target*: All worksheets
   - *Run Action on*: Select (Clearing selection resets filters).
3. **Tooltip Action**: Hovering over any bubble in Sheet 3 displays the detailed restaurant scorecard.
