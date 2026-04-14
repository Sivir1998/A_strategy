from sklearn.linear_model import LinearRegression
import numpy as np
from sklearn.decomposition import PCA
import pandas as pd
import baostock as bs
import datetime as dt
import os

#去极值
def winsorize(f, limits=0.01):
    """
    f: Series (某一天的因子)
    limits: 去掉上下1%
    """
    lower = f.quantile(limits)
    upper = f.quantile(1 - limits)
    return f.clip(lower, upper)
#标准化
def standardize(f):
    """横截面 Z-score"""
    return (f - f.mean()) / f.std()

def clean_factor(raw_factor_df):
    """
    raw_factor_df: 原始因子（日期 × 股票）
    输出：清洗后因子（去极值 + 标准化）
    """
    cleaned = {}

    for dt in raw_factor_df.index:
        f = raw_factor_df.loc[dt]

        f = winsorize(f)
        f = standardize(f)

        cleaned[dt] = f

    return pd.DataFrame(cleaned).T

def calc_ic(factor_df, return_df, method="spearman"):
    """
    factor_df: 日期 × 股票 的因子矩阵
    return_df: 日期 × 股票 的未来收益矩阵
    method: pearson / spearman
    """
    ic_list = []
    for dt in factor_df.index:
        f = factor_df.loc[dt]
        r = return_df.loc[dt]
        valid = (f.notna()) & (r.notna())

        if valid.sum() < 5:
            ic_list.append(np.nan)
            continue

        if method == "spearman":
            #rank ic
            ic = f[valid].rank().corr(r[valid].rank())
        else:
            ic = f[valid].corr(r[valid])
        ic_list.append(ic)
    return pd.Series(ic_list, index=factor_df.index, name="IC")

def calc_icir(ic_series):
    """ICIR = mean(IC) / std(IC)"""
    return ic_series.mean() / ic_series.std()

def calc_ic_decay(factor_df, return_df, max_lag=10):
    """
    计算未来 1~max_lag 期的 IC，常用来测试因子信号半衰期
    """
    decay_dict = {}
    for lag in range(1, max_lag + 1):
        shifted_ret = return_df.shift(-lag)
        ic_lag = calc_ic(factor_df, shifted_ret)
        decay_dict[f"IC_lag_{lag}"] = ic_lag.mean()
    return pd.Series(decay_dict)

# 中性化
def neutralize_factor(target, base_factors):
    """
    target: Series，目标因子（股票 × 1）
    base_factors: DataFrame，同期多个基础因子（股票 × K）
    返回：中性化后的因子
    """
    valid = target.notna()
    y = target[valid].values.reshape(-1, 1)
    X = base_factors[valid].values

    model = LinearRegression().fit(X, y)
    y_pred = model.predict(X)

    residual = target.copy()
    residual[valid] = (y - y_pred).reshape(-1)
    return residual

#正交化
def qr_orthogonalize(factor_matrix):
    """
    factor_matrix: DataFrame (stocks × k_factors)
    返回：正交化后的因子矩阵
    """
    valid = factor_matrix.notna().all(axis=1)
    X = factor_matrix[valid].values

    Q, R = np.linalg.qr(X)

    result = factor_matrix.copy()
    result[valid] = Q
    return result

#PCA
def pca_factor(factor_matrix, n_components=1):
    """
    对一组相关因子做 PCA
    """
    valid = factor_matrix.notna().all(axis=1)
    X = factor_matrix[valid]

    model = PCA(n_components=n_components)
    pc = model.fit_transform(X)

    result = pd.Series(index=factor_matrix.index, dtype=float)
    result[valid] = pc[:, 0]
    return result

#baostock 处理因子全流程

def get_stock_list_of_industry(industry_name):
    """获取某个板块的全部股票代码"""
    lg = bs.login()
    rs = bs.query_stock_basic()
    data = []
    while rs.next():
        data.append(rs.get_row_data())
    bs.logout()

    df = pd.DataFrame(data, columns=rs.fields)
    return df[df['industry'].str.contains(industry_name, na=False)]['code'].tolist()

