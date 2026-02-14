finops_sql = """
WITH
monthly_rev AS (
    SELECT
        region, segment, product,
        tx_year, tx_month,
        SUM(revenue_usd)                            AS monthly_revenue,
        SUM(gross_profit)                           AS monthly_gp,
        AVG(gross_margin)                           AS avg_margin,
        COUNT(DISTINCT customer_id)                 AS active_customers,
        COUNT(*)                                    AS transactions
    FROM tx
    GROUP BY region, segment, product, tx_year, tx_month
),
with_growth AS (
    SELECT *,
        -- MoM Growth
        LAG(monthly_revenue) OVER (
            PARTITION BY region, segment, product
            ORDER BY tx_year, tx_month
        )                                           AS prev_month_rev,
        -- YoY Growth
        LAG(monthly_revenue, 12) OVER (
            PARTITION BY region, segment, product
            ORDER BY tx_year, tx_month
        )                                           AS prev_year_rev,
        -- Rolling 3-month avg (smoothing)
        AVG(monthly_revenue) OVER (
            PARTITION BY region, segment
            ORDER BY tx_year, tx_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        )                                           AS rolling_3m_avg,
        -- Cumulative YTD
        SUM(monthly_revenue) OVER (
            PARTITION BY region, segment, tx_year
            ORDER BY tx_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        )                                           AS ytd_revenue,
        -- Rank within year by revenue
        RANK() OVER (
            PARTITION BY segment, tx_year
            ORDER BY SUM(monthly_revenue) DESC
        )                                           AS revenue_rank_in_year
    FROM monthly_rev
)
SELECT *,
    ROUND((monthly_revenue - prev_month_rev) / NULLIF(prev_month_rev,0) * 100, 2) AS mom_growth_pct,
    ROUND((monthly_revenue - prev_year_rev)  / NULLIF(prev_year_rev, 0) * 100, 2) AS yoy_growth_pct
FROM with_growth
QUALIFY revenue_rank_in_year <= 3  -- Keep top 3 product-regions per segment per year
ORDER BY tx_year, tx_month, monthly_revenue DESC
"""
df_finops = con2.execute(finops_sql).df()
df_finops.to_parquet('/content/lakehouse/gold/finops_metrics.parquet', index=False)

print(f' FinOps metrics: {len(df_finops):,} rows (top-3 QUALIFY filter)')
print(df_finops[['region','segment','tx_year','tx_month','monthly_revenue',
                  'mom_growth_pct','yoy_growth_pct']].head(6).to_string(index=False))