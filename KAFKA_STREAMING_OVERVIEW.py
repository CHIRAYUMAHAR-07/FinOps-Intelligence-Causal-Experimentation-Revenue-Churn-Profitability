fig, axes = plt.subplots(1, 3, figsize=(20, 6), facecolor=DARK)
fig.suptitle('📡  VIZ 1–3: Financial Event Streams (Kafka Topics)',
             fontsize=15, fontweight='bold', color=WHITE, y=1.02)

av1 = axes[0]; av1.set_facecolor(CARD)
seg_rev = df_tx.groupby('segment')['revenue_usd'].sum().sort_values(ascending=True)
colors1 = [YELLOW, GREEN, ACCENT, ORANGE]
av1.barh(seg_rev.index, seg_rev.values, color=colors1)
for i, v in enumerate(seg_rev.values):
    av1.text(v+5000, i, f'${v/1e6:.1f}M', va='center', fontsize=10, color=WHITE)
av1.set_title('Revenue by Segment\n(Kafka transactions)', color=WHITE, fontsize=12, fontweight='bold')
av1.set_xlabel('Revenue ($)', color=GRAY)

av2 = axes[1]; av2.set_facecolor(CARD)
monthly = df_tx.groupby(['tx_year','tx_month'])['revenue_usd'].sum().reset_index()
monthly['period'] = monthly['tx_year'].astype(str) + '-' + monthly['tx_month'].astype(str).str.zfill(2)
monthly = monthly.sort_values(['tx_year','tx_month'])
av2.plot(range(len(monthly)), monthly['revenue_usd'], color=ACCENT, lw=2.5, marker='o', ms=4)
av2.fill_between(range(len(monthly)), monthly['revenue_usd'], alpha=0.12, color=ACCENT)
av2.set_xticks(range(0,len(monthly),6))
av2.set_xticklabels(monthly['period'].iloc[::6].values, rotation=30, fontsize=8)
av2.set_title('Monthly Revenue\n(Kafka event stream)', color=WHITE, fontsize=12, fontweight='bold')
av2.set_ylabel('Revenue ($)', color=GRAY)

av3 = axes[2]; av3.set_facecolor(CARD)
prod_margin = df_tx.groupby('product')['gross_margin'].mean().sort_values()
av3.barh(prod_margin.index, prod_margin.values*100,
         color=plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(prod_margin))))
av3.axvline(prod_margin.mean()*100, color=WHITE, lw=1.5, ls='--', label=f'Avg: {prod_margin.mean():.1%}')
av3.set_title('Gross Margin % by Product\n(FinOps P&L)', color=WHITE, fontsize=12, fontweight='bold')
av3.set_xlabel('Gross Margin (%)', color=GRAY)
av3.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

plt.tight_layout()
plt.savefig('/content/visuals/viz_01_02_03_kafka_streams.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 1,2,3 saved')