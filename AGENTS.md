# 全プロジェクト共通の指示

ここに書いた内容は、すべての Claude Project のプロジェクト指示の先頭に入る。

## この設定リポジトリで作業するとき

- 各段の `AGENTS.md` を変える PR を出す前に、リポジトリのルートで `projects-core instruction-size` を実行し、全プロジェクトが UTF-8 で 16,000 バイト以下であることを確かめる。
- `plugins/` を変える PR では、CI の plugin の確認（`python3 scripts/check-plugins.py`）が通ることを確かめる。
