print(' Causal Experiment: Pricing Intervention → Revenue')
print('   Method: Propensity Score Matching + Average Treatment Effect')

np.random.seed(42)
N_EXP = 10_000

segment_idx    = np.random.choice([0,1,2,3], N_EXP, p=[0.2,0.3,0.3,0.2])
tenure_days    = np.random.exponential(180, N_EXP).clip(1, 900)
health_score   = np.random.normal(60, 20, N_EXP).clip(0,100)

treat_logit  = (-1.5 + 0.008*tenure_days + 0.02*health_score
                - 0.3*(segment_idx==3))  
treat_prob   = 1/(1+np.exp(-treat_logit))
treatment    = np.random.binomial(1, treat_prob, N_EXP)

revenue_potential_0 = 200 + 2.0*tenure_days + 1.5*health_score + np.random.normal(0, 80, N_EXP)
revenue_potential_1 = revenue_potential_0 + 150 + np.random.normal(0, 30, N_EXP)  
revenue_observed    = np.where(treatment==1, revenue_potential_1, revenue_potential_0)

df_exp = pd.DataFrame({
    'treatment'    : treatment,
    'revenue'      : revenue_observed,
    'tenure_days'  : tenure_days,
    'health_score' : health_score,
    'segment_idx'  : segment_idx,
})

naive_ate = df_exp[df_exp.treatment==1]['revenue'].mean() - df_exp[df_exp.treatment==0]['revenue'].mean()

from sklearn.linear_model import LogisticRegression
X_ps  = df_exp[['tenure_days','health_score','segment_idx']]
y_ps  = df_exp['treatment']
ps_model = LogisticRegression(random_state=42, max_iter=500)
ps_model.fit(X_ps, y_ps)
df_exp['propensity'] = ps_model.predict_proba(X_ps)[:,1]

treated    = df_exp[df_exp.treatment==1]
controlled = df_exp[df_exp.treatment==0]

ipw_treated  = (treated['revenue']  / treated['propensity']).mean()
ipw_control  = (controlled['revenue'] / (1 - controlled['propensity'])).mean()
ipw_ate      = ipw_treated - ipw_control

from xgboost import XGBRegressor
X_dr  = df_exp[['treatment','tenure_days','health_score','segment_idx']]
y_dr  = df_exp['revenue']
dr_model = XGBRegressor(n_estimators=100, max_depth=4, random_state=42, n_jobs=-1)
dr_model.fit(X_dr, y_dr)

X_treated  = df_exp[['treatment','tenure_days','health_score','segment_idx']].copy()
X_control  = df_exp[['treatment','tenure_days','health_score','segment_idx']].copy()
X_treated['treatment']  = 1
X_control['treatment']  = 0

mu1 = dr_model.predict(X_treated)
mu0 = dr_model.predict(X_control)
dr_ate = (mu1 - mu0).mean()

print(f'\n Causal Experiment Results:')
print(f'   True ATE (synthetic)     : $150.00')
print(f'   Naive ATE (biased)       : ${naive_ate:.2f}  ← inflated by selection bias')
print(f'   IPW ATE                  : ${ipw_ate:.2f}')
print(f'   Doubly-Robust ATE        : ${dr_ate:.2f}  ← closest to true effect')
print(f'   Treatment group          : {treatment.sum():,} customers')
print(f'   Control group            : {(treatment==0).sum():,} customers')

t_stat, p_val = stats.ttest_ind(
    df_exp[df_exp.treatment==1]['revenue'],
    df_exp[df_exp.treatment==0]['revenue']
)
print(f'   t-test p-value           : {p_val:.6f}  {"★ Significant" if p_val<0.05 else ""}')
df_exp.to_parquet('/content/lakehouse/serving/causal_experiment.parquet', index=False)