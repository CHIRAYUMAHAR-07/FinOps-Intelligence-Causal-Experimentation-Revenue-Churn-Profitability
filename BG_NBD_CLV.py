fig, axes = plt.subplots(1, 3, figsize=(22, 7), facecolor=DARK)
fig.suptitle('  VIZ 12–14: BG/NBD CLV Model + K-Means Segmentation',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax12 = axes[0]; ax12.set_facecolor(CARD)
clv_vals = rfm_m[rfm_m['clv_12m'] < rfm_m['clv_12m'].quantile(0.98)]['clv_12m']
ax12.hist(clv_vals, bins=50, color=YELLOW, alpha=0.8, edgecolor=DARK)
ax12.axvline(clv_vals.mean(),   color=RED,   lw=2, ls='--', label=f'Mean: ${clv_vals.mean():.0f}')
ax12.axvline(clv_vals.median(), color=GREEN, lw=2, ls='--', label=f'Median: ${clv_vals.median():.0f}')
ax12.set_title('12-Month CLV Distribution\n(BG/NBD Model)', color=WHITE, fontsize=12, fontweight='bold')
ax12.set_xlabel('CLV ($)', color=GRAY)
ax12.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

ax13 = axes[1]; ax13.set_facecolor(CARD)
rfm_s = rfm_m.sort_values('clv_12m', ascending=False)
cum_rev = rfm_s['clv_12m'].cumsum() / rfm_s['clv_12m'].sum() * 100
cum_pct = np.arange(1, len(rfm_s)+1) / len(rfm_s) * 100
ax13.plot(cum_pct, cum_rev.values, color=ACCENT, lw=2.5)
ax13.fill_between(cum_pct, cum_rev.values, alpha=0.12, color=ACCENT)
ax13.axvline(20, color=YELLOW, lw=2, ls='--')
ax13.axhline(top20_pct*100, color=ORANGE, lw=2, ls='--')
ax13.annotate(f'Top 20%\n→ {top20_pct:.0%} revenue',
              xy=(20, top20_pct*100), xytext=(35, top20_pct*100-10),
              color=WHITE, fontsize=10, fontweight='bold',
              arrowprops=dict(arrowstyle='->', color=ORANGE))
ax13.set_xlabel('% Customers', color=GRAY); ax13.set_ylabel('% Revenue (Cumulative)', color=GRAY)
ax13.set_title(f'Pareto: Top 20% = {top20_pct:.0%} Revenue', color=WHITE, fontsize=12, fontweight='bold')

ax14 = axes[2]; ax14.set_facecolor(CARD)
seg_sum = rfm_m.groupby('seg_label').agg(
    avg_clv=('clv_12m','mean'), count=('clv_12m','count')
).sort_values('avg_clv', ascending=True)
bars14 = ax14.barh(seg_sum.index, seg_sum['avg_clv'],
                   color=[YELLOW,GREEN,ORANGE,RED,PURPLE][:len(seg_sum)])
for bar, cnt in zip(bars14, seg_sum['count']):
    ax14.text(bar.get_width()+5, bar.get_y()+bar.get_height()/2,
              f'${bar.get_width():.0f} ({cnt:,})', va='center', fontsize=9, color=WHITE)
ax14.set_xlabel('Avg 12-Month CLV ($)', color=GRAY)
ax14.set_title(f'K-Means Segments (K={optimal_k})\nAvg CLV by Segment', color=WHITE, fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('/content/visuals/viz_12_13_14_clv_kmeans.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 12,13,14 saved')