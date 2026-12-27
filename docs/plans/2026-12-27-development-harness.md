# 開発ルールと進捗チェックの導入

Status: In progress

## 背景

BioIsosterHopping には README とライセンスだけがある。開発者とコーディングエージェントが
同じ手順で作業を始め、次のセッションに決定事項と検証結果を引き継げるようにする。
[cuFEP の開発ルール](https://github.com/ytworks/cuFEP/blob/d2fe912b2a01f69135640e07753b3e1c7ebd88b8/CLAUDE.md)
と [LeadOptimizer の初回 PR](https://github.com/ytworks/LeadOptimizer/pull/1) を参考にする。

## 方針

1. `AGENTS.md` から `CLAUDE.md` を参照し、作業開始、テスト、コミット、PR の手順を共有する。
2. 重要な変更は `docs/plans/` に日本語で計画を残し、現状と履歴は `PROGRESS.md` に英語で記録する。
3. Python 標準ライブラリで進捗を検査する。Claude Code のセッション開始時には警告を出し、
   PR と main への push では GitHub Actions で検査と単体テストを実行する。

## 守る条件

- 進捗は Product、Current Status、Change Log の順で、上限はそれぞれ 25 行、80 行、10 件。
  全体は 200 行以内に収める。古い履歴を退避するときは最新 5 件を残し、原文を保存する。
- アプリケーションの仕様や実行環境は、この変更では決めない。

## 検証

- 進捗ファイルの検査と単体テストを実行し、節の欠落・重複・順序違反、各上限の境界、
  コード例の中にある見出しを確認する。
- 同じ不正なファイルに対し、検査単体では失敗し、起動時のコマンドでは警告を出して
  正常終了することを確認する。
- PR で CI の結果とレビューを確認する。
