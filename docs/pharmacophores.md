# ファーマコフォア比較の読み方

[日本語ガイド](../README.ja.md) · [English guide](../README.md) · [計算コード](../research/pharmacophores.py)

## 同じ酸から二つの候補を比較する

```sh
uv run --locked biohop rules show AC015-F > acid.json
```

`pharmacophore` には、安息香酸と 5-フェニル-1H-テトラゾールを比べた結果が入る。
`comparisons` には同じ酸から作るほかの候補との比較が 27 件ある。たとえば
`rule_a = AC001-F` と `rule_b = AC015-F` の行は、ヒドロキサム酸とテトラゾールを
直接比較する。増減は常に A から B の向きで読む。表示に使ったルールが B の場合も同じ。

|比較|共通の特徴数|失う特徴|増える特徴|Donor RMSD 最小 / 中央値（Å）|
|---|---|---|---|---:|
|元の酸 → テトラゾール|Acceptor 2、Donor 1|NegIonizable 1、ZnBinder 1|Acceptor 1、Aromatic 1、Donor 2|0.1862 / 0.2823|
|ヒドロキサム酸 → テトラゾール|Acceptor 2、Donor 2|ZnBinder 1|Acceptor 1、Aromatic 1、Donor 1|0.2066 / 0.8001|

この例ではテトラゾールに `NegIonizable` が付かず、`Donor` が 3 点となる。
ラベルは RDKit の特徴定義が判定したもの。水素の実数、pKa、金属との結合、標的への
親和性とは区別する。[原著の化合物 1 と 16](https://doi.org/10.1021/acs.jmedchem.5b01963)
では酸性度や logD が近くても膜透過性に差がある。

## 2D と 3D の手順

1. [元データ](../research/) の両フラグメントの接続点 `[*:1]`、`[*:2]`、`[*:3]`
   に順にフェニル、メチル、エチルを付ける。接続点の数だけ使う。反応 SMARTS と
   独立に RDKit の molzip で組み立て、置換後の構造を検証する。
2. [計算条件](../src/biohop/data/method.csv) に記録した `BaseFeatures.fdef` の
   Donor、Acceptor、NegIonizable、PosIonizable、ZnBinder、Aromatic、
   Hydrophobe、LumpedHydrophobe を数える。共通キャップ内だけの特徴を除き、
   境界をまたぐ特徴に `boundary` を付ける。比較対象のフラグメント内で共通する原子は残る。
   部分構造の形式電荷と芳香族原子数、各特徴と接続先の最短結合数、
   特徴同士の最短結合数を記録する。複数原子からなる特徴では構成原子の最短値を使う。
3. 明示水素付きで ETKDGv3 により最大 50 配座を作る。乱数シードは 271828、
   スレッド数は 1、類似配座の除去閾値は 0.35 Å。水素を外して特徴の座標を取得する。
   配座はエネルギーや結合確率で重み付けしない。
4. 全配座対について共通キャップの重原子を最小二乗で重ねる。平行移動と回転だけを許す。
   フェニルの等価な二つの原子対応を試し、接続が 1 点なら両方、複数ならキャップの RMSD が
   小さい方を集計する。`conformer_pairs` は配座対数、`alignment_count` は集計に使った配置数。
   各接続先の炭素から置換部分に向けた単位ベクトルの角度差を測る。
5. 重ねた後に同じ種類の特徴点を一対一に割り当てる。二乗距離の和を最小化し、
   少ない側の点数を分母に RMSD を求める。余りは `lost` と `gained` に含める。
   共通する種類がないときは `feature_rmsd_A` が空になる。距離ゼロの一致とは扱わない。
6. 各指標の配列は **最小値、中央値** の順。距離は Å、角度は度。種類ごとの最小値が
   同じ配座対で得られるとは限らない。全方向の[前後比較](../src/biohop/data/pharmacophores.csv)
   と同じ置換元・接続点を持つ全[候補間比較](../src/biohop/data/comparisons.csv)を保存する。

## 検査の範囲

`verified` は構造検査が通り、特徴の種類と個数、形式電荷、芳香族原子数に変化がないことを示す。
いずれかが変われば `verified_with_changes` とする。どちらも 3D 配置の一致や活性維持を保証しない。
たとえば FG005 は供与・受容の数が同じでも、特徴の位置が約 1.41 Å 移る。

`biohop validate` は各方向の正負の構造例、根拠との対応、特徴数と差分、比較の網羅性、
3D 統計の形式と値域を検査する。`python -m research.check_release` は別に全構造と配座を生成する。
CPU 環境による配座や数値の差は報告し、構造、根拠、2D 特徴などの差はエラーにする。
結合部位の構造、溶媒、プロトン化平衡を使った評価は行わない。

## Reading the data in English

`pharmacophore.comparison` measures the change from a capped source to its product.
Each entry of `comparisons` instead compares the **products** of two rules sharing
one source. Read changes from `rule_a` to `rule_b`. A missing feature family
has no spatial score. `verified_with_changes` flags changes in family counts,
charge or aromatic atom count. Both statuses require valid controls and geometry.

The attachment labels select phenyl, methyl and ethyl caps, in that order.
Cap-only features are excluded. Shortest bond counts connect features to anchors
and other features. For each pair of ETKDGv3 conformers, a rigid fit uses only
cap heavy atoms. Both symmetry-equivalent phenyl mappings contribute for a single
cap. For multiple caps the better cap fit determines the mapping. Same-family
points are assigned one-to-one by minimum total squared distance. Extra points
are reported separately. Distances in Å and angles in degrees are summarized by
`[minimum, median]`. Different minima can occur in different poses. The values
are descriptive and have no activity threshold.
