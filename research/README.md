# バイオアイソスター置換の調査記録

2026-12-27 に文献上の置換を調べ、接続位置を明示したフラグメント対に整理した。
目的は、入力した SMILES のどの部分を置換できるか、元の研究で何を評価したかを追跡できるようにすること。
活性の低下例や物性しか測っていない例も含む。候補の採用は活性の維持を意味しない。

## 置換と出典の探し方

|分野と調査記録|主な対象|置換対|書誌・利用範囲|保留・除外|
|---|---|---|---|---|
|[酸性官能基](acid/survey.md) AC|カルボン酸、N-アシルスルホンアミド、ホスホチロシン|[ペア](acid/pairs.csv)|[出典](acid/references.csv)|[理由](acid/pending.csv)|
|[単純置換・官能基](groups/survey.md) FG|水酸基、ハロゲン、アルキル基、グアニジン、ニトロ基|[ペア](groups/pairs.csv)|[出典](groups/references.csv)|[理由](groups/pending.csv)|
|[リンカー](linkers/survey.md) LK|アミド、ペプチド結合、エステル、尿素、硫黄を含む結合|[ペア](linkers/pairs.csv)|[出典](linkers/references.csv)|[理由](linkers/pending.csv)|
|[環・骨格](rings/survey.md) RG|芳香環、複素環、小員環、架橋環、スピロ環|[ペア](rings/pairs.csv)|[出典](rings/references.csv)|[理由](rings/pending.csv)|

