-- =============================================================================
-- ZOMATO & SWIGGY RESTAURANT ANALYTICS - PRODUCTION SQL SUITE
-- Compatible with PostgreSQL, MySQL 8.0+, Snowflake, BigQuery
-- =============================================================================

-- -----------------------------------------------------------------------------
-- SECTION 1: DATABASE SCHEMA & STAGING TABLE DEFINITION
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS zomato_raw (
    url TEXT,
    address TEXT,
    name VARCHAR(255),
    online_order VARCHAR(10),
    book_table VARCHAR(10),
    rate VARCHAR(20),
    votes INT,
    phone TEXT,
    location VARCHAR(100),
    rest_type VARCHAR(150),
    dish_liked TEXT,
    cuisines TEXT,
    approx_cost_for_two VARCHAR(50),
    reviews_list TEXT,
    menu_item TEXT,
    listed_in_type VARCHAR(100),
    listed_in_city VARCHAR(100)
);

-- Cleaned Production Table
CREATE TABLE IF NOT EXISTS zomato_restaurants (
    restaurant_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    online_order_enabled INT NOT NULL, -- 1 for Yes, 0 for No
    book_table_enabled INT NOT NULL,   -- 1 for Yes, 0 for No
    rating NUMERIC(3,2),
    votes INT DEFAULT 0,
    location VARCHAR(100),
    rest_type VARCHAR(150),
    cuisines TEXT,
    primary_cuisine VARCHAR(100),
    approx_cost_two NUMERIC(10,2),
    meal_type VARCHAR(100),
    city VARCHAR(100)
);

-- -----------------------------------------------------------------------------
-- SECTION 2: DATA CLEANING & ETL TRANSFORMATIONS
-- -----------------------------------------------------------------------------

INSERT INTO zomato_restaurants (
    name,
    online_order_enabled,
    book_table_enabled,
    rating,
    votes,
    location,
    rest_type,
    cuisines,
    primary_cuisine,
    approx_cost_two,
    meal_type,
    city
)
SELECT 
    TRIM(name) AS name,
    CASE WHEN LOWER(TRIM(online_order)) = 'yes' THEN 1 ELSE 0 END AS online_order_enabled,
    CASE WHEN LOWER(TRIM(book_table)) = 'yes' THEN 1 ELSE 0 END AS book_table_enabled,
    -- Extract numeric rating from format "4.1/5" or handle nulls/strings
    NULLIF(REGEXP_REPLACE(rate, '[^0-9\.]', '', 'g'), '')::NUMERIC(3,2) AS rating,
    COALESCE(votes, 0) AS votes,
    TRIM(location) AS location,
    TRIM(rest_type) AS rest_type,
    TRIM(cuisines) AS cuisines,
    -- Extract first cuisine as primary_cuisine
    SPLIT_PART(TRIM(cuisines), ',', 1) AS primary_cuisine,
    -- Clean cost for two (remove commas)
    NULLIF(REPLACE(approx_cost_for_two, ',', ''), '')::NUMERIC(10,2) AS approx_cost_two,
    TRIM(listed_in_type) AS meal_type,
    TRIM(listed_in_city) AS city
FROM zomato_raw
WHERE rate IS NOT NULL AND rate NOT IN ('NEW', '-');


-- -----------------------------------------------------------------------------
-- SECTION 3: EXECUTIVE KPI & OVERVIEW METRICS
-- -----------------------------------------------------------------------------

-- KPI 1: Overall Platform Summary
SELECT 
    COUNT(DISTINCT restaurant_id) AS total_restaurants,
    COUNT(DISTINCT location) AS total_localities,
    COUNT(DISTINCT primary_cuisine) AS total_unique_cuisines,
    ROUND(AVG(rating), 2) AS overall_avg_rating,
    ROUND(AVG(approx_cost_two), 2) AS overall_avg_cost_for_two,
    ROUND(SUM(votes), 0) AS total_customer_votes,
    ROUND(100.0 * SUM(online_order_enabled) / COUNT(*), 1) AS pct_online_order_available,
    ROUND(100.0 * SUM(book_table_enabled) / COUNT(*), 1) AS pct_table_booking_available
FROM zomato_restaurants;


