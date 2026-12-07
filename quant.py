import pandas as pd
import matplotlib.pyplot as plt

pufa = pd.read_csv("pufa_2021_2025.csv",parse_dates=['date'])
pufa['MA20']=pufa['close'].rolling(20).mean()
pufa['MA60']=pufa['close'].rolling(60).mean()
pufa=pufa.dropna(subset=['MA20','MA60']).reset_index(drop=True)

pufa['signal'] = 0
pufa.loc[pufa['MA20']>pufa['MA60'],'signal']=1

pufa['position']=pufa['signal']


pufa['ret']=pufa['close'].pct_change()
cost_rate=0.0013
pufa['trade']=pufa['position'].diff().abs()
pufa['cost']=pufa['trade']*cost_rate
pufa['strategy_ret']=pufa['ret']*pufa['position'].shift(1)-pufa['cost']

pufa['nav']=(1+pufa['strategy_ret']).cumprod()
pufa['net_value']=pufa['close']/pufa['close'].loc[0]

print(pufa['nav'])

plt.figure(num="双均线策略净值曲线")
plt.plot(pufa["date"],pufa["nav"],color='blue',label='strategy ret')
plt.plot(pufa["date"],pufa["net_value"],color='red',label='keep holding')

plt.xlabel("date")
plt.ylabel("net value")
plt.savefig("figure.png", dpi=300, bbox_inches="tight")

plt.legend()
plt.show()