各ペアの `reference_id` を使って[全分野の書誌](../src/biohop/data/references.csv)を引き、`locator` の図表・化合物番号、節、抄録を確認する。
一つの文献を複数の分野で使うことがある。 AC080〜083 はリンカー分野の LKR01 を参照する。
`observation` は文献で報告された事実、`rationale` は符号化した構造の化学的な解釈を記録する。
たとえば AC015 のテトラゾールは、[フェニルプロピオン酸系列の比較](https://pmc.ncbi.nlm.nih.gov/articles/PMC4833640/)で
親化合物と脂溶性が近くても人工膜透過性が低下した。ここから別の分子の透過性は予測できない。

## 検索範囲

[検索スナップショット](search.csv)には検索日、検索サービス、検索式、ヒット件数、識別子の例、照会 URL を保存した。
[取得スクリプト](discover.py)は Europe PMC で `TITLE_ABS:bioisoster* AND TITLE_ABS:{term}` を
26 語について実行する。PubMed の一般検索、Crossref のタイトル検索、OpenAlex の `search` には
共通して `bioisosteric replacement` を指定した。各応答の先頭最大 10 件の識別子を記録する。
検索対象や並び順はサービス間で異なり、同じ論文の重複と補足資料もある。ヒット件数を足して精読数や採用率を求めることはできない。

この検索と並行して総説の引用、原著、後続の比較研究、公開著者稿・補足資料をウェブで調べた。
化合物名、骨格、著者、DOI で検索を広げ、検索スナップショットの先頭だけに候補を限定しなかった。
個別の追跡経路は上表の各調査記録に示す。抄録で確認できる範囲にとどまる例は `locator` に明記した。

### 追加の引用追跡

同日、各分野の代表的な系列を二つずつ選び、下記の英語検索式で再検索した。
ヒットのうち下表の論文と直接関連する図表・補足資料を照合し、既存の接続位置・置換基と比較した。
年は検索語の一部であり出版年のフィルターではない。

|系列|再検索に使った語|照合結果|
|---|---|---|
|カルボン酸| `"phenylpropionic acid" "isosteres" Lassalas 2016 2025 carboxylic acid phenols fluorinated` |[原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC4833640/)と[フッ素化系列](https://pmc.ncbi.nlm.nih.gov/articles/PMC11003450/)は収録済み。同じ置換を別の親化合物に適用した例は統合した。|
|ホスホチロシン| `"phosphotyrosine isosteres" "Grb2" malonyl phosphinate 2025` |[総説](https://pmc.ncbi.nlm.nih.gov/articles/PMC7233463/)とホスフィン酸系列の[第1報](https://pubmed.ncbi.nlm.nih.gov/11055351/)・[第2報](https://pubmed.ncbi.nlm.nih.gov/11055352/)を再確認。各例のリン上の置換基を抄録からは確定できず保留。|
|tert-ブチル基| `"tert-butyl" "isosteres" trifluoromethylcyclobutyl oxetane 2026 metabolic stability` |[シクロプロパン](https://pmc.ncbi.nlm.nih.gov/articles/PMC4027455/)に続き、[シクロブタンの図6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11600199/)と[段階的フッ素化の図4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10521027/)を照合して FG027〜030 に反映。[後続のビルディングブロック研究](https://pubmed.ncbi.nlm.nih.gov/41606672/)のアミン等は置換基の接続先が芳香族炭素に限られる今回の条件から外れる。|
|脂肪族ニトロ基| `"The Trifluoromethyl Group as a Bioisosteric Replacement" "nitro" PAMs replacement analogues` |[CB1 研究の表1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7871173/)で R⁴ のメチレンを含む置換を確認。5 と 33、5 と 41 は他の置換基が一致する。30 はニトロ体との直接比較と扱わない。|
|アミノオキセタン| `"amino-oxetanes" "benzamides" bioisosteres N-substituted oxetanes 2026` |[先行研究](https://www.nature.com/articles/s41557-021-00856-2)から[後続の構造・物性比較](https://pmc.ncbi.nlm.nih.gov/articles/PMC12951551/)まで追跡。二級アミドの接続は LK008 に一致する。図2・Scheme 1B のモルホリン系列 9〜12 ではアミド窒素に水素がないため、環を含めた LK080 として区別した。|
|露出極性表面積（EPSA）| `"pharmacokinetics" "amide bioisosteres" EPSA oxadiazole regioisomers sulfonamide 2025` |[比較研究の図2・5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9190035/)と[著者公開版の補足表 S1](https://chemrxiv.org/engage/api-gateway/chemrxiv/assets/orp/resource/item/6230983613d47814e58f712c/original/supporting-information-file.pdf#page=3)を照合。酸の α,α-ジフルオロ化、α,α-ジメチル化、ニトロ基、1,3,4-オキサジアゾロンへの置換を AC080〜083 に反映。図6のフェノールと複素環の比較は位置の特定が必要なため[保留](groups/pending.csv)。アミドの本文中の 1,2,5-オキサジアゾール表記は補足表の 1,2,4 と異なるため、独立した 1,2,5 型に数えなかった。|
|架橋環| `"Benzene" "bioisosteres" 2-oxabicyclo[2.1.1]hexane meta para 2026` |[総説の図18・19](https://www.beilstein-journals.org/bjoc/articles/20/78)と[原著の図1](https://onlinelibrary.wiley.com/doi/10.1002/anie.202319831)でメタ・パラの区別を確認。[1,3-置換体の不斉合成](https://www.nature.com/articles/s44160-026-01048-x)による接続関係は RG029 と重なる。|
|ピリジン| `"3-azabicyclo[3.1.1]heptane" pyridine bioisostere rupatadine 2026` |[原著の Scheme 7](https://onlinelibrary.wiley.com/doi/full/10.1002/anie.202304246)からルパタジンと比較された化合物 52 の N-メチル基を確認し RG067 に反映。|

今回の追跡では、官能基、酸、リンカーに独立した置換対を追加した。
上表で照合した系列に限ると、追加分のほかに、接続位置を確認できて現在の適用条件で符号化できる未収録の対は見つからなかった。
アミドの異性体表記の相違、縮合環の置換位置、スルホキシドの相対配置、六配位硫黄の幾何検証などは再調査の対象になる。
全文を確認できない報告、特許、購読制データベース、全引用・被引用ネットワークの探索は完了していない。

## 採用と検証

- 原著・総説等で置換が明示されるか、同系列の比較に根拠があり、両側のフラグメントと
  1〜3 個の接続点を特定できるものを採用する。隣接残基を同時に変更する例や立体配置が鍵になる例では、
  必要な構造を表現できない場合に `pending`（確認待ち）または `excluded`（今回の対象外）とする。
- `activity` は測定した活性、`property` は物性、`literature` は文献の提案や使用例、
  `mmp` は matched molecular pair（共通骨格を持ち局所的に異なる分子対）の解析に基づく。
  活性の記録には代替基同士の比較もある。直接の親化合物との対照の有無は `observation` を見る。
- [ビルド](build.py)で同じ接続番号付き構造の重複をまとめ、逆向きと同じ `pair_id` を使う。
  例として FG020 と LK036 はチオ尿素・尿素の対を別の方向から扱っている。
  [根拠表](../src/biohop/data/evidence.csv)の `record_id` から元のペアをたどれる。
  `reported` は採録した比較方向、`inferred_reverse` は構造から生成した逆方向を指す。
  MMP 由来のルールは[拡張表](../src/biohop/data/extended_rules.csv)に分ける。
- [テンプレート](templates.py)は外側の炭素との単結合を想定する。比較用に接続番号順でフェニル、メチル、エチルを付ける。
  期待する生成物と負例で反応の適用範囲を検査する。負例はその変換が起こらないはずの構造である。
  [特徴比較](pharmacophores.py)では、共通部分を重ねて局所特徴と接続方向を比較する。
  [計算条件](../src/biohop/data/method.csv)は配布データに含めた。代表例の特徴数、距離、角度から標的での結合様式は確定できない。

## 外部データと利用条件

次の資料は検索・比較方法や収録範囲の確認に用いた。これらのデータベースの生データや反応集を一括転記していない。
本プロジェクトの置換対は個々の文献に基づいて独自に記述した。原資料を別途再利用する際はそれぞれの条件を確認する。

|資料|確認した範囲と条件（2026-12-27）|
|---|---|
|[SwissBioisostere](https://www.swissbioisostere.ch/)|[SIB の利用条件](https://swissbioisostere.ch/termsofuse.html)はデータベースを [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) で提供する。出典、ライセンスへのリンク、変更点を明示する。利用条件には[初報](https://doi.org/10.1093/nar/gks1059)と[更新論文](https://doi.org/10.1093/nar/gkab1047)の引用案内もある。サイトやロゴには別の扱いがあり、機密データの入力や医療目的の使用は禁止されている。|
|[ChEMBL](https://www.ebi.ac.uk/chembl/)|[公式 FAQ のライセンス節](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/general-questions)ではデータベースは [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。帰属表示と改変物の再配布時の継承条件がある。商用ソフト由来の計算値には別途注意事項がある。[BioSTAR 論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12406194/)の集計結果を参照した。|
|[NeBULA](https://doi.org/10.1016/j.medidd.2025.100231)|論文の表示は [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)。[公開リポジトリ](https://github.com/xinh03/NeBULA)は [MIT License](https://github.com/xinh03/NeBULA/blob/main/LICENSE) で、対象ソフトウェアの複製・実質的部分には著作権表示と許諾文を含める。オンラインサービス全体や別配布の資料に同じ許諾が及ぶかは未確認。|