-- -----------------------------------------------------------------------------
-- SECTION 4: CUSTOMER BEHAVIOR & CHANNEL IMPACT ANALYSIS
-- -----------------------------------------------------------------------------

-- Impact of Online Order & Table Booking on Average Rating and Engagement (Votes)
SELECT 
    CASE 
        WHEN online_order_enabled = 1 AND book_table_enabled = 1 THEN 'Both Available'
        WHEN online_order_enabled = 1 AND book_table_enabled = 0 THEN 'Online Order Only'
        WHEN online_order_enabled = 0 AND book_table_enabled = 1 THEN 'Table Booking Only'
        ELSE 'Neither Available'
    END AS service_tier,
    COUNT(*) AS restaurant_count,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(votes), 0) AS avg_votes_per_restaurant,
    ROUND(AVG(approx_cost_two), 2) AS avg_cost_for_two
FROM zomato_restaurants
GROUP BY 1
ORDER BY avg_rating DESC;


-- -----------------------------------------------------------------------------
-- SECTION 5: TREND & LOCALITY ADVANCED ANALYTICS (WINDOW FUNCTIONS)
-- -----------------------------------------------------------------------------

-- Query 1: Top 3 Rated Restaurants in Every Locality (Minimum 100 votes)
WITH locality_ranks AS (
    SELECT 
        location,
        name,
        rating,
        votes,
        approx_cost_two,
        DENSE_RANK() OVER(PARTITION BY location ORDER BY rating DESC, votes DESC) AS rank_in_locality
    FROM zomato_restaurants
    WHERE votes >= 100
)
SELECT 
    location,
    rank_in_locality,
    name,
    rating,
    votes,
    approx_cost_two
FROM locality_ranks
WHERE rank_in_locality <= 3
ORDER BY location, rank_in_locality;


-- Query 2: Locality Market Share & Weighted Rating Performance
WITH locality_metrics AS (
    SELECT 
        location,
        COUNT(restaurant_id) AS total_outlets,
        SUM(votes) AS locality_total_votes,
        AVG(rating) AS unweighted_avg_rating,
        -- Weighted rating formula: SUM(rating * votes) / SUM(votes)
        SUM(rating * votes) / NULLIF(SUM(votes), 0) AS weighted_rating,
        AVG(approx_cost_two) AS avg_cost
    FROM zomato_restaurants
    GROUP BY location
)
SELECT 
    location,
    total_outlets,
    locality_total_votes,
    ROUND(unweighted_avg_rating, 2) AS avg_rating,
    ROUND(weighted_rating, 2) AS weighted_rating,
    ROUND(avg_cost, 0) AS avg_cost,
    ROUND(100.0 * total_outlets / SUM(total_outlets) OVER(), 2) AS market_share_pct
FROM locality_metrics
WHERE total_outlets >= 20
ORDER BY locality_total_votes DESC;


-- Query 3: Pricing Tier Distribution & Rating Elasticity
SELECT 
    CASE 
        WHEN approx_cost_two <= 300 THEN '1. Budget (<= 300)'
        WHEN approx_cost_two BETWEEN 301 AND 600 THEN '2. Mid-Range (301-600)'
        WHEN approx_cost_two BETWEEN 601 AND 1200 THEN '3. Premium (601-1200)'
        ELSE '4. Fine Dining (> 1200)'
    END AS price_category,
    COUNT(*) AS restaurant_count,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(votes), 0) AS avg_votes,
    ROUND(100.0 * SUM(online_order_enabled) / COUNT(*), 1) AS online_order_pct
FROM zomato_restaurants
WHERE approx_cost_two IS NOT NULL
GROUP BY 1
ORDER BY 1;


-- Query 4: Top Performing Cuisines by Customer Engagement & Rating Score
SELECT 
    primary_cuisine,
    COUNT(*) AS total_restaurants,
    SUM(votes) AS total_votes,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(approx_cost_two), 2) AS avg_cost_for_two,
    ROUND(SUM(rating * votes) / NULLIF(SUM(votes), 0), 2) AS weighted_cuisine_rating
FROM zomato_restaurants
GROUP BY primary_cuisine
HAVING COUNT(*) >= 15
ORDER BY total_votes DESC
LIMIT 15;
