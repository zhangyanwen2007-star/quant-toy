import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

pufa = pd.read_csv(
    "/Users/zhangyanwen/Desktop/quant/bank_data/sh.601288_2021-01-01_2025-12-31.csv",
    parse_dates=["date"]
)

# 短期动量用于入场，中期动量用于控制持有与退出。
pufa['factor'] = pufa['close'].shift(1) / pufa['close'].shift(16) - 1
pufa['medium_factor'] = pufa['close'].shift(1) / pufa['close'].shift(61) - 1

# 从因子有效的位置开始回测
pufa = pufa.dropna(subset=['factor', 'medium_factor']).reset_index(drop=True)

# 60日动量转负时清仓。
# 60日动量为正且15日涨幅超过2%时开仓。
# 已持仓时，短期回调不触发清仓，等待中期趋势转负。
position = 0  # 0表示空仓，1表示满仓
positions = []

# zip把同一天的短期动量和中期动量配成一对。
for short_value, medium_value in zip(pufa['factor'], pufa['medium_factor']):
    if medium_value < 0:
        position = 0
    elif medium_value > 0 and short_value > 0.02:
        position = 1
    # 其他情况维持原仓位。

    positions.append(position)

pufa['position'] = positions

#收益率计算
pufa['net_value']=pufa['close']/pufa.loc[0,'close']

cost_rate = 0.0013
pufa['ret']=pufa['close'].pct_change()
pufa['trade'] = pufa['position'].diff().abs().fillna(pufa['position'].iloc[0])
pufa['cost']=pufa['trade']*cost_rate
pufa['strategy_ret'] = (
    pufa['ret'].fillna(0) * pufa['position'].shift(1, fill_value=0) - pufa['cost']
)

pufa['nav']=(1+pufa['strategy_ret']).cumprod()
print(pufa['nav'])

held = pufa['position'].shift(1).fillna(0)

pufa['nav_no_cost'] = (
    1 + pufa['ret'].fillna(0) * held
).cumprod()

plt.plot(
    pufa['date'], pufa['nav_no_cost'],
    color='green', label='without cost'
)

plt.plot(pufa['date'], pufa['nav'],
         color='red', label='strategy return')

plt.plot(pufa['date'], pufa['net_value'],
         color='blue', label='net value')

plt.legend()  # 显示图例
plt.show()

# 未来 5 个交易日的收益率
pufa['forward_ret_5'] = (
    pufa['close'].shift(-5) / pufa['close'] - 1
)

# 去掉因子或未来收益缺失的行
valid = pufa[['factor', 'forward_ret_5']].dropna()

# 以下IC评价15日动量本身；组合策略表现需看收益、回撤和持仓。
# Pearson：原始数值的相关性
pearson_ic = valid['factor'].corr(valid['forward_ret_5'])

# Spearman：排名的相关性，也称 Rank IC
rank_ic, p_value = spearmanr(
    valid['factor'],
    valid['forward_ret_5']
)

print(f"有效样本数：{len(valid)}")
print(f"15日动量时间序列 Pearson IC：{pearson_ic:.4f}")
print(f"15日动量时间序列 Rank IC：{rank_ic:.4f}")