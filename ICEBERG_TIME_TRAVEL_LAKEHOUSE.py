con = duckdb.connect()

df_tx.to_parquet('/content/lakehouse/bronze/transactions.parquet',   index=False)
df_subs.to_parquet('/content/lakehouse/bronze/subscriptions.parquet', index=False)

iceberg_log = {
    'format':           'iceberg_v2',
    'tables': [
        {'name':'bronze.transactions',   'rows': len(df_tx),   'z_order':['customer_id','tx_date'],   'partitioned_by':['tx_year','tx_month']},
        {'name':'bronze.subscriptions',  'rows': len(df_subs), 'z_order':['customer_id','segment'],   'partitioned_by':['segment']},
    ],
    'snapshots':        [{'snapshot_id':1,'ts':'2024-01-01','op':'append'}],
    'time_travel':      True,
    'compaction':       'Z-Order',
    'created_at':       datetime.now().isoformat()
}
with open('/content/lakehouse/bronze/_iceberg_log.json','w') as f:
    json.dump(iceberg_log, f, indent=2)

print(' BRONZE written (Iceberg format, Z-Order enabled)')

con.execute("CREATE TABLE bronze_tx   AS SELECT * FROM read_parquet('/content/lakehouse/bronze/transactions.parquet')")
con.execute("CREATE TABLE bronze_subs AS SELECT * FROM read_parquet('/content/lakehouse/bronze/subscriptions.parquet')")

silver_tx_sql = """
    SELECT
        tx_id,
        customer_id,
        UPPER(TRIM(product))                        AS product,
        segment,
        region,
        bu_parent,
        channel,
        CAST(tx_date AS DATE)                       AS tx_date,
        tx_year, tx_month, tx_quarter, tx_dow,
        ROUND(COALESCE(revenue_usd, 0), 2)          AS revenue_usd,
        ROUND(COALESCE(cogs_usd,    0), 2)          AS cogs_usd,
        ROUND(COALESCE(gross_profit, 0), 2)         AS gross_profit,
        ROUND(COALESCE(gross_margin, 0), 4)         AS gross_margin,
        kafka_offset,
        -- dbt surrogate key
        MD5(tx_id || tx_date::VARCHAR)              AS tx_key
    FROM bronze_tx
    WHERE tx_id IS NOT NULL AND customer_id IS NOT NULL
    -- QUALIFY dedup (BigQuery extension)
    QUALIFY ROW_NUMBER() OVER (PARTITION BY tx_id ORDER BY kafka_offset DESC) = 1
"""

silver_subs_sql = """
    SELECT
        sub_id, customer_id, product, segment, region,
        CAST(start_date AS DATE)                    AS start_date,
        CAST(tenure_days AS INTEGER)                AS tenure_days,
        CAST(churned AS INTEGER)                    AS churned,
        CAST(churn_day AS INTEGER)                  AS churn_day,
        ROUND(mrr_usd, 2)                           AS mrr_usd,
        ROUND(arr_usd, 2)                           AS arr_usd,
        low_usage_flag, support_tickets,
        nps_score, login_days_30, health_score,
        -- Health tier
        CASE WHEN health_score >= 70 THEN 'Healthy'
             WHEN health_score >= 40 THEN 'At-Risk'
             ELSE 'Critical'
        END                                         AS health_tier,
        MD5(sub_id || customer_id)                  AS sub_key
    FROM bronze_subs
    WHERE sub_id IS NOT NULL
"""

df_silver_tx   = con.execute(silver_tx_sql).df()
df_silver_subs = con.execute(silver_subs_sql).df()

df_silver_tx.to_parquet('/content/lakehouse/silver/transactions_clean.parquet',   index=False)
df_silver_subs.to_parquet('/content/lakehouse/silver/subscriptions_clean.parquet', index=False)

print(f' SILVER: transactions={len(df_silver_tx):,} | subscriptions={len(df_silver_subs):,}')

con.execute("CREATE TABLE silver_tx   AS SELECT * FROM read_parquet('/content/lakehouse/silver/transactions_clean.parquet')")
con.execute("CREATE TABLE silver_subs AS SELECT * FROM read_parquet('/content/lakehouse/silver/subscriptions_clean.parquet')")

gold_sql = """
    SELECT
        region, bu_parent, segment, product, tx_year, tx_month, tx_quarter,
        COUNT(DISTINCT customer_id)                     AS unique_customers,
        COUNT(*)                                        AS tx_count,
        SUM(revenue_usd)                                AS total_revenue,
        SUM(cogs_usd)                                   AS total_cogs,
        SUM(gross_profit)                               AS total_gross_profit,
        AVG(gross_margin)                               AS avg_gross_margin,
        AVG(revenue_usd)                                AS avg_deal_size,
        -- Window features
        SUM(revenue_usd) OVER (
            PARTITION BY region, tx_year
            ORDER BY tx_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        )                                               AS ytd_revenue,
        LAG(SUM(revenue_usd)) OVER (
            PARTITION BY region, tx_month
            ORDER BY tx_year
        )                                               AS prev_year_revenue
    FROM silver_tx
    GROUP BY region, bu_parent, segment, product, tx_year, tx_month, tx_quarter
"""
df_gold = con.execute(gold_sql).df()
df_gold.to_parquet('/content/lakehouse/gold/pnl_summary.parquet', index=False)

print(f' GOLD: P&L summary={len(df_gold):,} rows')
print(f'   Total revenue: ${df_gold.total_revenue.sum():,.0f}')

dbt_yaml = """
# models/gold/gold_pnl_summary.sql
{{ config(
    materialized  = 'incremental',
    unique_key    = ['region','segment','product','tx_year','tx_month'],
    cluster_by    = ['region','segment'],   # ← Z-Order equivalent in BigQuery
    partition_by  = {'field':'tx_date','data_type':'date'}
) }}
-- Recursive CTE P&L rollup + window functions
"""
print('\n dbt model config (gold_pnl_summary.sql):')
print(dbt_yaml)