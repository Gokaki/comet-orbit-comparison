[English](#english) · [日本語](#japanese) · [中文](#chinese)

<a id="english"></a>

# Model and numerical checks

## Physical setup

Positions are in au, time in days and masses in solar masses. One Julian year is 365.25 days. The Sun remains at the origin, the planet positions are analytic circular functions of time, and the comet is a massless test particle. The acceleration is the sum of the selected direct gravitational terms. The equations contain no indirect acceleration term.

The prescribed planet trajectories are independent of the comet and of one another. With moving planets, the comet moves in a time-dependent potential. Interpret the exported total-energy column using that potential; energy is conserved in the Sun-only reference problem.

The initial orbit has a semimajor axis of 9 au, eccentricity 0.6, longitude of periapsis 0 degrees and mean anomaly 180 degrees. Planet radii, phases and gravitational parameters are saved in `run_summary.json`.

## Numerical methods

The source implements Dormand–Prince 5(4) with an embedded error estimate and adaptive step sizes, and velocity Verlet with a nominal step of one day. Both methods stop at requested output times. The analytic two-body reference solves Kepler's equation and converts orbital elements into positions and velocities.

The reference run spans 100 Julian years, sampled every 0.05 year. It compares the Sun alone, the Sun with Jupiter, and the Sun with Jupiter and Saturn. The main program additionally evaluates the Sun-only solution at several tolerance settings and records position error, velocity error, energy drift, angular-momentum drift and computational counts in `validation_kepler.csv`.

## Reading the figures

`orbit_comparison_methods.png` uses the same spatial scale for the gravity conditions. `orbital_elements_methods.png` shows periapsis distance, eccentricity and periapsis direction over time. The separate two-body plotting script compares each numerical method with the analytic trajectory and plots position error over time.

The detailed two-body comparison uses `rtol=1e-11`, position absolute tolerance `1e-13` au and velocity absolute tolerance `1e-15` au/day for Dormand–Prince. Its maximum sampled position error is about `8.83296e-9` au. The one-day Verlet comparison gives about `1.10105e-4` au.

The closest-approach image selects the minimum Jupiter distance among the saved samples. Its time is 67.25 years and distance about 1.3754 au. The Saturn distance printed by that plotting script is the distance at the same Jupiter-event time. The minimum Saturn distance across the full run is a separate value in the JSON summary.

## Reproduction on 2026-12-07

The calculation was rerun with Python 3.12, NumPy 2.3.5 and Matplotlib 3.11.1. All fields of the 100-year main-program summary matched the reference summary. The plotting scripts reproduced the two-body error values above in a separate output directory.

---

<a id="japanese"></a>

# 日本語

## モデルと数値計算の確認

### 物理モデル

位置の単位はau、時間は日、質量は太陽質量です。1ユリウス年は365.25日とします。太陽を原点に固定し、惑星の位置を時刻の解析的な円運動の式で与え、彗星を質量のない試験粒子として扱います。加速度は、選択した天体からの直接の重力項の和です。間接加速度項は入れていません。

惑星に与えた軌道は、彗星や他の惑星の運動とは独立です。惑星が動く場合、彗星が受けるポテンシャルは時間に依存します。出力する全エネルギーの列は、このポテンシャルを踏まえて解釈してください。太陽だけの参照問題ではエネルギーが保存されます。

初期軌道は軌道長半径9 au、離心率0.6、近点経度0度、平均近点角180度です。惑星の軌道半径、位相、重力定数と質量の積は`run_summary.json`に保存します。

### 数値積分法

ソースには、埋め込み誤差推定と適応刻み幅を用いるDormand–Prince 5(4)法と、通常の刻み幅を1日とする速度Verlet法を実装しています。どちらも指定した出力時刻に合わせて進みます。二体問題の解析的な基準は、Kepler方程式を解き、軌道要素を位置・速度へ変換して求めます。

参照計算は100ユリウス年、出力間隔は0.05年です。太陽のみ、太陽と木星、太陽と木星・土星の条件を比較します。主プログラムでは、太陽のみの解を複数の許容誤差でも計算し、位置誤差、速度誤差、エネルギーのドリフト、角運動量のドリフト、計算回数を`validation_kepler.csv`に記録します。

### 図の読み方

`orbit_comparison_methods.png`では、各重力条件に同じ空間スケールを使います。`orbital_elements_methods.png`は近点距離、離心率、近点方向の時間変化を示します。別の二体問題描画スクリプトでは、各数値積分法と解析軌道を比較し、位置誤差の時間変化を描きます。

詳細な二体比較のDormand–Prince法は`rtol=1e-11`、位置の絶対許容誤差`1e-13` au、速度の絶対許容誤差`1e-15` au/dayです。保存時刻での最大位置誤差は約`8.83296e-9` auです。1日刻みのVerlet法では約`1.10105e-4` auでした。

最接近図は、保存された時刻のうち木星との距離が最小になるものを選びます。その時刻は67.25年、距離は約1.3754 auです。この描画スクリプトが表示する土星との距離は、同じ木星最接近時刻の値です。計算期間全体での土星との最小距離は、JSON要約に別の値としてあります。

### 2026年12月7日の再実行

Python 3.12、NumPy 2.3.5、Matplotlib 3.11.1で再実行しました。100年の主計算の要約は、すべてのフィールドが保存済みの参照要約と一致しました。描画スクリプトでも、別の出力先で上記の二体位置誤差を再現しました。

---

<a id="chinese"></a>

# 中文

## 模型与数值检查

### 物理模型

位置单位为au，时间为日，质量为太阳质量；一个儒略年为365.25日。太阳固定在原点，行星位置由时间的解析圆轨道函数给出，彗星作为无质量试验粒子。加速度是所选直接引力项之和，方程没有间接加速度项。

给定的行星轨道不受彗星或其他行星影响。行星运动时，彗星处于含时势中，解释输出的总能量列时应使用这一模型；仅太阳的参照问题中，能量守恒。

初始轨道半长轴9 au、偏心率0.6、近心点经度0度、平近点角180度。行星轨道半径、相位与引力参数保存在`run_summary.json`中。

### 数值方法

源代码实现了带嵌入误差估计和自适应步长的Dormand–Prince 5(4)，以及标称步长为一天的速度Verlet方法。两种方法都会恰好推进至要求的输出时刻。二体解析参照通过求解Kepler方程，再将轨道要素转换为位置与速度获得。

参照运行跨100个儒略年，每0.05年采样，比较仅太阳、太阳与木星、太阳与木星和土星的情形。主程序还在不同容差下计算仅太阳的解，在`validation_kepler.csv`中记录位置误差、速度误差、能量漂移、角动量漂移和计算次数。

### 读图

`orbit_comparison_methods.png`对各引力条件使用相同空间尺度。`orbital_elements_methods.png`显示近心点距离、偏心率和近心点方向随时间的变化。独立的二体绘图脚本将各数值方法与解析轨道比较，并绘制位置误差随时间的变化。

详细二体比较的Dormand–Prince参数为`rtol=1e-11`、位置绝对容差`1e-13` au、速度绝对容差`1e-15` au/day。在保存采样时刻上的最大位置误差约为`8.83296e-9` au；一天步长的Verlet比较约为`1.10105e-4` au。

最接近时刻图选择保存样本中距木星最近的时刻，为67.25年，距离约1.3754 au。该绘图脚本打印的土星距离是同一木星事件时刻的值；整个运行区间内的最小土星距离在JSON摘要中单独记录。

### 2026年12月7日的复现

使用Python 3.12、NumPy 2.3.5和Matplotlib 3.11.1重新运行，100年主程序摘要的所有字段均与参照摘要一致。绘图脚本在另一个输出目录复现了上述二体误差。
