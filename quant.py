import pandas as pd
import matplotlib.pyplot as plt

pufa = pd.read_csv("pufa_2021_2025.csv")

#计算每日收益率
pufa["rise"] =  pufa["close"].pct_change()
print("项目一：每日收益率如下:")
print(pufa["rise"].head(5))

#年化波动率
#年化波动率=日收益率标准差*(根号下252) 这里是假设每天之间的收益率不相关
#描述波动剧烈程度
pufa["volatility"]=pufa["rise"].rolling(window=30).std()*(252**0.5)
print("项目二:年化波动率如下：")
print(pufa["volatility"].head(60))

#夏普比率
#夏普比率=平均超额收益率/超额收益率的标准差
pufa["sharpe ratio"] = (pufa["rise"].rolling(window=30).mean()/
                        pufa["rise"].rolling(window=30).std()
                        *(252**0.05))

#绘制图像
pufa["net_value"] = pufa["close"]/pufa["close"].loc[0]

plt.figure(num="浦发银行净值曲线")
plt.plot(pufa["date"],pufa["net_value"])
plt.xlabel("date")
plt.ylabel("net value")
plt.show()
