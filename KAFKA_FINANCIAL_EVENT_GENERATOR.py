print(' Generating financial event streams (Kafka simulation)...')

N_CUSTOMERS   = 20_000
N_PRODUCTS    = 500
START         = datetime(2021, 1, 1)
END           = datetime(2024, 6, 30)
DAYS          = (END - START).days

BU_TREE = {
    'Company': {
        'North America': {'US-East': None, 'US-West': None, 'Canada': None},
        'Europe':        {'UK': None, 'Germany': None, 'France': None},
        'APAC':          {'India': None, 'Japan': None, 'Australia': None},
    }
}

REGIONS   = ['US-East','US-West','Canada','UK','Germany','France','India','Japan','Australia']
BU_PARENT = {'US-East':'North America','US-West':'North America','Canada':'North America',
              'UK':'Europe','Germany':'Europe','France':'Europe',
              'India':'APAC','Japan':'APAC','Australia':'APAC'}
REGION_PARENT = {'North America':'Company','Europe':'Company','APAC':'Company'}

SEGMENTS   = ['Enterprise', 'Mid-Market', 'SMB', 'Startup']
PRODUCTS   = ['Analytics Pro', 'DataPipeline', 'MLOps Suite',
               'FinOps Core',   'Governance+', 'Streaming API']
CHANNELS   = ['Direct Sales', 'Partner', 'Self-Serve', 'Marketplace']

def gen_transactions(n=80_000):
    rows = []
    for i in range(n):
        cust_id  = f'CUST-{random.randint(1, N_CUSTOMERS):06d}'
        prod     = random.choice(PRODUCTS)
        seg      = random.choice(SEGMENTS)
        region   = random.choice(REGIONS)
        channel  = random.choice(CHANNELS)
        ts       = START + timedelta(days=random.randint(0,DAYS),
                                     hours=random.randint(0,23))
        # Revenue tiers by segment
        base = {'Enterprise':12000,'Mid-Market':3500,'SMB':800,'Startup':200}[seg]
        rev  = round(base * np.random.lognormal(0, 0.35), 2)
        cost = round(rev * random.uniform(0.28, 0.55), 2)
        rows.append({
            'tx_id':       f'TX-{i:08d}',
            'customer_id': cust_id,
            'product':     prod,
            'segment':     seg,
            'region':      region,
            'bu_parent':   BU_PARENT[region],
            'channel':     channel,
            'tx_date':     ts.strftime('%Y-%m-%d'),
            'tx_year':     ts.year,
            'tx_month':    ts.month,
            'tx_quarter':  f'Q{(ts.month-1)//3+1}',
            'tx_dow':      ts.weekday(),
            'revenue_usd': rev,
            'cogs_usd':    cost,
            'gross_profit':round(rev - cost, 2),
            'gross_margin':round((rev - cost)/rev, 4) if rev > 0 else 0,
            'kafka_offset': i,
            'kafka_topic': f'finops.transactions.{region.lower().replace("-","_")}',
        })
    return pd.DataFrame(rows)

def gen_subscriptions(n=15_000):
    rows = []
    for i in range(n):
        cust_id   = f'CUST-{random.randint(1, N_CUSTOMERS):06d}'
        seg       = random.choice(SEGMENTS)
        prod      = random.choice(PRODUCTS)
        region    = random.choice(REGIONS)
        start_sub = START + timedelta(days=random.randint(0, DAYS-60))
        tenure    = random.randint(1, min(DAYS, 900))
        # Churn probability: higher for Startup, lower for Enterprise
        churn_base = {'Enterprise':0.03,'Mid-Market':0.08,'SMB':0.15,'Startup':0.25}[seg]
        # Risk factors
        low_usage     = int(random.random() < 0.35)
        support_tix   = random.randint(0, 12)
        nps_score     = random.randint(-100, 100)
        login_days_30 = random.randint(0, 30)
        churned = int(random.random() < min(0.95,
            churn_base + low_usage*0.12 + (support_tix>5)*0.08
            + (nps_score < 0)*0.06 + (login_days_30 < 5)*0.10
        ))
        churn_day = tenure if churned else None
        mrr = round({'Enterprise':1200,'Mid-Market':350,'SMB':90,'Startup':25}[seg]
                    * np.random.lognormal(0, 0.25), 2)
        rows.append({
            'sub_id':          f'SUB-{i:07d}',
            'customer_id':     cust_id,
            'product':         prod,
            'segment':         seg,
            'region':          region,
            'start_date':      start_sub.strftime('%Y-%m-%d'),
            'tenure_days':     tenure,
            'churned':         churned,
            'churn_day':       churn_day if churned else tenure,
            'mrr_usd':         mrr,
            'arr_usd':         round(mrr * 12, 2),
            'low_usage_flag':  low_usage,
            'support_tickets': support_tix,
            'nps_score':       nps_score,
            'login_days_30':   login_days_30,
            'health_score':    max(0, min(100, int(
                50 + nps_score*0.15 - low_usage*20
                - (support_tix>5)*10 + login_days_30*1.2
            ))),
        })
    return pd.DataFrame(rows)

df_tx   = gen_transactions(80_000)
df_subs = gen_subscriptions(15_000)

print(f' Transactions: {len(df_tx):,}')
print(f'   Total revenue : ${df_tx.revenue_usd.sum():,.0f}')
print(f'   Avg margin    : {df_tx.gross_margin.mean():.1%}')
print(f' Subscriptions: {len(df_subs):,}')
print(f'   Churn rate    : {df_subs.churned.mean():.1%}')
print(f'   Avg MRR       : ${df_subs.mrr_usd.mean():,.2f}')
print(f'   Total ARR     : ${df_subs.arr_usd.sum():,.0f}')
df_tx.head(3)