fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=DARK)
fig.suptitle('  VIZ 15–16: Causal Experimentation — Pricing ATE (DoWhy / IPW / DR)',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax15 = axes[0]; ax15.set_facecolor(CARD)
estimators = ['Naive\n(Biased)', 'IPW', 'Doubly-Robust\n(Unbiased)', 'True ATE\n(Synthetic)']
ates       = [naive_ate, ipw_ate, dr_ate, 150.0]
cols15     = [RED, ORANGE, GREEN, ACCENT]
bars15 = ax15.bar(estimators, ates, color=cols15, width=0.5, edgecolor=DARK)
for bar, v in zip(bars15, ates):
    ax15.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
              f'${v:.0f}', ha='center', fontsize=12, fontweight='bold', color=WHITE)
ax15.axhline(150, color=WHITE, lw=1.5, ls='--', label='True ATE = $150')
ax15.set_ylabel('ATE Estimate ($)', color=GRAY)
ax15.set_title('Causal ATE Estimators\n(Pricing Intervention)', color=WHITE, fontsize=12, fontweight='bold')
ax15.legend(facecolor=CARD, labelcolor=WHITE)

ax16 = axes[1]; ax16.set_facecolor(CARD)
ax16.hist(df_exp[df_exp.treatment==0]['revenue'].clip(0,3000),
          bins=50, alpha=0.55, color=GRAY,  density=True, label='Control')
ax16.hist(df_exp[df_exp.treatment==1]['revenue'].clip(0,3000),
          bins=50, alpha=0.55, color=GREEN, density=True, label='Treatment')
ax16.axvline(df_exp[df_exp.treatment==0]['revenue'].mean(), color=GRAY,  lw=2, ls='--')
ax16.axvline(df_exp[df_exp.treatment==1]['revenue'].mean(), color=GREEN, lw=2, ls='--')
ax16.set_xlabel('Revenue ($)', color=GRAY)
ax16.set_title(f'Revenue Distribution\nTreatment vs Control (p={p_val:.5f})',
               color=WHITE, fontsize=12, fontweight='bold')
ax16.legend(facecolor=CARD, labelcolor=WHITE)

plt.tight_layout()
plt.savefig('/content/visuals/viz_15_16_causal.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 15,16 saved')