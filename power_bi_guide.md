# Power BI Dashboard Blueprint & DAX Guide

This guide details the exact architecture, data modeling schema, DAX measures, and visual design specifications required to build an executive **Zomato & Swiggy Restaurant Analytics** dashboard in Power BI.

---

## 1. Data Model Architecture (Star Schema)

Import `outputs/cleaned_zomato.csv` into Power BI Desktop via **Power Query Editor**.

### Fact & Dimension Tables Setup:

1. **`Fact_Restaurants`** (Primary Fact Table):
   - `restaurant_id` (Primary Key / Index)
   - `name`
   - `rating` (Decimal Number)
   - `votes` (Whole Number)
   - `approx_cost(for_two_people)` (Fixed Decimal Currency)
   - `online_order` (1 / 0 Binary integer)
   - `book_table` (1 / 0 Binary integer)
   - `location_key` (Foreign Key -> `Dim_Location`)
   - `cuisine_key` (Foreign Key -> `Dim_Cuisine`)
   - `rest_type_key` (Foreign Key -> `Dim_RestType`)

2. **`Dim_Location`**:
   - `location_key`
   - `location` (Neighborhood Name, Data Category: City/District)
   - `listed_in(city)`

3. **`Dim_Cuisine`**:
   - `cuisine_key`
   - `primary_cuisine`
   - `is_multi_cuisine` (True/False)

4. **`Dim_PriceTier`**:
   - `price_tier_key`
   - `tier_name` ("Budget", "Mid-Range", "Premium", "Fine Dining")
   - `min_cost` / `max_cost`

---

## 2. DAX Measures Suite

Create a dedicated measure table named `_Measures` and add the following DAX calculations:

```dax
// -----------------------------------------------------------------------------
// Core Volume & Metric KPIs
// -----------------------------------------------------------------------------

Total Restaurants = 
COUNTROWS(Fact_Restaurants)

Total Votes = 
SUM(Fact_Restaurants[votes])

Average Rating = 
AVERAGE(Fact_Restaurants[rating])

Average Cost for Two = 
AVERAGE(Fact_Restaurants[approx_cost(for_two_people)])

// -----------------------------------------------------------------------------
// Weighted Rating Calculation (Solves bias from low-vote restaurants)
// Formula: SUM(Rating * Votes) / SUM(Votes)
// -----------------------------------------------------------------------------

Weighted Rating = 
DIVIDE(
    SUMX(Fact_Restaurants, Fact_Restaurants[rating] * Fact_Restaurants[votes]),
    SUM(Fact_Restaurants[votes]),
    BLANK()
)

// -----------------------------------------------------------------------------
// Service Availability Penetration Rates (%)
// -----------------------------------------------------------------------------

Online Order Penetration % = 
DIVIDE(
    CALCULATE(COUNTROWS(Fact_Restaurants), Fact_Restaurants[online_order] = 1),
    COUNTROWS(Fact_Restaurants),
    0
) * 100

Table Booking Penetration % = 
DIVIDE(
    CALCULATE(COUNTROWS(Fact_Restaurants), Fact_Restaurants[book_table] = 1),
    COUNTROWS(Fact_Restaurants),
    0
) * 100

// -----------------------------------------------------------------------------
// Rating Tier Classification Count
// -----------------------------------------------------------------------------

High Rated Outlets (>= 4.0) = 
CALCULATE(
    COUNTROWS(Fact_Restaurants),
    Fact_Restaurants[rating] >= 4.0
)

High Engagement Outlets (Votes > 500) = 
CALCULATE(
    COUNTROWS(Fact_Restaurants),
    Fact_Restaurants[votes] > 500
)

// -----------------------------------------------------------------------------
// Locality Market Share & Dynamic Rankings
// -----------------------------------------------------------------------------

Locality Rank by Votes = 
RANKX(
    ALLSELECTED(Dim_Location[location]),
    [Total Votes],
    ,
    DESC,
    Dense
)

Locality Share of Total Outlets % = 
DIVIDE(
    [Total Restaurants],
    CALCULATE([Total Restaurants], ALL(Dim_Location[location])),
    0
) * 100

// -----------------------------------------------------------------------------
// Channel Impact Lift Analysis
// -----------------------------------------------------------------------------

Rating Diff Online vs Offline = 
CALCULATE([Average Rating], Fact_Restaurants[online_order] = 1) - 
CALCULATE([Average Rating], Fact_Restaurants[online_order] = 0)
```

---

## 3. Multi-Tab Dashboard Layout & Visual Specifications

### Page 1: Executive KPI Overview
- **Header**: Zomato Platform Performance Overview (Theme Colors: Primary `#E23744`, Dark `#1C1C1C`).
- **Top Summary Cards**: 5 Cards showing `Total Restaurants`, `Average Rating`, `Weighted Rating`, `Average Cost for Two`, `Total Votes`.
- **Visual 1 (Scatter Chart)**: Cost for Two (X-Axis) vs Average Rating (Y-Axis), Size by `Total Votes`, Legend by `Price Tier`.
- **Visual 2 (Clustered Column Chart)**: Rating Distribution by Service Availability (`Online Order Only`, `Table Booking Only`, `Both`, `None`).
- **Visual 3 (Donut Chart)**: Percentage of Outlets offering Online Ordering.

### Page 2: Locality & Market Concentration Analysis
- **Top Locality Bar Chart**: Top 15 Localities by `Total Outlets` & `Total Votes`.
- **Matrix Table**: Locality | Outlet Count | Market Share % | Avg Rating | Weighted Rating | Avg Cost for Two.
- **Slicers**: Locality Multi-select, City Filter, Meal Type (`Delivery`, `Dine-out`, `Cafes`, `Buffet`).

### Page 3: Pricing & Customer Behavior Deep Dive
- **Price Category Bins (Stacked Bar Chart)**: Count of Outlets across Budget (<=300), Mid-Range (301-600), Premium (601-1200), Fine Dining (>1200).
- **Cuisine Rating Tree Map**: Top 20 Cuisines colored by `Weighted Rating` and sized by `Total Outlets`.
- **Interaction Rules**: Slicing by Cuisine cross-filters the Price Tier distribution and Locality matrix.
