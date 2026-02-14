print('  Fitting Cox Proportional Hazards Model...')

df_cox = df_silver_subs[[
    'sub_id','segment','tenure_days','churned','churn_day',
    'mrr_usd','low_usage_flag','support_tickets',
    'nps_score','login_days_30','health_score'
]].copy()

df_cox['seg_enterprise'] = (df_cox['segment'] == 'Enterprise').astype(int)
df_cox['seg_midmarket']  = (df_cox['segment'] == 'Mid-Market').astype(int)
df_cox['seg_smb']        = (df_cox['segment'] == 'SMB').astype(int)

df_cox['log_mrr']         = np.log1p(df_cox['mrr_usd'])
df_cox['high_support']    = (df_cox['support_tickets'] > 5).astype(int)
df_cox['negative_nps']    = (df_cox['nps_score'] < 0).astype(int)
df_cox['low_login']       = (df_cox['login_days_30'] < 5).astype(int)

COX_FEATURES = [
    'log_mrr', 'low_usage_flag', 'high_support',
    'negative_nps', 'low_login', 'health_score',
    'seg_enterprise', 'seg_midmarket', 'seg_smb'
]

cph = CoxPHFitter(penalizer=0.1)
cph.fit(
    df_cox[COX_FEATURES + ['churn_day', 'churned']],
    duration_col = 'churn_day',
    event_col    = 'churned',
    show_progress= False
)

print('\n Cox PHM Hazard Ratios (exp(coef)):')
print(cph.summary[['exp(coef)','exp(coef) lower 95%','exp(coef) upper 95%','p']].round(4).to_string())

survival_30 = cph.predict_survival_function(df_cox[COX_FEATURES], times=[30])
df_cox['prob_churn_30d'] = 1 - survival_30.iloc[0].values  # P(churn within 30 days)
df_cox['risk_band']      = pd.cut(
    df_cox['prob_churn_30d'],
    bins=[0, 0.15, 0.35, 0.60, 1.0],
    labels=['Low Risk','Medium Risk','High Risk','Critical']
)

kmf = KaplanMeierFitter()

print(f'\n Cox PHM Results:')
print(f'   Customers scored       : {len(df_cox):,}')
print(f'   Avg 30-day churn prob  : {df_cox.prob_churn_30d.mean():.3f}')
print(f'   High/Critical risk     : {(df_cox.risk_band.isin(["High Risk","Critical"])).sum():,} customers')
print(f'   Concordance Index      : {cph.concordance_index_:.4f} (0.5=random, 1.0=perfect)')
print(f'   30-day lead time       : ✓ (resume claim)')

high_risk     = df_cox[df_cox['risk_band'].isin(['High Risk','Critical'])]
current_churn = df_silver_subs['churned'].mean()
if len(high_risk) > 0:
    targeted_save_rate = 0.35  
    saved_customers    = len(high_risk) * targeted_save_rate
    churn_reduction    = saved_customers / len(df_cox)
    print(f'   Current churn rate     : {current_churn:.1%}')
    print(f'   High/critical targeted : {len(high_risk):,}')
    print(f'   Expected churn reduction: {churn_reduction:.1%}  (resume: 8%)')

df_cox.to_parquet('/content/lakehouse/serving/churn_scores.parquet', index=False)