# BioIsosterHopping

[English](README.md) · [変換ルールと比較表](src/biohop/data/) · [文献調査](research/README.md) · [再現試験](benchmarks/README.md)

`biohop` は入力した SMILES の各部位に、RDKit でバイオアイソスターの置換を
1 回ずつ適用する CLI です。生成物から置換箇所、文献の該当箇所、代表構造の
ファーマコフォアの違いを調べられます。導入後の処理はオフラインで完結します。

## 安息香酸のカルボキシ基を置き換える

リポジトリ直下で uv を使います。Python 3.12 と RDKit 2026.09.3 を使用します。

```sh
uv sync --locked
uv run --locked biohop validate
uv run --locked biohop generate --smiles 'O=C(O)c1ccccc1' --category acid -o products.csv
uv run --locked biohop rules show AC015-F
```

標準の酸性基ルールで 26 種の候補を得ます。その一つを出力から抜き出すと次のようになります。

|項目|値|
|---|---|
|生成物| `c1ccc(-c2nnn[nH]2)cc1` |
|ルール| `AC015-F` カルボン酸から 1H-テトラゾール-5-イル基 |
|置換した入力原子| `0, 1, 2` |
|出典| [Lassalas ら、表 1 の化合物 1 と 16](https://doi.org/10.1021/acs.jmedchem.5b01963) |

原著はフェニルプロピオン酸系列での比較です。安息香酸への適用は構造上の一般化です。
候補の活性、膜透過性、合成可能性は予測していません。

## 一括処理と検索

```sh
uv run --locked biohop generate --input examples/molecules.csv -o products.csv --report issues.csv
uv run --locked biohop rules list --category amide
uv run --locked biohop rules list --extended --evidence mmp
uv run --locked biohop generate --smiles 'Cc1nnn[nH]1' --category acid --reverse
```

Python 3.12 の仮想環境があれば `python -m pip install .` でも導入できます。
その場合は `biohop` から始めます。NumPy は RDKit の依存関係として入ります。
NumPy のバージョン固定と SciPy の導入はファーマコフォアを再計算する開発環境だけで行います。
Docker では初回ビルド時に依存関係を取得します。

```sh
docker build -t biohop:dev .
docker run --rm --network none biohop:dev generate --smiles 'CC(=O)O' > products.csv
```

### ルールの選択

独立した構造対は **265 組**です。同じ対の逆向きと重複報告は 1 組にまとめました。
両方向の報告がある対が 1 組あります。標準の 239 方向を主根拠で分類すると活性比較 61、物性比較 87、
文献での提案・類例 91 です。活性が下がった例や直接の対照がない例も含みます。

| `generate` と `rules list` のオプション |適用方向数|対象|
|---|---:|---|
|指定なし|239|標準表の報告方向|
|`--extended`|266|観測された分子ペア（MMP）の 27 方向を追加|
|`--reverse`|474|標準表の推定逆方向を追加|
|`--extended --reverse`|528|重複を除いた全方向|

`--category` は `acid`、`amide`、`arene`、`saturated_ring` などの分類を一つ指定します。
`--evidence` は `activity`、`property`、`literature`、`mmp` のいずれかで絞り込みます。
MMP だけを選ぶには `--extended --evidence mmp` を併用します。
推定逆方向には元の出典と `inferred_reverse` を記録します。

`rules list` の `category` と `evidence_type` は主根拠を表し、全出典の分類は
`categories` と `evidence_types` の JSON 配列で確認できます。主根拠は
activity、property、literature、mmp の優先順、同順位は記録 ID 順で決めます。
複数の条件を指定すると同じ出典で両方を満たすものを検索します。
`FG022-F` には basic の活性比較と thiourea の文献例があるため、
`--evidence literature` は主根拠が文献の 91 件にこの 1 件を加えた 92 件を返します。
`rules show` で出典ごとの解釈も確認できます。

`LK009-F` と `LK075-F` は二つの接続点を交換すると同じルールで逆変換できます。
旧 ID の `LK009-R`、`LK075-R` を `rules show` に渡すと、指定した ID を
`requested_rule_id` に表示し、対応する `-F` の内容を返します。

### 入出力と制約

- 単一構造は `--smiles`、複数構造は `--input` で [UTF-8 CSV](examples/molecules.csv)
  を渡します。列名は `id,smiles` とし、各行に異なる ID を付けてください。
  どちらの列も前後の空白を除いて処理します。
- 各入力の各部位を独立に 1 回だけ置換します。生成物は立体を含む canonical SMILES で
  並べ、同じ入力行から得た同一生成物をまとめます。先頭の `input_id,input_smiles,product_smiles`
  に続く各列は JSON 配列です。各配列の同じ位置が一つの変換経路に対応します。
  `atom_indices` は通常の明示水素を除いた後の入力における 0 始まりの RDKit 原子番号です。
- 単一成分を指定してください。塩などの複数成分、ダミー原子、原子マップ、ラジカル、
  CXSMILES、末尾の名称は扱いません。電荷や互変異性体は自動で正規化しません。
  置換自体が電荷を変える場合があります。二つの置換基が等価になり、四面体中心や
  E/Z の区別が消えた生成物は採用します。それ以外の立体情報の消失、判定が不確かな
  消失、除去対象の同位体はエラーにします。未指定の立体は列挙しません。
- 接続点は 1〜3 個で、中性の炭素と単結合でつながる部分を扱います。一部のルールでは
  芳香族炭素に限定します。環を切断する編集、置換部分に余分な枝がある場合、O・S・N と
  二重結合する炭素への接続は対象外です。
- 既定では生成物を標準出力、診断を標準エラーに出します。`-o products.csv` を指定すると
  診断は `products.issues.csv` に保存します。`--report` で変更できます。出力先は上書きします。
  終了コード 0 は候補なしの `no_match` を含みます。1 は `invalid_input` または
  `rejected_edit` があり、正常な結果を保存した場合です。2 は引数、ファイル、DB のエラーです。

## 文献とファーマコフォアの確認

[標準表](src/biohop/data/rules.csv)・[拡張表](src/biohop/data/extended_rules.csv)と
[根拠表](src/biohop/data/evidence.csv)は `rule_id`、[書誌](src/biohop/data/references.csv)
とは `reference_id` で結合できます。採用ルールの根拠は重複を除く 78 報です。
4 つの検索サービスと引用調査を用いました。[調査範囲](research/README.md)と
[採用・保留・除外の記録](src/biohop/data/candidates.csv)を公開しています。

`rules show` は根拠、[変換前後の比較](src/biohop/data/pharmacophores.csv)、
同じ置換元を持つ[候補間の比較](src/biohop/data/comparisons.csv)を JSON で返します。
候補間比較は拡張・推定逆方向も含めて 2,232 件です。値は共通の置換基を付けた代表構造で
事前計算しています。入力分子や標的との複合体での値とは区別してください。
[計算法と読み方](docs/pharmacophores.md)で具体例を説明します。

## 再現と検証

```sh
uv run --locked python -m research.check_release
uv run --locked python -m benchmarks.evaluate
uv run --locked python -m pytest -q
```

[カタログ外の文献例](benchmarks/heldout.csv)は標準で 8/12、拡張で 10/12 が
構造とルール ID の両方で一致しました。2 例を E/Z 保持の修正に使ったため盲検成績とはいえません。
イミン炭素への接続と 2H 互変異性体が未一致です。既知の対照例は 6/6 が一致しました。
[各例の結果](benchmarks/results.csv)と[評価方法](benchmarks/README.md)を参照してください。

[調査用 CSV](research/) を編集したら、`uv run --locked python -m research.build` で
配布用 CSV を再生成します。`research.check_release` は一時ディレクトリで再生成して照合します。
文献検索を更新する `research.discover` は外部サービスに検索語を送ります。

[開発手順](CLAUDE.md) · [コードのライセンス](LICENSE) · [調査資料の利用条件](research/README.md)
