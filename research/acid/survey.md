# 酸性官能基とその置換候補

2026-12-27 にカルボン酸、N-アシルスルホンアミド、ホスホチロシン（pTyr）を起点に調査した。
[83 組](pairs.csv)の内訳は物性 63 組、活性 14 組、文献で使用を確認したもの 2 組、拡張 MMP 4 組。
逆方向は含めない。物性測定と標的への結合測定は別の証拠であり、代替基が中性の例や活性が下がる例も含む。
[文献 24 件](references.csv)には、構造確認、総説、保留・除外の根拠も含めた。追加分は[リンカー分野の LKR01](../linkers/references.csv)を参照する。

## 検索と引用の追跡

PubMed、PMC、大学の公開原稿、RSC の補足資料をウェブ検索した。主な検索語は次のとおり。

- `"carboxylic acid" isosteres "phenylpropionic" Ballatore`、`"oxetan" carboxylic acid bioisostere`、
  `"Structure-property relationships of fluorinated carboxylic acid bioisosteres"`、`"N-acylsulfonamide" bioisosteres Francisco`
- `site:pubmed.ncbi.nlm.nih.gov "as a carboxylic acid bioisostere"`、`"tetrazolone" "acid bioisostere"`、
  `"boronic acid" "STAT3" "carboxylic acid"`、`site:pubmed.ncbi.nlm.nih.gov "squaric acid" "monosquarate"`
- `site:pubmed.ncbi.nlm.nih.gov "phosphotyrosine" "phosphonomethyl"`、`"fluoromalonyl" tyrosine mimetic`、
  `"3'-carboxy" "Grb2"`、`"phosphotyrosine isosteres" "SH2"`

