# リンカーの文献調査

2026-12-27 に PubMed、PMC、出版社、大学の著者稿を検索した。
[書誌](references.csv)は 42 件、[採用した根拠](pairs.csv)は 80 件
（文献上の提案・先例 51、分子対解析 13、活性 10、物性 6）。
[保留・除外](pending.csv)はそれぞれ 7 件、6 件。LK036 と LK043 は
官能基側の FG020、FG022 と同じ構造対の別報。LKR40 と ACR04 は同一論文で、
ここでは 9 と 12 の向きの違いのみを採用した。分野ごとの件数は単純加算できない。

## 検索と追跡

ウェブ検索の対象ドメインを `pubmed.ncbi.nlm.nih.gov`、`pmc.ncbi.nlm.nih.gov` に
絞った検索と、論文名・化合物名・DOI による再検索を併用した。代表的な経路を示す。

- `amide bond bioisosteres`、`peptide bond isosteres` で
  [Kumari ら](https://pmc.ncbi.nlm.nih.gov/articles/PMC7666045/)、
  [ペプチド結合の比較](https://pmc.ncbi.nlm.nih.gov/articles/PMC3253576/)、
  [2025 年の総説の図 4](https://www.mdpi.com/1424-8247/18/9/1377)を確認。
  `ketomethylene`、`methyleneoxy`、`CH2S`、`hydroxyethylene`、
  `chloroalkene`、`trifluoromethylalkene`、`phosphinate` を追加して
  原著の化合物・立体配置・評価系を追跡した。活性低下例も残した。
- `amide bioisosteres matched molecular pairs EPSA` で
  [実測極性の比較](https://pmc.ncbi.nlm.nih.gov/articles/PMC9190035/)に進み、
  `oxadiazole amide regioisomers` で[異性体比較の表 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4867490/)、
  `amino-oxetanes benzamides` で[後続の 12 対の研究](https://pubmed.ncbi.nlm.nih.gov/41636623/)を確認。
- `urea thiourea bioisosteric replacement` で
  [総説の図 8–17](https://pmc.ncbi.nlm.nih.gov/articles/PMC8293013/)から
  torasemide、BM 20、cyanoguanidine、squaramide、BMS-193885 をたどった。
  さらに `non-urea functionality` と `replacing urea with carbamate` で
  [加水分解酵素の研究](https://pubmed.ncbi.nlm.nih.gov/19168352/)と
  [PSMA リガンドの比較](https://pubmed.ncbi.nlm.nih.gov/42623854/)まで確認した。
- `ester bioisosteres` と `oxime ether`、`oxadiazole`、`oxetane ether`
  を組み合わせ、[メチルエステル置換](https://pubmed.ncbi.nlm.nih.gov/1895293/)、
  [エチルオキシムエーテル](https://pubmed.ncbi.nlm.nih.gov/12852746/)と
  [後続報の構造名](https://pmc.ncbi.nlm.nih.gov/articles/PMC400527/)を照合。
  `3,3-diaryloxetanes`、`sulfanyl oxetanes`、`sulfoximines`、
  `N-acylsulfonamides` へ広げ、[ジアリール系列の図 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672821/)と
  [Francisco らの著者稿](https://escholarship.org/content/qt3k75582x/qt3k75582x.pdf)を確認した。

再検索で重複した例、環融合や隣接残基の変更を伴う例、位置を確定できない例は
追加しなかった。公開範囲には抄録のみの論文があり、全文・補足資料や全被引用文献を
網羅できたとはいえない。論文中の図表・原データの転載は行わず、構造を独自に
符号化し、報告内容を `observation`、代表例での解釈を `rationale` に分けた。

## 構造とファーマコフォアの検証

RDKit 2026.09.3 で 1 番にフェニル、2 番がある場合はメチルをつけ、80 件の正逆変換、
陰性対照と配座比較を検査した。原著での置換部位はペプチドやジアリールなどに
限定される場合がある。共通キャップは比較用であり、原著の分子をそのまま再現した
試験ではない。両端を交換できる尿素等では、非対称な生成物の向きも確認する。

- LK009 の逆アミドでは 1 番側のカルボニルと 2 番側の NH が入れ替わる。
  特徴数は等しいが、接続点からの距離は変わる。LK046 と LK047 も環 N の位置を
  区別する。LK014 と LK015 では F の優先順位のため、炭素出口が trans の方が Z。
  立体未指定の置換体や互変異性体では配座の代表値を個々の異性体の値と解釈しない。
- RDKit の `BaseFeatures.fdef` は炭素 3 個に単結合した 3 価 N も Donor とする。
  LK002 の N-メチルアミドでは NH が消えても Donor が 1 個残る。
  LK014・015 の孤立した F は Acceptor と判定されるが、
  [ペプチドの比較](https://pmc.ncbi.nlm.nih.gov/articles/PMC3253576/)では
  フルオロアルケンの水素結合能は弱い。点の近接は強い相互作用を意味しない。
- LK005・058 のイミン N、LK044・079 のニトロ酸素、LK004・036 の
  チオカルボニル硫黄はこの定義では Acceptor に入らない。逆に LK029–031 の
  ZnBinder は構造パターンの一致で、亜鉛結合の測定結果ではない。
  LK069・070・072 の生成部には特徴点がなく、共通キャップだけで一致と判断しない。
  これらの差は計算結果に残し、酸塩基平衡や結合活性の推定には用いない。

[アミノオキセタンの原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC12951551/)の図 2 と
Scheme 1B で、二級アミド 2b（LK008）とモルホリンを含む三級アミド 9b–12b
（LK080）を区別した。後者はモルホリン全体を含む 1 点接続に限定し、
両辺にあるモルホリンの特徴も局所特徴に含めた。ベンズアミドの置換を
中性炭素への接続に一般化しており、芳香環以外への適用は外挿となる。
