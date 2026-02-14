fig, axes = plt.subplots(1, 3, figsize=(22, 7), facecolor=DARK)
fig.suptitle('  VIZ 9–11: Cox PHM Churn — 30-Day Lead Time Prediction',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax9 = axes[0]; ax9.set_facecolor(CARD)
kmf_plot = KaplanMeierFitter()
colors_km = [GREEN, YELLOW, ORANGE, RED]
for seg, col in zip(df_silver_subs['segment'].unique(), colors_km):
    mask = df_silver_subs['segment'] == seg
    kmf_plot.fit(
        df_silver_subs.loc[mask,'churn_day'],
        event_observed=df_silver_subs.loc[mask,'churned'],
        label=seg
    )
    ax9.plot(kmf_plot.survival_function_.index,
             kmf_plot.survival_function_[seg],
             color=col, lw=2.5, label=f'{seg}')
    ax9.fill_between(kmf_plot.survival_function_.index,
                     kmf_plot.confidence_interval_.iloc[:,0],
                     kmf_plot.confidence_interval_.iloc[:,1],
                     alpha=0.08, color=col)
ax9.axvline(30, color=WHITE, lw=1.5, ls='--', label='30-day mark')
ax9.set_xlabel('Days', color=GRAY); ax9.set_ylabel('Survival Probability', color=GRAY)
ax9.set_title('Kaplan-Meier Survival Curves\n(By Customer Segment)', color=WHITE, fontsize=12, fontweight='bold')
ax9.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

ax10 = axes[1]; ax10.set_facecolor(CARD)
hr_df = cph.summary[['exp(coef)','exp(coef) lower 95%','exp(coef) upper 95%']].copy()
hr_df = hr_df.sort_values('exp(coef)', ascending=True)
y_pos = range(len(hr_df))
ax10.barh(y_pos, hr_df['exp(coef)'] - 1,
          xerr=[hr_df['exp(coef)'] - hr_df['exp(coef) lower 95%'],
                hr_df['exp(coef) upper 95%'] - hr_df['exp(coef)']],
          color=[RED if v > 1 else GREEN for v in hr_df['exp(coef)']],
          capsize=4, height=0.6)
ax10.axvline(0, color=WHITE, lw=1.5, ls='--')
ax10.set_yticks(y_pos); ax10.set_yticklabels(hr_df.index, fontsize=9, color=WHITE)
ax10.set_xlabel('Hazard Ratio - 1 (Red=increases churn risk)', color=GRAY)
ax10.set_title('Cox PHM Hazard Ratios\n(Forest Plot)', color=WHITE, fontsize=12, fontweight='bold')

ax11 = axes[2]; ax11.set_facecolor(CARD)
risk_colors = {'Low Risk': GREEN, 'Medium Risk': YELLOW, 'High Risk': ORANGE, 'Critical': RED}
for band, col in risk_colors.items():
    mask = df_cox['risk_band'] == band
    if mask.sum() > 0:
        ax11.hist(df_cox.loc[mask,'prob_churn_30d'], bins=30,
                  alpha=0.65, color=col, label=f'{band} ({mask.sum():,})')
ax11.set_xlabel('P(Churn within 30 days)', color=GRAY)
ax11.set_title('30-Day Churn Probability\n(Cox PHM Risk Bands)', color=WHITE, fontsize=12, fontweight='bold')
ax11.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)

plt.tight_layout()
plt.savefig('/content/visuals/viz_09_10_11_cox_phm.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 9,10,11 saved')