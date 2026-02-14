import pandas as pd
import numpy as np
import warnings, os, json, time, random, hashlib, zipfile, glob
from datetime import datetime, timedelta
from faker import Faker

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from prophet import Prophet
from prophet.diagnostics import cross_validation, performance_metrics

from xgboost import XGBRegressor, XGBClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (mean_absolute_percentage_error, mean_squared_error,
                              roc_auc_score, classification_report)
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge
import statsmodels.api as sm
from scipy import stats

from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.statistics import logrank_test

from lifetimes import BetaGeoFitter, GammaGammaFitter

import mlflow, mlflow.xgboost, mlflow.sklearn

import duckdb

warnings.filterwarnings('ignore')
np.random.seed(42)
random.seed(42)
fake = Faker(); Faker.seed(42)

DARK   = '#0D1117'
CARD   = '#161B22'
ACCENT = '#00D4FF'
GREEN  = '#00FF87'
ORANGE = '#FF6B35'
YELLOW = '#FFD700'
PURPLE = '#C084FC'
RED    = '#FF4444'
WHITE  = '#E6EDF3'
GRAY   = '#8B949E'

plt.rcParams.update({
    'figure.facecolor': DARK, 'axes.facecolor': CARD,
    'axes.edgecolor': '#30363D', 'text.color': WHITE,
    'xtick.color': GRAY, 'ytick.color': GRAY,
    'axes.labelcolor': GRAY, 'axes.grid': True,
    'grid.alpha': 0.15, 'grid.color': '#30363D',
    'font.family': 'DejaVu Sans',
})

for d in ['/content/lakehouse/bronze', '/content/lakehouse/silver',
          '/content/lakehouse/gold',   '/content/lakehouse/serving',
          '/content/visuals', '/content/mlruns']:
    os.makedirs(d, exist_ok=True)

print(' Imports complete | Directories created')