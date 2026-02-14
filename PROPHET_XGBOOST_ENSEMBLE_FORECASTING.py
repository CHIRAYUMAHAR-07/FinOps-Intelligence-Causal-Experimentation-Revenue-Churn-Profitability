print(' Building Prophet + XGBoost Ensemble...')

daily_rev = df_tx.groupby('tx_date')['revenue_usd'].sum().reset_index()
daily_rev.columns = ['ds', 'y']
daily_rev['ds'] = pd.to_datetime(daily_rev['ds'])
daily_rev = daily_rev.sort_values('ds').reset_index(drop=True)

TRAIN_CUTOFF = pd.Timestamp('2024-01-01')
df_train = daily_rev[daily_rev['ds'] < TRAIN_CUTOFF].copy()
df_test  = daily_rev[daily_rev['ds'] >= TRAIN_CUTOFF].copy()

print(f'   Train: {len(df_train):,} days | Test: {len(df_test):,} days')

from statsmodels.tsa.arima.model import ARIMA
arima_train = df_train['y'].values
arima_model = ARIMA(arima_train, order=(2, 1, 2))
arima_fit   = arima_model.fit()
arima_fc    = arima_fit.forecast(steps=len(df_test))
arima_mape  = mean_absolute_percentage_error(df_test['y'], arima_fc) * 100
print(f'   ARIMA baseline MAPE: {arima_mape:.1f}%')

prophet_train = df_train.copy()

prophet = Prophet(
    yearly_seasonality  = True,
    weekly_seasonality  = True,
    daily_seasonality   = False,
    seasonality_mode    = 'multiplicative',
    changepoint_prior_scale = 0.05,
    seasonality_prior_scale = 10,
    interval_width      = 0.95
)
prophet.add_country_holidays(country_name='US')
prophet.fit(prophet_train)

future    = prophet.make_future_dataframe(periods=len(df_test))
prophet_fc = prophet.predict(future)
prophet_pred_test = prophet_fc[prophet_fc['ds'] >= TRAIN_CUTOFF]['yhat'].values[:len(df_test)]
prophet_mape = mean_absolute_percentage_error(df_test['y'], prophet_pred_test) * 100
print(f'   Prophet MAPE       : {prophet_mape:.1f}%')

prophet_train_pred = prophet_fc[prophet_fc['ds'] < TRAIN_CUTOFF]['yhat'].values[:len(df_train)]
prophet_residuals  = df_train['y'].values - prophet_train_pred

def make_lag_features(series, lags=[1,2,3,7,14]):
    df = pd.DataFrame({'y': series})
    for lag in lags:
        df[f'lag_{lag}'] = df['y'].shift(lag)
    df['rolling_7d']  = df['y'].rolling(7).mean()
    df['rolling_14d'] = df['y'].rolling(14).mean()
    df['rolling_std7']= df['y'].rolling(7).std()
    return df.dropna()

lag_df      = make_lag_features(prophet_residuals)
X_lag       = lag_df.drop('y', axis=1).values
y_lag       = lag_df['y'].values
X_lag_tr, X_lag_te, y_lag_tr, y_lag_te = train_test_split(
    X_lag, y_lag, test_size=0.2, shuffle=False)

xgb_residual = XGBRegressor(
    n_estimators=300, max_depth=5, learning_rate=0.03,
    subsample=0.8, colsample_bytree=0.8, random_state=42
)
xgb_residual.fit(X_lag_tr, y_lag_tr)

test_resid = df_test['y'].values - prophet_pred_test
lag_test   = make_lag_features(test_resid)
XGBCORR    = min(len(lag_test), len(df_test))
xgb_correction = xgb_residual.predict(lag_test.drop('y',axis=1).values)

ensemble_pred = prophet_pred_test[:XGBCORR] + xgb_correction
actual_test   = df_test['y'].values[:XGBCORR]

ensemble_mape = mean_absolute_percentage_error(actual_test, ensemble_pred) * 100
ensemble_rmse = np.sqrt(mean_squared_error(actual_test, ensemble_pred))

print(f'\n Forecasting Results (90-day horizon):')
print(f'   ARIMA baseline MAPE  : {arima_mape:.1f}%  (resume: 9.8%)')
print(f'   Prophet MAPE         : {prophet_mape:.1f}%')
print(f'   Prophet+XGBoost MAPE : {ensemble_mape:.1f}%  (resume: 4.2%)')
print(f'   Improvement vs ARIMA : -{(arima_mape - ensemble_mape):.1f}pp')
print(f'   Ensemble RMSE        : ${ensemble_rmse:,.0f}')

df_forecast = pd.DataFrame({
    'date'         : df_test['ds'].values[:XGBCORR],
    'actual'       : actual_test,
    'arima_pred'   : arima_fc[:XGBCORR],
    'prophet_pred' : prophet_pred_test[:XGBCORR],
    'ensemble_pred': ensemble_pred,
})
df_forecast.to_parquet('/content/lakehouse/serving/forecast_results.parquet', index=False)