[Ballatore らの総説](https://pubmed.ncbi.nlm.nih.gov/23361977/)（ACR18）と
[中性代替基まで扱う総説](https://pubmed.ncbi.nlm.nih.gov/38579492/)（ACR24）から、比較に使える共通骨格を探した。
[ACR01](https://pmc.ncbi.nlm.nih.gov/articles/PMC4833640/) の文献 4、7 は ACR18、
[環状ジケトンの原著](https://pubmed.ncbi.nlm.nih.gov/25127105/)（ACR19）につながる。
さらに [ACR03](https://pmc.ncbi.nlm.nih.gov/articles/PMC11003450/) の文献 3〜5 から ACR04、ACR02、ACR01 を確認した。
pTyr は [Cerulli と Kritzer の総説](https://pmc.ncbi.nlm.nih.gov/articles/PMC7233463/)（ACR17）Fig. 2 と
Phosphonates、Carboxylates の各節を起点に原著の抄録（ACR05〜13）まで戻り、化合物名と評価系を照合した。

## 採用した構造と根拠

|ペア|確認箇所と扱い|
|---|---|
|AC001〜035|[Lassalas ら 2016](https://www.itmat.upenn.edu/assets/user-content/documents/Lassalas%20et%20al..pdf) Table 1 のフェニルプロピオン酸 1 と 2〜36。構造式と実験項の化合物名を照合。置換後に残るフェネチル、ベンジル、フェニル部分に応じ、COOH、CH₂COOH、CH₂CH₂COOH の境界を区別した。|
|AC036〜038|[Lassalas ら 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5554911/) Scheme 1、Tables 1–2。オキセタノール、チエタノールとそのジオキシドを採用。イブプロフェンでの再適用は重複とした。|
|AC039〜046|[Alle ら 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC11003450/) Schemes 1–2。パラアミノ置換フェニルプロピオン酸 2 に対するフッ素化アルコールとフェノール。フッ素の個数、結合位置、硫黄の酸化段階を区別した。|
|AC047〜063|[Francisco ら 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8105289/) Table 1、Fig. 3、Schemes 1–2。対照 9〜12 から末端基と結合方向が対応するものを選んだ。スルホニル側とアシル側を入れ替えない。|
|AC064〜077|pTyr の芳香環を含め、パラ位、メタ位の関係を固定した。[ACR05](https://pubmed.ncbi.nlm.nih.gov/7515682/) は PI3K、[ACR06](https://pubmed.ncbi.nlm.nih.gov/10091682/) は Grb2 の SH2 ドメインで評価した。活性欄には別の pTyr 代替基との比較も含む。[ACR08](https://pubmed.ncbi.nlm.nih.gov/8676336/) の FOMT の比較相手は OMT。AC074 は[全細胞試験がエステル型](https://pubmed.ncbi.nlm.nih.gov/16078854/)、AC075 は[リガンドへの導入](https://pubmed.ncbi.nlm.nih.gov/11527723/)までを根拠とし、遊離酸の活性値を割り当てなかった。|
|AC078〜079|[ACR14](https://pubmed.ncbi.nlm.nih.gov/36170649/) の STAT3 リガンド 4 と 7 は共有結合の寄与に注意。[ACR15](https://pubmed.ncbi.nlm.nih.gov/27714239/) のテルミサルタン 6 と 7 は[合成論文の補足資料](https://www.rsc.org/suppdata/c6/ob/c6ob01644h/c6ob01644h1.pdf#page=41)の検索抜粋（ACR16、6T の名称）で N1 接続を照合した。|

## ファーマコフォアの読み方

83 組について生成した `pharmacophores.csv` の順方向を構造と照合し、逆方向で前後が入れ替わることを確認した。
`observation` は文献の観察、`rationale` は描いた構造に対する解釈である。
フェニル基を付けた代表例の配座と、論文中の実分子や結合時の配座は区別する。

- AC007、AC008 は測定したナトリウム塩の有機アニオンのみを明示した。その他は中性表記で、pH に応じた電荷を推定しない。
  RDKit 2026.09.3 の `BaseFeatures.fdef` の `AcidicGroup` は中心が C または S に限定される。
  AC005 のホスホン酸では `NegIonizable` が 0、AC007 のスルホナートでは S=O の選び方で 2 となる。後者の形式電荷は −1。
- AC015 と AC079 は図示した NH が 1 個でも、その近傍の環窒素が `NDonor` にも一致して `Donor` が 3 になる。
  AC066 では単独の F が `HalogenAcceptor` に一致するため、架橋酸素を失っても `Acceptor` 数が変わらない。
  これらの特徴数から同時に形成できる水素結合の数は決まらない。
- AC047、AC048 は受容体・供与体数が変わらない一方、[ACR04](https://pmc.ncbi.nlm.nih.gov/articles/PMC8105289/) で
  対照 12 の pKa は 4.91、13 は 10.45、14 は 12 超だった。結合位置ごとに酸性度を確認する必要がある。
  [ACR01](https://pmc.ncbi.nlm.nih.gov/articles/PMC4833640/) のテトラゾール（AC015）は脂溶性が近くても PAMPA 透過性が低かった。
  析出・非特異的結合や不安定性が報告された化合物の欠測値は低透過性とみなさない。

## 保留と調査範囲

[保留・除外記録](pending.csv)に理由を残した。相対立体配置を区別する必要があるチエタンオキシド、
[ホスフィン酸系列](https://pubmed.ncbi.nlm.nih.gov/11055351/)と[続報](https://pubmed.ncbi.nlm.nih.gov/11055352/)のリン上置換基、
[モノスクアラート](https://pubmed.ncbi.nlm.nih.gov/43141282/)の対照構造は追加確認が必要。
[2-フリル置換](https://pmc.ncbi.nlm.nih.gov/articles/PMC9835796/)は計算上の提案として保留した。

最後に各系列の化合物名、著者名、2025〜2026 年の関連語で再検索した。上記系列では重複、
[既知置換の合成範囲の拡張](https://pubmed.ncbi.nlm.nih.gov/37799988/)、構造確認待ちが残り、新たに採用できる組は増えなかった。
特許、有料本文、補足資料を含む全報の網羅性は保証しない。図や表は転載せず、接続点を独自に設定して比較結果を要約した。
ACR03 は[公開原稿](https://escholarship.org/uc/item/8xc9b4sg)の [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 表記に従った。

### EPSA 研究の追跡

[Mitcheltree らの図 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9190035/)から
AC080–083 を拡張用に追加した。酸の α 位を置換した例では、AC080 で Hydrophobe が
1 個減り、AC081 で全種類の数が同じになる。どちらも中性表記での酸性基の特徴は残る。
AC082 ではニトロ基に置き換えたため酸のプロトンを失う。AC083 では環状 NH と
カルボニルを含む。AC018 とは窒素の位置が違う。同じ論文のオキサゾリジンジオン、
1,2,4-オキサジアゾロン、テトラゾールはそれぞれ AC017、018、015 と重複する。
