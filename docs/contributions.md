[English](#english) · [日本語](#japanese) · [中文](#chinese)

<a id="english"></a>

# Contributions and versions

I designed the comparison of comet orbits computed with different numerical integration methods and used the analytic Sun–comet solution to check numerical error. I selected the comparisons and reviewed the trajectories and diagnostics. AI helped me write and check the calculation and plotting code and prepare the documentation.

The repository includes the calculation, plotting scripts, dependency versions and reference trajectories. The 2026-12-07 reproduction matched the saved 100-year main-program summary and reproduced the two-body position errors reported in the [model notes](model-and-validation.md).

Use the source and model notes to follow the force assumptions, the analytic reference and the measured integration errors.

---

<a id="japanese"></a>

# 日本語

## 担当した仕事と実行環境

異なる数値積分法で求めた彗星軌道を比較する方法を考え、太陽と彗星の二体問題の解析解を使って数値誤差を調べました。比較する条件を選び、軌道と診断量を確認しました。AIには計算・描画コードの作成と確認、説明資料の整理を手伝ってもらいました。

このリポジトリには、計算・描画プログラム、依存パッケージのバージョン、参照軌道を収録しています。2026年12月7日の再実行では、100年分の主計算の要約が保存済みのものと一致し、[モデルの説明](model-and-validation.md)に記載した二体問題の位置誤差も再現しました。

力の仮定、解析解による基準、測定した積分誤差は、ソースとモデルの説明で確認できます。

---

<a id="chinese"></a>

# 中文

## 个人工作与运行版本

我设计了不同数值积分方法所得彗星轨道的比较，用太阳—彗星二体解析解检查数值误差，选择比较条件，并查看轨道与诊断量。AI协助编写和检查计算、绘图代码，整理说明材料。

仓库包含计算与绘图程序、依赖版本和参照轨道。2026年12月7日的复现中，100年主程序的摘要与保存结果一致，也复现了[模型说明](model-and-validation.md)中的二体位置误差。

力的假设、解析参照和测得的积分误差，可结合源代码与模型说明查看。
