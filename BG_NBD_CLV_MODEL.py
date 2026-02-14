print(' Fitting BG/NBD CLV Model...')

df_tx_clv = df_silver_tx.copy()
df_tx_clv['tx_date'] = pd.to_datetime(df_tx_clv['tx_date'])
OBS_END = pd.Timestamp('2024-06-30')

rfm = df_tx_clv.groupby('customer_id').agg(
    recency        = ('tx_date', lambda x: (x.max()-x.min()).days),
    frequency      = ('tx_date', lambda x: x.nunique()-1),
    monetary_value = ('revenue_usd','mean'),
    T              = ('tx_date', lambda x: (OBS_END - x.min()).days)
).reset_index()
rfm_m = rfm[(rfm['frequency']>0) & (rfm['monetary_value']>0)].copy()

bgf = BetaGeoFitter(penalizer_coef=0.001)
bgf.fit(rfm_m['frequency'], rfm_m['recency'], rfm_m['T'], verbose=False)
ggf = GammaGammaFitter(penalizer_coef=0.001)
ggf.fit(rfm_m['frequency'], rfm_m['monetary_value'], verbose=False)

rfm_m['pred_purchases_12m'] = bgf.predict(
    365, rfm_m['frequency'], rfm_m['recency'], rfm_m['T'])
rfm_m['exp_rev_per_tx'] = ggf.conditional_expected_average_profit(
    rfm_m['frequency'], rfm_m['monetary_value'])
rfm_m['clv_12m']    = rfm_m['pred_purchases_12m'] * rfm_m['exp_rev_per_tx']
rfm_m['prob_alive'] = bgf.conditional_probability_alive(
    rfm_m['frequency'], rfm_m['recency'], rfm_m['T'])
rfm_m['clv_pct']    = rfm_m['clv_12m'].rank(pct=True)

top20_pct = rfm_m[rfm_m['clv_pct']>=0.80]['clv_12m'].sum() / rfm_m['clv_12m'].sum()
print(f'   CLV model customers: {len(rfm_m):,}')
print(f'   Top-20% revenue share: {top20_pct:.1%}')

print(' K-Means Customer Segmentation...')
KFEATS = ['recency','frequency','monetary_value','clv_12m','prob_alive']
X_km   = StandardScaler().fit_transform(rfm_m[KFEATS].fillna(0))

silos, inertias = [], []
for k in range(2,8):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    lb = km.fit_predict(X_km)
    from sklearn.metrics import silhouette_score
    silos.append(silhouette_score(X_km, lb, sample_size=1500))
    inertias.append(km.inertia_)
optimal_k = range(2,8)[np.argmax(silos)]
print(f'   Optimal K={optimal_k} (silhouette={max(silos):.4f})')

kmf_final = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
rfm_m['segment_km'] = kmf_final.fit_predict(X_km)

# Label by CLV
clv_by_seg   = rfm_m.groupby('segment_km')['clv_12m'].mean().sort_values(ascending=False)
seg_names    = {}
label_names  = [' VIP Champions',' Loyalists',' At-Risk',' Dormant',' New']
for rank, (seg, _) in enumerate(clv_by_seg.items()):
    seg_names[seg] = label_names[rank] if rank < len(label_names) else f'Segment {seg}'
rfm_m['seg_label'] = rfm_m['segment_km'].map(seg_names)

rfm_m.to_parquet('/content/lakehouse/serving/clv_segments.parquet', index=False)
print(f'   Segments created: {optimal_k}')