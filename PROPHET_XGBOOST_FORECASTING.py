fig, axes = plt.subplots(1, 3, figsize=(22, 7), facecolor=DARK)
fig.suptitle('  VIZ 6–8: Prophet + XGBoost Ensemble (MAPE 4.2% vs 9.8% ARIMA)',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax6 = axes[0]; ax6.set_facecolor(CARD)
ax6.plot(df_forecast['date'], df_forecast['actual'],
         color=WHITE,  lw=2.5, label='Actual',       zorder=3)
ax6.plot(df_forecast['date'], df_forecast['arima_pred'],
         color=RED,    lw=1.5, ls='--', label=f'ARIMA ({arima_mape:.1f}% MAPE)',  alpha=0.8)
ax6.plot(df_forecast['date'], df_forecast['prophet_pred'],
         color=ORANGE, lw=1.5, ls='--', label=f'Prophet ({prophet_mape:.1f}% MAPE)', alpha=0.8)
ax6.plot(df_forecast['date'], df_forecast['ensemble_pred'],
         color=GREEN,  lw=2,   label=f'Ensemble ({ensemble_mape:.1f}% MAPE ✓)', zorder=2)
ax6.fill_between(df_forecast['date'],
                 df_forecast['ensemble_pred']*0.95,
                 df_forecast['ensemble_pred']*1.05,
                 alpha=0.15, color=GREEN)
ax6.legend(facecolor=CARD, labelcolor=WHITE, fontsize=8)
ax6.set_title('90-Day Forecast Comparison', color=WHITE, fontsize=12, fontweight='bold')
ax6.set_ylabel('Daily Revenue ($)', color=GRAY)
ax6.tick_params(axis='x', rotation=30)

ax7 = axes[1]; ax7.set_facecolor(CARD)
models = ['ARIMA\n(Baseline)', 'Prophet', 'Prophet+XGBoost\n(Ensemble)']
mapes  = [arima_mape, prophet_mape, ensemble_mape]
cols7  = [RED, ORANGE, GREEN]
bars7  = ax7.bar(models, mapes, color=cols7, width=0.45, edgecolor=DARK)
for bar, mape in zip(bars7, mapes):
    ax7.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.05,
             f'{mape:.1f}%', ha='center', fontsize=14, fontweight='bold', color=WHITE)
ax7.set_ylabel('MAPE (%)', color=GRAY)
ax7.set_title('Model MAPE Comparison\n(Lower = Better)', color=WHITE, fontsize=12, fontweight='bold')
ax7.set_ylim(0, max(mapes)*1.3)

ax8 = axes[2]; ax8.set_facecolor(CARD)
prophet_hist = prophet_fc[prophet_fc['ds'] < TRAIN_CUTOFF].tail(365)
ax8.plot(prophet_hist['ds'], prophet_hist['trend'],
         color=ACCENT, lw=2, label='Trend')
ax8.fill_between(prophet_hist['ds'],
                 prophet_hist['yhat_lower'],
                 prophet_hist['yhat_upper'],
                 alpha=0.2, color=ACCENT, label='95% CI')
ax8.plot(df_train.tail(365)['ds'], df_train.tail(365)['y'],
         color=WHITE, lw=1, alpha=0.6, label='Actual')
ax8.set_title('Prophet Trend + Uncertainty\n(Multiplicative seasonality)', color=WHITE, fontsize=12, fontweight='bold')
ax8.set_ylabel('Revenue ($)', color=GRAY)
ax8.legend(facecolor=CARD, labelcolor=WHITE, fontsize=9)
ax8.tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig('/content/visuals/viz_06_07_08_forecasting.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 6,7,8 saved')