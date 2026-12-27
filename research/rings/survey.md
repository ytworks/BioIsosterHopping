# 芳香環・飽和環・架橋環の置換調査

2026-12-27 に Web 検索、PubMed、PubMed Central、出版社の本文・補足情報を照合した。
別途、[Europe PMC の検索記録](../search.csv)には benzene、spiro、scaffold を含む検索の件数と上位の識別子がある。各検索には重複があり、件数は精読数を表さない。

## 探し方と追跡

| 検索語の例 | 採否を決めた箇所 |
| --- | --- |
| `benzene bioisosteres ortho meta para saturated bridged` | [BioSTAR](https://doi.org/10.1021/acs.jmedchem.5c01641) 図3A–D の置換様式別の集計と、後段の各化合物の比較を区別した。同一文献・アッセイの ChEMBL 35 ペアでも標的により結果は異なる。 |
| `trisubstituted arene bioisosteres 1,2,3 1,2,4 1,3,5` | [Ren らの要旨](https://pubmed.ncbi.nlm.nih.gov/42806469/)と [JACS 補足図 S1](https://liuxy.chem.sustech.edu.cn/wp-content/uploads/2024/12/ja4c10968_si_001.pdf#page=8) から、位置番号が対応する 1,2,4 型と 1,2,3 型を採用した。 |
| `phenyl 2-pyridyl 3-pyridyl 4-pyridyl thienyl`、`benzene pyridazine pyrimidin-5-yl` | [RXFP3/4 論文](https://doi.org/10.1021/acs.jmedchem.1c01081) の化合物 9d、9q–u と [INCB3284 論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC4018154/) 表1で位置異性体を区別した。[ChemBang](https://doi.org/10.1002/minf.70036) と重なるピラジンは原著の比較に統合した。 |
| `Lowering Lipophilicity by Adding Carbon azaspiro`、`Put a ring on it azetidine piperidine` | [AzaSpiroHeptanes](https://pmc.ncbi.nlm.nih.gov/articles/PMC6693472/) 図5・8で末端と中央のアミンを区別し、[小員環の総説](https://doi.org/10.1039/d0md00370k) 図27・28から環縮小例を追った。 |
| `3-azabicyclo[3.1.1]heptane rupatidine` | [架橋複素環の論文](https://doi.org/10.1038/s44160-026-00990-0) 図1a と文献18から [3-アザ体の原著](https://doi.org/10.1002/anie.202304246) の Scheme 7 に遡った。化合物 52 の N-メチル基を含めた。第三級アミンに付く Donor は NH の実在を示さない。 |

[Diepers と Walker の総説](https://www.beilstein-journals.org/bjoc/articles/20/78) の図18・19から
[メタ置換の検討](https://doi.org/10.1038/s41557-023-01222-0)と
[パラ置換の検討](https://doi.org/10.1002/anie.202319831)を追跡した。
同じ 2-オキサビシクロ[2.1.1]ヘキサンの橋頭位が両方に提案されているので、RG031 と RG035 は比較元を分けた。
[クネアン原著](https://doi.org/10.1021/jacs.3c03207) 図2C はソニデギブの三置換環を含むため、単純なメタ二置換の根拠から外した。

## 収録範囲

[74 組](pairs.csv)のうち接続点は 1 点が 39 組、2 点が 33 組、3 点が 2 組。
根拠は活性 31 組、物性 10 組、文献提案・類例 24 組、観測された matched molecular pair（MMP）9 組。
MMP は BioSTAR 由来 8 組と末端アミンの logD 比較 1 組。逆向きは探索用の展開で、観測を 2 回には数えない。
[出典と利用範囲](references.csv)を記録し、構造を独自に SMILES 化した。原表、図、ChEMBL の生データは含めていない。

外側の炭素との単結合を対応させる。原著から接続位置を一般化しているため、個々の化合物で観測された活性や物性が任意の入力で保たれる保証はない。
特に RG052–054 では原著が同じ置換を 2 か所に施しており、1 回の編集で得るのは部分的な類縁体になる。
RG037・071 や飽和環の cis/trans は立体配置を指定しない。負例は左辺がない構造で、活性の陰性例を意味しない。
追加検索で同じ骨格が繰り返し見つかり、残りは接続位置・立体配置・表現方法の確認が必要な段階で区切った。
全文に到達できなかった報告もあり、全論文・特許を網羅した調査ではない。[保留と除外の理由](pending.csv)を次回の起点にできる。

## ファーマコフォアの読み方

[比較結果](../../src/biohop/data/pharmacophores.csv)の正方向を点検した。以下は共通置換基を付けた RDKit モデルによる値である。

- RG038–040 はいずれも受容体特徴が 1 個増えるが、外側炭素から窒素までの最短距離は順に 2、3、4 結合となる。数だけでは位置を区別できない。
- RG010 は 2 本の接続方向の角度差の中央値が約 2.4°、1.1° でも、共通部分の RMSD の中央値は約 0.38 Å になる。RG037・071 では 2 本目の角度差の中央値がそれぞれ約 43°、37° に達する。重ね合わせの成功だけでは置換基の向きや立体配置の一致を判断できない。
- RDKit の BaseFeatures は RG043・052–054 の芳香環に付いたフッ素を Acceptor に数え、RG052・068・069 のフラン酸素には同じラベルを付けない。RG050 では中性の第三級アミンにも Donor が立つ。実際の水素結合には原子種とプロトン化状態を確認する必要がある。
- RG007 のキュバンでは Hydrophobe が 7、LumpedHydrophobe が 15 増える。小さな環が重なって複数回検出されるため、この数を独立した疎水性接触の個数とは解釈できない。
