import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

pufa = pd.read_csv("pufa_2021_2025.csv",parse_dates=['date'])

#这是动量因子
pufa['factor']=pufa['close'].shift(1)/pufa['close'].shift(10)-1

# 从因子有效的位置开始回测
pufa = pufa.dropna(subset=['factor']).reset_index(drop=True)

#生成信号
pufa['signal']=0
pufa.loc[pufa['factor']>0,'signal']=1

#仓位管理
position = 0
positions = []

for factor in pufa['factor']:
    if factor > 0.005:
        position = 1
    elif factor < -0.01:
        position = 0

    positions.append(position)

pufa['position'] = positions

#收益率计算
pufa['net_value']=pufa['close']/pufa.loc[0,'close']

cost_rate = 0.0013
pufa['ret']=pufa['close'].pct_change()
pufa['trade']=pufa['position'].diff().abs()
pufa['cost']=pufa['trade']*cost_rate
pufa['strategy_ret']=pufa['ret']*pufa['position'].shift(1)-pufa['cost']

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

# Pearson：原始数值的相关性
pearson_ic = valid['factor'].corr(valid['forward_ret_5'])

# Spearman：排名的相关性，也称 Rank IC
rank_ic, p_value = spearmanr(
    valid['factor'],
    valid['forward_ret_5']
)

print(f"有效样本数：{len(valid)}")
print(f"时间序列 Pearson IC：{pearson_ic:.4f}")
print(f"时间序列 Rank IC：{rank_ic:.4f}")