fig, axes = plt.subplots(1, 2, figsize=(18, 7), facecolor=DARK)
fig.suptitle('  VIZ 17–18: FinOps SQL — YoY Growth & Cohort Retention',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax17 = axes[0]; ax17.set_facecolor(CARD)
yoy = df_finops.dropna(subset=['yoy_growth_pct'])
yoy_bu = yoy.groupby(['bu_parent','tx_year'])['yoy_growth_pct'].mean().reset_index()
for bu, col in zip(yoy_bu['bu_parent'].unique(), [ACCENT, ORANGE, GREEN]):
    d = yoy_bu[yoy_bu['bu_parent']==bu]
    ax17.plot(d['tx_year'], d['yoy_growth_pct'], 'o-', color=col, lw=2.5, ms=7, label=bu)
ax17.axhline(0, color=WHITE, lw=1, ls='--')
ax17.set_xlabel('Year', color=GRAY); ax17.set_ylabel('YoY Growth (%)', color=GRAY)
ax17.set_title('YoY Revenue Growth by BU\n(Partitioned window SQL)', color=WHITE, fontsize=12, fontweight='bold')
ax17.legend(facecolor=CARD, labelcolor=WHITE)

ax18 = axes[1]; ax18.set_facecolor(CARD)
health_churn = df_silver_subs.groupby('health_tier')['churned'].agg(['mean','count']).reset_index()
health_churn['mean'] *= 100
heat_cols = {'Healthy': GREEN, 'At-Risk': ORANGE, 'Critical': RED}
for _, row in health_churn.iterrows():
    bar = ax18.bar(row['health_tier'], row['mean'],
                   color=heat_cols.get(row['health_tier'], GRAY), width=0.45)
    ax18.text(bar[0].get_x()+bar[0].get_width()/2, bar[0].get_height()+0.3,
              f"{row['mean']:.1f}%\n({int(row['count']):,})",
              ha='center', fontsize=11, fontweight='bold', color=WHITE)
ax18.set_ylabel('Churn Rate (%)', color=GRAY)
ax18.set_title('Churn Rate by Health Tier\n(Cox PHM input)', color=WHITE, fontsize=12, fontweight='bold')
ax18.set_ylim(0, health_churn['mean'].max() * 1.35)

plt.tight_layout()
plt.savefig('/content/visuals/viz_17_18_finops_sql.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 17,18 saved')