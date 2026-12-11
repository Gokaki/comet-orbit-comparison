[English](#english) · [日本語](#japanese) · [中文](#chinese)

<a id="english"></a>

# Architecture and calculation flow

[Usage and existing results](../README.md) · [Physical model and numerical checks](model-and-validation.md)

Use this map to choose which part of the comparison to inspect or change. The calculation starts with local numerical parameters and generates a simulated orbit.

## Files and responsibilities

| File or directory | Responsibility |
|---|---|
| [src/comet_dopri.py](../src/comet_dopri.py) | Physical constants, initial orbit, prescribed planet positions, numerical methods, diagnostics, CSVs and main comparison plots |
| [src/make_two_body_methods_validation.py](../src/make_two_body_methods_validation.py) | A separate fixed-duration two-body calculation and detailed method/error figures |
| [src/make_closest_approach_figure.py](../src/make_closest_approach_figure.py) | Reads an existing local trajectory CSV and draws the closest sampled Jupiter approach |
| [requirements.txt](../requirements.txt) | Tested NumPy and Matplotlib versions |
| [results/reference_20261203/](../results/reference_20261203/) | Selected saved numerical reference and figures |
| [docs/contributions.md](contributions.md) | Existing contribution and preparation record |

New output goes into the selected directory, normally `results/generated/`, which is ignored by Git. Set initial-orbit and planet parameters in the Python module; pass duration, sampling and tolerances on the command line.

## From parameters to a trajectory

`main()` parses duration, output interval, tolerances and output directory. `kepler_state_from_elements()` converts the initial orbital elements to the planar state `[x, y, vx, vy]`. Both integration methods start with that same state.

`gravitational_acceleration()` evaluates solar gravity and any selected Jupiter/Saturn terms. Planet positions come from `circular_planet_position()` and `circular_planet_positions()`. `right_hand_side()` supplies the state derivative for `dopri5_step()`; the other method uses `velocity_verlet_step()`. The integration drivers stop at requested output times and retain their step/function-call counts.

The physical setup is a fixed Sun, massless comet and prescribed circular planets. Units are au, days and solar masses; the command-line duration and sampling interval use Julian years.

## From a trajectory to a check or figure

- `orbital_elements()` and `system_diagnostics()` derive orbital quantities, distances and diagnostic arrays. Energy in a time-dependent planetary potential must be interpreted using the actual model.
- `save_run()` calls `write_csv()` to save `time_years`, positions, velocities, orbital elements, planetary distances and diagnostic quantities. The method/force-condition names distinguish the CSV files.
- `make_comparison_plots()` creates the orbit and orbital-element comparisons. `main()` saves model settings and summaries to `run_summary.json`.
- `run_kepler_validation()` compares Sun-only Dormand–Prince integrations at several tolerances with `kepler_states()` and writes `validation_kepler.csv` during the main calculation.

The detailed two-body plotting script imports the model and calculates both integrations over its own fixed 100-year interval. It writes `two_body_method_errors.csv` and figures. Its duration is set inside that script; the main command's `--years` argument applies to the main calculation.

The closest-approach script instead reads `dopri5_sun_jupiter_saturn.csv` from its selected output directory. Its minimum is taken over saved samples. The main calculation must have produced that CSV first.

## Where to work next

| Question | Start here | Keep comparable |
|---|---|---|
| Does changing the force model change the orbit? | Model constants and force selection in the main module | Initial comet state, method and output sampling |
| Does solver accuracy affect the result? | Integration drivers and Kepler validation | Sun-only physical model and reference definition |
| Is a visual difference only a plotting choice? | Comparison plotting function or closest-approach script | Underlying CSV and parameter summary |

The programs create directories with `exist_ok=True` and write named output files. Choose a fresh output directory because named files can be overwritten. Keep reference files unchanged when exploring another setting.

The saved reference and recorded reproduction are described in the model notes.

---

<a id="japanese"></a>

# 日本語

## プログラムの構成と計算の流れ

[使い方と保存済みの結果](../README.md) · [物理モデルと数値計算の確認](model-and-validation.md)

比較のどの部分を調べ、変更するかを選ぶための案内です。計算はローカルの数値パラメータから始め、模擬的な軌道を生成します。

### ファイルごとの役割

| ファイル・ディレクトリ | 役割 |
|---|---|
| [src/comet_dopri.py](../src/comet_dopri.py) | 物理定数、初期軌道、指定した惑星位置、数値積分法、診断量、CSVと主な比較図 |
| [src/make_two_body_methods_validation.py](../src/make_two_body_methods_validation.py) | 独立した固定期間の二体計算と、各手法の軌道・誤差の詳細図 |
| [src/make_closest_approach_figure.py](../src/make_closest_approach_figure.py) | 既存のローカル軌道CSVを読み、保存時刻で木星に最も近い状態を描画 |
| [requirements.txt](../requirements.txt) | 確認に使ったNumPyとMatplotlibのバージョン |
| [results/reference_20261203/](../results/reference_20261203/) | 選んだ数値参照結果と図 |
| [docs/contributions.md](contributions.md) | 本人の担当と資料整理の記録 |

新しい出力は指定先へ保存します。通常の`results/generated/`はGitの管理対象外です。初期軌道と惑星のパラメータはPythonモジュール内で、期間・出力間隔・許容誤差はコマンドラインで指定します。

### パラメータから軌道を求める

`main()`は期間、出力間隔、許容誤差、出力先を読みます。`kepler_state_from_elements()`が初期軌道要素を平面内の状態`[x, y, vx, vy]`に変換し、どちらの積分法も同じ状態から開始します。

`gravitational_acceleration()`が太陽と、選択した木星・土星の重力を計算します。惑星位置は`circular_planet_position()`と`circular_planet_positions()`で与えます。`right_hand_side()`は`dopri5_step()`へ状態の時間微分を渡します。もう一方の方法は`velocity_verlet_step()`を使います。積分処理は指定した出力時刻で止まり、ステップ数と関数呼び出し数を記録します。

物理モデルは、固定した太陽、質量のない彗星、指定した円軌道上の惑星です。単位はau、日、太陽質量で、コマンドラインの期間と出力間隔はユリウス年です。

### 軌道から診断量と図を作る

- `orbital_elements()`と`system_diagnostics()`が軌道量、距離、診断配列を求めます。時間依存の惑星ポテンシャル内でのエネルギーは、実際のモデルに沿って解釈してください。
- `save_run()`は`write_csv()`を呼び、`time_years`、位置、速度、軌道要素、惑星までの距離、診断量を保存します。手法と重力条件の名前でCSVを区別します。
- `make_comparison_plots()`が軌道と軌道要素の比較図を作ります。`main()`は設定と要約を`run_summary.json`へ保存します。
- `run_kepler_validation()`は、複数の許容誤差で求めた太陽のみのDormand–Prince軌道を`kepler_states()`と比較し、主計算中に`validation_kepler.csv`を書きます。

詳細な二体描画スクリプトはモデルを読み込み、独自に固定した100年の期間で両方の方法を計算します。出力は`two_body_method_errors.csv`と図です。この期間はスクリプト内で決まり、主コマンドの`--years`は主計算にだけ適用されます。

最接近図のスクリプトは、指定出力先の`dopri5_sun_jupiter_saturn.csv`を読みます。最小距離は保存されたサンプルの中から選びます。先に主計算でこのCSVを作成してください。

### 調べたいことに応じた入口

| 問い | 変更・確認する場所 | 比較でそろえる条件 |
|---|---|---|
| 重力モデルの変更で軌道が変わるか | 主モジュールの定数と重力の選択 | 彗星の初期状態、手法、出力時刻 |
| 数値解の精度が結果に影響するか | 積分処理とKepler解による検証 | 太陽のみのモデルと基準の定義 |
| 見た目の違いが描画だけによるものか | 比較描画関数か最接近図スクリプト | 元のCSVと設定の要約 |

プログラムは`exist_ok=True`でディレクトリを作り、決まった名前のファイルを書きます。同名ファイルは上書きされるため、新しい出力先を選んでください。別の条件を試す際も、参照ファイルは元のまま残します。

保存した参照結果と再実行記録は、モデルの説明にあります。

---

<a id="chinese"></a>

# 中文

## 程序结构与计算流程

[使用与已有结果](../README.md) · [物理模型与数值检查](model-and-validation.md)

按要检查或修改的比较环节选择程序入口。计算从本地数值参数开始，生成模拟轨道。

### 文件分工

| 文件或目录 | 作用 |
|---|---|
| [src/comet_dopri.py](../src/comet_dopri.py) | 物理常量、初始轨道、给定行星位置、数值方法、诊断量、CSV及主要比较图 |
| [src/make_two_body_methods_validation.py](../src/make_two_body_methods_validation.py) | 独立的固定时长二体计算，以及详细的方法和误差图 |
| [src/make_closest_approach_figure.py](../src/make_closest_approach_figure.py) | 读取已有本地轨道CSV，绘制保存样本中最近木星的状态 |
| [requirements.txt](../requirements.txt) | 测试使用的NumPy与Matplotlib版本 |
| [results/reference_20261203/](../results/reference_20261203/) | 选定的数值参照与图 |
| [docs/contributions.md](contributions.md) | 已有个人工作与资料整理记录 |

新输出写入指定目录，通常为Git忽略的`results/generated/`。初始轨道和行星参数在Python模块中设置；时长、采样和容差通过命令行传入。

### 从参数到轨道

`main()`解析时长、输出间隔、容差和输出目录。`kepler_state_from_elements()`将初始轨道要素转换为平面状态`[x, y, vx, vy]`，两种积分方法都从同一状态开始。

`gravitational_acceleration()`计算太阳引力和所选木星、土星项；行星位置来自`circular_planet_position()`与`circular_planet_positions()`。`right_hand_side()`为`dopri5_step()`提供状态导数，另一种方法使用`velocity_verlet_step()`。积分过程在指定输出时刻停下，保留步数和函数调用次数。

物理模型为固定太阳、无质量彗星和给定圆轨道行星。单位为au、日、太阳质量；命令行时长及采样间隔使用儒略年。

### 从轨道到检查与图

- `orbital_elements()`与`system_diagnostics()`计算轨道量、距离和诊断数组；含时行星势中的能量应根据实际模型解释。
- `save_run()`调用`write_csv()`保存`time_years`、位置、速度、轨道要素、行星距离和诊断量。CSV以方法和引力条件名称区分。
- `make_comparison_plots()`生成轨道及轨道要素比较图，`main()`把模型设置和摘要保存为`run_summary.json`。
- `run_kepler_validation()`比较不同容差下仅太阳的Dormand–Prince积分与`kepler_states()`，在主计算中写出`validation_kepler.csv`。

详细二体绘图脚本导入模型，在自己固定的100年区间内计算两种积分，写出`two_body_method_errors.csv`和图。其时长在脚本内部设置；主命令的`--years`仅影响主计算。

最接近时刻脚本读取所选输出目录中的`dopri5_sun_jupiter_saturn.csv`，最小值取自保存样本。应先运行主计算生成该CSV。

### 按问题选择入口

| 问题 | 从哪里开始 | 保持哪些条件可比 |
|---|---|---|
| 改变力模型会不会改变轨道 | 主模块常量和引力选择 | 彗星初始状态、方法、输出采样 |
| 求解精度是否影响结果 | 积分过程与Kepler验证 | 仅太阳物理模型与参照定义 |
| 视觉差异是否只是绘图选择 | 比较绘图函数或最接近时刻脚本 | 底层CSV与参数摘要 |

程序以`exist_ok=True`创建目录并写入固定名称的文件；同名文件可能被覆盖，应选择新的输出目录。探索另一组设置时保留原参照文件。

保存的参照与复现记录见模型说明。
