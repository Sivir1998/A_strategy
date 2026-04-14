import baostock as bs
import pandas as pd
import numpy as np
import datetime as dt
import os

#baostock 拉取股票数据


# ============ 配置参数 =============
SAVE_FILE = "/Users/leyuanduan/Desktop/workwork/找工作/面试学习/daily.parquet"
# 日期范围：过去 120 天
end_date = dt.datetime.now().date()
start_date = end_date - dt.timedelta(days=1000)
start_date_str = start_date.strftime('%Y-%m-%d')
end_date_str = end_date.strftime('%Y-%m-%d')

# 登录
bs.login()

# 获取股票列表
rs = bs.query_stock_basic()
stocks = []
while rs.next():
    stocks.append(rs.get_row_data())
df_stock = pd.DataFrame(stocks, columns=rs.fields)
codes = df_stock["code"].tolist()

print(f"共股票数量：{len(codes)}")

FIELDS = (
    "date,code,open,high,low,close,preclose,"
    "volume,amount,adjustflag,turn,tradestatus,pctChg,"
    "peTTM,pbMRQ,psTTM,pcfNcfTTM,isST"
)

# 用 list 存所有股票的小 df
all_dfs = []

for idx, code in enumerate(codes):
    print(f"({idx+1}/{len(codes)}) 获取 {code} ...")

    rs = bs.query_history_k_data_plus(
        code,
        FIELDS,
        start_date=start_date_str,
        end_date=end_date_str,
        frequency="d",
        adjustflag="3"
    )

    if rs.error_code != '0':
        print(f"获取失败：{code}: {rs.error_msg}")
        continue

    data = []
    while rs.next():
        data.append(rs.get_row_data())

    if not data:
        continue

    df = pd.DataFrame(data, columns=rs.fields)

    # 数据类型转换
    num_cols = [
        "open","high","low","close","preclose",
        "volume","amount","turn","pctChg",
        "peTTM","pbMRQ","psTTM","pcfNcfTTM"
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df["tradestatus"] = pd.to_numeric(df["tradestatus"], errors="coerce").astype("Int64")
    df["isST"] = pd.to_numeric(df["isST"], errors="coerce").astype("Int64")

    all_dfs.append(df)

# 合并（不会爆内存，只是几 MB）
full_df = pd.concat(all_dfs, ignore_index=True)

# 保存 parquet
full_df.to_parquet(SAVE_FILE, index=False)

bs.logout()

print("🎉 已保存 parquet:", SAVE_FILE)
print("总数据量：", len(full_df))


