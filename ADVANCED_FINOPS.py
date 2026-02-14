fig, axes = plt.subplots(1, 2, figsize=(18, 7), facecolor=DARK)
fig.suptitle('  VIZ 20–21: Profitability Waterfall + MRR Cohort',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax20 = axes[0]; ax20.set_facecolor(CARD)
bu_summary = df_tx.groupby('bu_parent').agg(
    revenue=('revenue_usd','sum'), cogs=('cogs_usd','sum'),
    gp=('gross_profit','sum')
).reset_index().sort_values('gp', ascending=False)
running = 0
wfall_data = []
for _, row in bu_summary.iterrows():
    wfall_data.append({'bu': row['bu_parent'], 'start': running, 'gp': row['gp']})
    running += row['gp']
wfall_data.append({'bu': 'TOTAL', 'start': 0, 'gp': running})
for i, d in enumerate(wfall_data):
    color = GREEN if d['bu']=='TOTAL' else ACCENT
    ax20.bar(d['bu'], d['gp'], bottom=d['start'] if d['bu']!='TOTAL' else 0,
             color=color, edgecolor=DARK, width=0.55)
    ax20.text(i, d['start']+d['gp']+50000, f'${d["gp"]/1e6:.1f}M',
              ha='center', fontsize=10, fontweight='bold', color=WHITE)
ax20.set_title('Gross Profit Waterfall by BU\n(P&L rollup)', color=WHITE, fontsize=12, fontweight='bold')
ax20.set_ylabel('Gross Profit ($)', color=GRAY)

ax21 = axes[1]; ax21.set_facecolor(CARD)
mrr_seg = df_subs.groupby(['segment'])['mrr_usd'].agg(['sum','mean','count']).reset_index()
cols21  = [YELLOW, GREEN, ORANGE, ACCENT]
x21     = range(len(mrr_seg))
ax21.bar(x21, mrr_seg['sum'], color=cols21, edgecolor=DARK)
ax21b = ax21.twinx()
ax21b.plot(x21, mrr_seg['mean'], 'D-', color=WHITE, lw=2, ms=8, label='Avg MRR')
ax21.set_xticks(x21); ax21.set_xticklabels(mrr_seg['segment'], color=WHITE)
ax21.set_ylabel('Total MRR ($)', color=GRAY)
ax21b.set_ylabel('Avg MRR/customer ($)', color=WHITE)
ax21.set_title('MRR by Segment\n(Subscription analytics)', color=WHITE, fontsize=12, fontweight='bold')
ax21b.legend(facecolor=CARD, labelcolor=WHITE)

plt.tight_layout()
plt.savefig('/content/visuals/viz_20_21_advanced.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 20,21 saved')
print('\n All 21 visualizations complete!')