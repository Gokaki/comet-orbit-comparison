[English](#english) · [日本語](#japanese) · [中文](#chinese)

<a id="english"></a>

# Comet orbits: separating perturbations from numerical error

A computational physics coursework study comparing comet trajectories under different gravitational forces, with an analytic two-body reference to check the numerical methods.

This November–December 2026 study belongs to my [celestial mechanics studies](https://github.com/Gokaki/galaxy-phase-space-lab/blob/main/docs/celestial-mechanics.md). It implements the comet integrators in Python. The [HTML and phase-space project](https://github.com/Gokaki/galaxy-phase-space-lab) focuses on inspecting saved N-body results, while the [dynamical-friction study](https://github.com/Gokaki/dynamical-friction-nbody) compares a satellite orbit with an approximate friction model.

[Architecture and file/data flow](docs/architecture.md)

To distinguish a force-model change from integration error, first check the Sun-only orbit against the analytic Kepler solution. Then compare the same initial comet orbit with Jupiter and Saturn included.

![Comet trajectories under the selected gravitational conditions](results/reference_20261203/orbit_comparison_methods.png)

[Model and numerical checks](docs/model-and-validation.md) · [Project contributions](docs/contributions.md)

## Who this helps and how to use it

Start with the saved results, then run a comparison using your chosen duration and sampling interval.

1. Inspect the saved trajectory plot above and the [reference parameters](results/reference_20261203/run_summary.json). Note the fixed Sun, prescribed planetary motion and common initial orbit before comparing the curves.
2. Read the two-body error plot below. It shows the numerical error for each method under the reference settings; it supplies a scale for interpreting the perturbed trajectories.
3. Install the listed dependencies and run the commands in the next section into a fresh directory. The main script writes trajectory CSVs, orbital-element figures, a validation table and `run_summary.json`.
4. Inspect the CSVs and summary alongside the plots. Change an initial-orbit or planet-selection parameter in `src/comet_dopri.py`, keep the other conditions fixed and use a new output directory for the comparison.

| Input or choice | Action | Inspectable output |
|---|---|---|
| Initial orbital elements and selected planetary forces | Integrate the same starting state with both methods | Trajectory CSVs and the orbit comparison |
| Sun-only model and solver tolerances | Compare numerical states with the Kepler solution | Position/velocity errors and conservation diagnostics |
| Saved sampled trajectories | Select the closest sampled Jupiter approach | [Closest-approach view](results/reference_20261203/closest_approach_snapshot.png) |

Use the [orbital-element plot](results/reference_20261203/orbital_elements_methods.png) to inspect changes in periapsis distance, eccentricity and direction. Read the closest-approach image as a minimum over the saved times.

## Choices that support comparison

Keeping the initial conditions fixed isolates the force-model change. A separate analytic reference checks numerical error in the case where that reference applies. Shared plot scales make changes between force conditions visible. CSVs and a parameter summary keep those images connected to inspectable numerical values.

Choose a fresh output directory for each comparison to keep its parameters and results together. Start with the short installation check before choosing a longer run.

## Run the comparison

Tested with Python 3.12, NumPy 2.3.5 and Matplotlib 3.11.1. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/comet_dopri.py --years 100 --output-interval-years 0.05 --output-dir results/generated
python src/make_two_body_methods_validation.py --output-dir results/generated
python src/make_closest_approach_figure.py --output-dir results/generated
```

`comet_dopri.py` writes trajectory CSVs, orbit and orbital-element plots, a validation table and a JSON summary. The next commands produce the two-body error comparison and a view of the closest sampled approach to Jupiter. Use a new output directory to retain an earlier run.

For a short installation check, run the first script with `--years 2 --output-interval-years 0.1` and a separate output directory. The full 100-year example makes the differences easier to see. The two-body plotting script uses its own fixed 100-year comparison.

## What is being compared?

- Dormand–Prince 5(4), using adaptive time steps.
- Velocity Verlet, using a nominal step of one day and shorter steps at output times.
- The analytic Kepler solution for the Sun-only validation.
- A fixed Sun; Jupiter and Saturn follow prescribed circular orbits, and the comet has zero mass.

The initial comet has a semimajor axis of 9 au and eccentricity of 0.6. The model and units are described in [the model notes](docs/model-and-validation.md). Parameters at the top of `src/comet_dopri.py` define the planet selection and initial orbit; `--help` lists the runtime options.

## Check the result

![Two-body position errors against the Kepler solution](results/reference_20261203/two_body_error.png)

In the saved 100-year two-body comparison, the maximum sampled position errors are approximately **8.83 × 10⁻⁹ au** for Dormand–Prince and **1.10 × 10⁻⁴ au** for velocity Verlet with these settings. The values describe this initial condition, time span and sampling. The reference files are in `results/reference_20261203/`.

On 2026-12-07, the main program was rerun for 100 years in a separate directory. Its JSON summary matched the saved reference. The separate two-body plotting script reproduced the errors above.

## Files

| Path | Contents |
|---|---|
| `src/comet_dopri.py` | Forces, integrators, analytic reference, CSV export and comparison plots |
| `src/make_two_body_methods_validation.py` | Detailed two-body orbit and position-error figures |
| `src/make_closest_approach_figure.py` | Snapshot at the closest sampled Jupiter approach |
| `results/reference_20261203/` | Selected reference figures, two-body trajectories and run parameters |
| `docs/` | Model, validation and contribution notes |

## About the project

I designed the comparison between physical models and numerical methods, using the analytic Sun–comet solution to check integration error. I chose what to compare and how to inspect the results. AI helped me write and check the calculation and plotting code and prepare the documentation. The source, reference trajectories and figures record the settings and checks used in that comparison.

---

<a id="japanese"></a>

# 日本語

## 彗星軌道：摂動と数値誤差を分けて調べる

異なる重力条件での彗星軌道を比較し、二体問題の解析解を基準に数値積分法を調べる、計算物理の授業課題です。

2026年11〜12月のこの課題は、私の[天体力学の学習・計算](https://github.com/Gokaki/galaxy-phase-space-lab/blob/main/docs/celestial-mechanics.md)の一部で、彗星の積分法をPythonで実装しています。[HTML・位相空間のプロジェクト](https://github.com/Gokaki/galaxy-phase-space-lab)は保存したN体計算の結果を見ること、[力学的摩擦の課題](https://github.com/Gokaki/dynamical-friction-nbody)は衛星軌道と近似的な摩擦モデルの比較を扱います。

[プログラムの構成とデータの流れ](docs/architecture.md)

重力モデルの変化と積分誤差を分けるため、まず太陽だけの軌道をKeplerの解析解と照合します。その後、同じ彗星の初期軌道に木星・土星を加えた場合を比較します。

![選択した重力条件での彗星軌道](results/reference_20261203/orbit_comparison_methods.png)

[モデルと数値計算の確認](docs/model-and-validation.md) · [担当した仕事](docs/contributions.md)

### 対象と使い方

保存済みの結果を見てから、自分で期間と出力間隔を選んで比較計算を行えます。

1. 上の軌道図と[参照パラメータ](results/reference_20261203/run_summary.json)を確認します。曲線を比べる前に、固定した太陽、指定した惑星運動、共通の初期軌道を確認してください。
2. 下の二体位置誤差の図を見ます。参照設定における各手法の数値誤差を示し、摂動を加えた軌道を解釈する際の大きさの目安になります。
3. 依存パッケージを入れ、次節のコマンドを新しい出力先で実行します。主スクリプトは軌道CSV、軌道要素の図、検証表、`run_summary.json`を出力します。
4. 図と一緒にCSV・要約を確認します。`src/comet_dopri.py`の初期軌道や惑星選択を変える場合は、他の条件を固定し、新しい出力先で比較してください。

| 入力・選択 | 行う処理 | 確認する出力 |
|---|---|---|
| 初期軌道要素と惑星の重力 | 同じ初期状態を両方の方法で積分 | 軌道CSVと比較図 |
| 太陽のみのモデルと許容誤差 | 数値状態をKepler解と比較 | 位置・速度誤差と保存量の診断 |
| 保存したサンプル軌道 | 木星に最も近い保存時刻を選択 | [最接近図](results/reference_20261203/closest_approach_snapshot.png) |

[軌道要素の図](results/reference_20261203/orbital_elements_methods.png)で近点距離、離心率、方向の変化を見られます。最接近図は保存時刻の中の最小値として読んでください。

### 比較のためにそろえた条件

初期条件を固定して重力モデルの変更を調べます。解析的な基準が使える場合は、別途その基準で数値誤差を調べます。図のスケールを共通にして重力条件の差を見やすくし、CSVと設定要約から元の数値へ戻れるようにしています。

各比較では新しい出力先を選び、設定と結果をまとめて残してください。長時間の計算を選ぶ前に、短いインストール確認を行います。

### 比較計算を実行する

確認に使った環境はPython 3.12、NumPy 2.3.5、Matplotlib 3.11.1です。リポジトリのルートで実行します。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/comet_dopri.py --years 100 --output-interval-years 0.05 --output-dir results/generated
python src/make_two_body_methods_validation.py --output-dir results/generated
python src/make_closest_approach_figure.py --output-dir results/generated
```

`comet_dopri.py`は軌道CSV、軌道と軌道要素の図、検証表、JSON要約を書きます。後続のコマンドは二体誤差の比較図と、保存時刻で木星に最も近い状態の図を作ります。前の結果を残すには出力先を変えてください。

短いインストール確認では、最初のスクリプトに`--years 2 --output-interval-years 0.1`を指定し、別の出力先を使います。100年の例では差を見やすくなります。二体描画スクリプトは独自の固定100年比較を行います。

### 比較するもの

- 適応刻み幅のDormand–Prince 5(4)法。
- 通常1日刻みで、出力時刻に合わせて刻みを短くする速度Verlet法。
- 太陽だけの場合の検証に使うKeplerの解析解。
- 太陽は固定し、木星と土星は指定した円軌道を動くモデル。彗星の質量は0です。

初期軌道の長半径は9 au、離心率は0.6です。モデルと単位は[モデルの説明](docs/model-and-validation.md)にあります。`src/comet_dopri.py`冒頭のパラメータで惑星と初期軌道を選び、実行時のオプションは`--help`で確認できます。

### 結果を確認する

![Kepler解に対する二体位置誤差](results/reference_20261203/two_body_error.png)

保存した100年の二体比較では、これらの設定におけるサンプル時刻での最大位置誤差は、Dormand–Prince法が約**8.83 × 10⁻⁹ au**、速度Verlet法が約**1.10 × 10⁻⁴ au**です。この値は今回の初期条件・期間・出力時刻に対応します。参照ファイルは`results/reference_20261203/`です。

2026年12月7日には、別ディレクトリで主プログラムの100年分の計算を再実行し、JSON要約が保存した参照と一致しました。別の二体描画スクリプトでも上記の誤差を再現しました。

### ファイル

| パス | 内容 |
|---|---|
| `src/comet_dopri.py` | 力、積分法、解析的基準、CSV出力、比較図 |
| `src/make_two_body_methods_validation.py` | 詳細な二体軌道と位置誤差の図 |
| `src/make_closest_approach_figure.py` | 木星に最も近い保存時刻の図 |
| `results/reference_20261203/` | 選んだ参照図、二体軌道、実行パラメータ |
| `docs/` | モデル、検証、担当した仕事の説明 |

### この課題での仕事

物理モデルと数値積分法の比較を考え、太陽と彗星の解析解で積分誤差を調べました。比較条件と結果の見方を自分で選びました。AIには計算・描画コードの作成と確認、説明資料の整理を手伝ってもらいました。ソース、参照軌道と図に、比較で使った設定と確認内容を残しています。

---

<a id="chinese"></a>

# 中文

## 彗星轨道：区分摄动与数值误差

这是一项计算物理课程研究，比较不同引力条件下的彗星轨道，并用二体解析解检查数值方法。

这项2026年11月至12月的研究属于我的[天体力学模拟](https://github.com/Gokaki/galaxy-phase-space-lab/blob/main/docs/celestial-mechanics.md)，使用Python实现彗星积分器。[HTML与相空间项目](https://github.com/Gokaki/galaxy-phase-space-lab)用于查看保存的N体计算结果；[动力学摩擦研究](https://github.com/Gokaki/dynamical-friction-nbody)将卫星轨道与近似摩擦模型比较。

[程序结构与文件、数据流](docs/architecture.md)

为区分力模型的变化与积分误差，先将仅太阳的轨道与Kepler解析解对照，再对同一彗星初始轨道比较加入木星、土星的情况。

![所选引力条件下的彗星轨道](results/reference_20261203/orbit_comparison_methods.png)

[模型与数值检查](docs/model-and-validation.md) · [个人工作](docs/contributions.md)

### 用途与使用顺序

先查看保存结果，再选择时长与采样间隔运行比较。

1. 查看上面的轨道图及[参照参数](results/reference_20261203/run_summary.json)。比较曲线前，注意固定太阳、给定行星运动和共用初始轨道。
2. 查看下方二体误差图，了解参照设置下各方法的数值误差，作为解释摄动轨道的尺度依据。
3. 安装列出的依赖，在新目录运行下一节命令。主脚本写出轨道CSV、轨道要素图、验证表和`run_summary.json`。
4. 结合图检查CSV和摘要。修改`src/comet_dopri.py`中的初始轨道或行星选择时，固定其他条件，使用新目录比较。

| 输入或选择 | 操作 | 可检查的输出 |
|---|---|---|
| 初始轨道要素与所选行星引力 | 用两种方法积分同一初始状态 | 轨道CSV与比较图 |
| 仅太阳模型与求解容差 | 将数值状态与Kepler解比较 | 位置、速度误差和守恒量诊断 |
| 保存采样的轨道 | 选择距离木星最近的采样时刻 | [最接近时刻图](results/reference_20261203/closest_approach_snapshot.png) |

使用[轨道要素图](results/reference_20261203/orbital_elements_methods.png)检查近心点距离、偏心率和方向的变化；最接近时刻图表示保存时刻中的最小值。

### 比较时保持的条件

固定初始条件以考察力模型的变化；在解析参照适用的情况中，单独用它检查数值误差。共用绘图尺度使各引力条件的差异可见，CSV和参数摘要将图与可检查的数值联系起来。

每次比较选择新目录，将参数和结果保存在一起。运行较长计算前，先完成短程安装检查。

### 运行比较

测试环境为Python 3.12、NumPy 2.3.5、Matplotlib 3.11.1。在仓库根目录执行：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/comet_dopri.py --years 100 --output-interval-years 0.05 --output-dir results/generated
python src/make_two_body_methods_validation.py --output-dir results/generated
python src/make_closest_approach_figure.py --output-dir results/generated
```

`comet_dopri.py`写出轨道CSV、轨道和轨道要素图、验证表及JSON摘要。后续命令生成二体误差比较，以及保存样本中最近木星的状态图。保留之前运行时应换用新输出目录。

短程安装检查可以给第一个脚本传入`--years 2 --output-interval-years 0.1`，并使用独立输出目录。完整100年示例更容易显示差异；二体绘图脚本使用自己固定的100年比较。

### 比较对象

- 使用自适应步长的Dormand–Prince 5(4)。
- 标称步长为一天、在输出时刻前缩短步长的速度Verlet。
- 用于仅太阳验证的Kepler解析解。
- 固定太阳，木星、土星沿给定圆轨道运动，彗星质量为0。

初始彗星半长轴9 au、偏心率0.6。[模型说明](docs/model-and-validation.md)列出模型与单位。`src/comet_dopri.py`顶部参数决定行星选择和初始轨道；`--help`列出运行选项。

### 查看结果

![相对于Kepler解的二体位置误差](results/reference_20261203/two_body_error.png)

保存的100年二体比较中，在这些设置下，采样时刻上的最大位置误差约为：Dormand–Prince **8.83 × 10⁻⁹ au**，速度Verlet **1.10 × 10⁻⁴ au**。这些值对应本次初始条件、时长与采样。参照文件位于`results/reference_20261203/`。

2026年12月7日，在独立目录重新运行主程序的100年跨度计算，JSON摘要与保存参照一致；独立二体绘图脚本也复现了上述误差。

### 文件

| 路径 | 内容 |
|---|---|
| `src/comet_dopri.py` | 引力、积分器、解析参照、CSV导出和比较图 |
| `src/make_two_body_methods_validation.py` | 详细二体轨道及位置误差图 |
| `src/make_closest_approach_figure.py` | 保存样本中最近木星的时刻图 |
| `results/reference_20261203/` | 选定参照图、二体轨道和运行参数 |
| `docs/` | 模型、验证和个人工作说明 |

### 项目中的个人工作

我设计物理模型与数值方法的比较，用太阳—彗星解析解检查积分误差，选择比较内容和结果检查方式。AI协助编写与检查计算、绘图代码和整理说明。源代码、参照轨道与图记录了本次比较的设置和检查。