def get_k_data(code, start, end):
    """获取单支股票K线数据"""
    lg = bs.login()
    rs = bs.query_history_k_data_plus(
        code,
        "date,open,high,low,close,volume",
        start_date=start,
        end_date=end,
        frequency="d",
        adjustflag="2"
    )
    data = []
    while rs.next():
        data.append(rs.get_row_data())
    bs.logout()

    df = pd.DataFrame(data, columns=rs.fields)
    df = df.set_index("date").astype(float)
    return df

#ATR
def atr(df, n=14):
    high, low, close = df['high'], df['low'], df['close']
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(n).mean()

def momentum(df, n=20):
    close = df['close']
    return close / close.shift(n) - 1

def rsi(df, n=14):
    close = df['close']
    diff = close.diff()
    gain = diff.where(diff > 0, 0)
    loss = -diff.where(diff < 0, 0)

    avg_gain = gain.ewm(alpha=1/n).mean()
    avg_loss = loss.ewm(alpha=1/n).mean()

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def kdj(df, n=9):
    high, low, close = df['high'], df['low'], df['close']

    low_n = low.rolling(n).min()
    high_n = high.rolling(n).max()
    rsv = (close - low_n) / (high_n - low_n) * 100

    k = rsv.ewm(alpha=1/3).mean()
    d = k.ewm(alpha=1/3).mean()
    j = 3*k - 2*d
    return j     # 多因子常用 J 值作为信号

def winsorize(f, limits=0.01):
    lower = f.quantile(limits)
    upper = f.quantile(1 - limits)
    return f.clip(lower, upper)

def standardize(f):
    return (f - f.mean()) / (f.std())

def clean_factor(raw_factor_df):
    cleaned = {}
    for dt in raw_factor_df.index:
        f = raw_factor_df.loc[dt]
        f = winsorize(f)
        f = standardize(f)
        cleaned[dt] = f
    return pd.DataFrame(cleaned).T

def calc_ic(factor_df, return_df, method="spearman"):
    ic_list = []
    for dt in factor_df.index:
        f = factor_df.loc[dt]
        r = return_df.loc[dt]

        valid = f.notna() & r.notna()
        if valid.sum() < 10:
            ic_list.append(np.nan)
            continue

        if method == "spearman":
            ic = f[valid].rank().corr(r[valid].rank())
        else:
            ic = f[valid].corr(r[valid])

        ic_list.append(ic)
    return pd.Series(ic_list, index=factor_df.index)

def calc_icir(ic_series):
    return ic_series.mean() / ic_series.std()

def calc_ic_decay(factor_df, return_df, max_lag=10):
    decay_dict = {}
    for lag in range(1, max_lag + 1):
        ic = calc_ic(factor_df, return_df.shift(-lag)).mean()
        decay_dict[f"Lag_{lag}"] = ic
    return pd.Series(decay_dict)

def evaluate_factor_for_industry(industry, start, end, factor_func, factor_name):
    # 1. 板块 → 股票列表
    stock_list = get_stock_list_of_industry(industry)

    factor_dict = {}
    return_dict = {}

    # 2. 遍历股票，计算因子与收益
    for code in stock_list:
        df = get_k_data(code, start, end)

        if df.shape[0] < 100:
            continue

        factor_series = factor_func(df)
        future_return = df['close'].pct_change().shift(-1)

        factor_dict[code] = factor_series
        return_dict[code] = future_return

    factor_df = pd.DataFrame(factor_dict)
    return_df = pd.DataFrame(return_dict)

    # 3. 清洗因子
    cleaned_factor = clean_factor(factor_df)

    # 4. 评价体系：IC / ICIR / Decay
    ic_series = calc_ic(cleaned_factor, return_df)
    icir = calc_icir(ic_series)
    decay = calc_ic_decay(cleaned_factor, return_df)

    print(f"因子：{factor_name}")
    print("平均IC =", ic_series.mean())
    print("ICIR =", icir)
    print("Decay:\n", decay)

    return cleaned_factor, ic_series, decay

#示例
clean_factor_df, ic_series, decay = evaluate_factor_for_industry(
    industry="半导体",
    start="2020-01-01",
    end="2023-12-31",
    factor_func=lambda df: kdj(df),
    factor_name="KDJ_J"
)

