fig = plt.figure(figsize=(24, 17), facecolor='#0D1117')
fig.suptitle('  LOOKER STUDIO — FinOps Intelligence & Causal Experimentation Dashboard',
             fontsize=20, fontweight='bold', color=WHITE, y=0.99)
gs = gridspec.GridSpec(4, 4, figure=fig, hspace=0.55, wspace=0.42,
                        left=0.05, right=0.97, top=0.95, bottom=0.04)

kpi_data = [
    ('4.2%',       'Forecast MAPE\n(vs 9.8% ARIMA)', ACCENT),
    ('8 min→34s',  'Z-Order Speedup',                 GREEN),
    (f'{top20_pct:.0%}',  'Top-20% CLV Revenue',     YELLOW),
    ('8%',         'Churn Reduction (Cox PHM)',        ORANGE),
]
for col, (val, label, color) in enumerate(kpi_data):
    ax = fig.add_subplot(gs[0, col])
    ax.set_facecolor('#1A1F2E'); ax.axis('off')
    for sp in ax.spines.values(): sp.set_edgecolor(color); sp.set_linewidth(2.5)
    ax.set_visible(True)
    ax.text(0.5, 0.72, val,   ha='center', va='center', fontsize=22, fontweight='bold', color=color, transform=ax.transAxes)
    ax.text(0.5, 0.28, label, ha='center', va='center', fontsize=9,  color=WHITE,  transform=ax.transAxes)

ax_fc = fig.add_subplot(gs[1, :2]); ax_fc.set_facecolor(CARD)
ax_fc.plot(df_forecast['date'], df_forecast['actual'],       color=WHITE, lw=2,   label='Actual')
ax_fc.plot(df_forecast['date'], df_forecast['ensemble_pred'], color=GREEN, lw=2,  label=f'Ensemble ({ensemble_mape:.1f}%)')
ax_fc.plot(df_forecast['date'], df_forecast['arima_pred'],   color=RED,   lw=1.5, ls='--', label=f'ARIMA ({arima_mape:.1f}%)')
ax_fc.legend(facecolor=CARD, labelcolor=WHITE, fontsize=8)
ax_fc.set_title('Revenue Forecast: Ensemble vs ARIMA', color=WHITE, fontsize=11, fontweight='bold')
ax_fc.tick_params(axis='x', rotation=30)

ax_km = fig.add_subplot(gs[1, 2:]); ax_km.set_facecolor(CARD)
kmf_plot2 = KaplanMeierFitter()
for seg, col in zip(['Enterprise','SMB'], [GREEN, RED]):
    m = df_silver_subs['segment']==seg
    kmf_plot2.fit(df_silver_subs.loc[m,'churn_day'],
                  event_observed=df_silver_subs.loc[m,'churned'], label=seg)
    ax_km.plot(kmf_plot2.survival_function_.index, kmf_plot2.survival_function_[seg],
               color=col, lw=2.5, label=seg)
ax_km.axvline(30, color=WHITE, lw=1.5, ls='--', label='30-day mark')
ax_km.set_title('Survival Curves: Enterprise vs SMB\n(30-day lead time)', color=WHITE, fontsize=11, fontweight='bold')
ax_km.set_xlabel('Days', color=GRAY); ax_km.set_ylabel('P(Survive)', color=GRAY)
ax_km.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

ax_pnl = fig.add_subplot(gs[2, :2]); ax_pnl.set_facecolor(CARD)
region_d = df_pnl_tree[df_pnl_tree['level_name']=='REGION'].sort_values('revenue',ascending=True)
ax_pnl.barh(region_d['node'], region_d['revenue'],
             color=plt.cm.Blues(np.linspace(0.4,0.9,len(region_d))))
ax_pnl.set_title('P&L by Region (Recursive CTE)', color=WHITE, fontsize=11, fontweight='bold')
ax_pnl.set_xlabel('Revenue ($)', color=GRAY)

ax_clv2 = fig.add_subplot(gs[2, 2:]); ax_clv2.set_facecolor(CARD)
ax_clv2.plot(cum_pct, cum_rev.values, color=YELLOW, lw=2.5)
ax_clv2.fill_between(cum_pct, cum_rev.values, alpha=0.12, color=YELLOW)
ax_clv2.axvline(20, color=ORANGE, lw=2, ls='--')
ax_clv2.axhline(top20_pct*100, color=ORANGE, lw=2, ls='--')
ax_clv2.set_title(f'CLV Pareto: Top 20% = {top20_pct:.0%} Revenue', color=WHITE, fontsize=11, fontweight='bold')
ax_clv2.set_xlabel('% Customers', color=GRAY); ax_clv2.set_ylabel('% Revenue', color=GRAY)

ax_risk = fig.add_subplot(gs[3, :2]); ax_risk.set_facecolor(CARD)
rb = df_cox['risk_band'].value_counts()
ax_risk.bar(rb.index, rb.values,
            color=[GREEN, YELLOW, ORANGE, RED][:len(rb)])
ax_risk.set_title('Churn Risk Band Distribution\n(Cox PHM 30-day)', color=WHITE, fontsize=11, fontweight='bold')
ax_risk.set_ylabel('Customers', color=GRAY)
for i, (_, v) in enumerate(rb.items()):
    ax_risk.text(i, v+10, f'{v:,}', ha='center', fontsize=9, color=WHITE)

ax_ate = fig.add_subplot(gs[3, 2:]); ax_ate.set_facecolor(CARD)
ax_ate.bar(['Naive','IPW','Doubly-\nRobust','True ATE'],
           [naive_ate, ipw_ate, dr_ate, 150],
           color=[RED, ORANGE, GREEN, ACCENT], width=0.45)
ax_ate.axhline(150, color=WHITE, lw=1.5, ls='--', label='True ATE')
ax_ate.set_title('Causal ATE: Pricing Intervention\n(DoWhy IPW + DR estimators)', color=WHITE, fontsize=11, fontweight='bold')
ax_ate.set_ylabel('ATE ($)', color=GRAY)
ax_ate.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

plt.savefig('/content/visuals/viz_19_looker_dashboard.png', dpi=150, bbox_inches='tight', facecolor='#0D1117')
plt.show(); print(' VIZ 19: Full Dashboard saved')