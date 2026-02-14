mlflow.set_tracking_uri('/content/mlruns')
mlflow.set_experiment('finops_intelligence')

with mlflow.start_run(run_name='prophet_xgb_ensemble_v2'):
    mlflow.log_param('model_type',          'Prophet+XGBoost Ensemble')
    mlflow.log_param('prophet_seasonality', 'multiplicative')
    mlflow.log_param('xgb_n_estimators',    300)
    mlflow.log_param('forecast_horizon',    '90_days')
    mlflow.log_metric('ensemble_mape',   ensemble_mape)
    mlflow.log_metric('prophet_mape',    prophet_mape)
    mlflow.log_metric('arima_mape',      arima_mape)
    mlflow.log_metric('ensemble_rmse',   ensemble_rmse)
    mlflow.xgboost.log_model(xgb_residual, 'xgb_residual_corrector')
    fc_run = mlflow.active_run().info.run_id

with mlflow.start_run(run_name='cox_phm_churn_v1'):
    mlflow.log_param('model_type',      'Cox Proportional Hazards')
    mlflow.log_param('penalizer',        0.1)
    mlflow.log_param('features',         str(COX_FEATURES))
    mlflow.log_param('lead_time_days',   30)
    mlflow.log_metric('concordance_index', cph.concordance_index_)
    mlflow.log_metric('avg_churn_prob_30d', df_cox.prob_churn_30d.mean())
    mlflow.log_metric('high_risk_count',   (df_cox.risk_band.isin(['High Risk','Critical'])).sum())
    cox_run = mlflow.active_run().info.run_id

with mlflow.start_run(run_name='bgnbd_clv_finops'):
    mlflow.log_param('model_type',   'BG/NBD + GammaGamma')
    mlflow.log_param('penalizer',    0.001)
    mlflow.log_metric('top20_rev_pct', top20_pct)
    mlflow.log_metric('n_customers',   len(rfm_m))
    mlflow.log_metric('avg_clv_12m',   rfm_m.clv_12m.mean())
    clv_run = mlflow.active_run().info.run_id

with mlflow.start_run(run_name='causal_pricing_experiment'):
    mlflow.log_param('estimator',   'Doubly-Robust')
    mlflow.log_metric('naive_ate',  naive_ate)
    mlflow.log_metric('ipw_ate',    ipw_ate)
    mlflow.log_metric('dr_ate',     dr_ate)
    mlflow.log_metric('p_value',    p_val)
    causal_run = mlflow.active_run().info.run_id

print(' MLflow Experiments Logged:')
print(f'   Forecast  [{fc_run[:8]}] : MAPE={ensemble_mape:.1f}% | ARIMA={arima_mape:.1f}%')
print(f'   Cox PHM   [{cox_run[:8]}] : C-index={cph.concordance_index_:.4f}')
print(f'   CLV       [{clv_run[:8]}] : top20={top20_pct:.1%}')
print(f'   Causal    [{causal_run[:8]}] : DR-ATE=${dr_ate:.2f} | p={p_val:.5f}')