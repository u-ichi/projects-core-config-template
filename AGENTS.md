# 全プロジェクト共通の指示

ここに書いた内容は、すべての Claude Project のプロジェクト指示の先頭に入る。

## この設定リポジトリで作業するとき

- 各段の `AGENTS.md` を変える PR を出す前に、リポジトリのルートで `projects-core instruction-size` を実行し、全プロジェクトが UTF-8 で 16,000 バイト以下であることを確かめる。
- 各段の `settings.md` の `## auto mode の classifier で許可するコマンド` の表を変えたら、リポジトリのルートで `projects-core build-auto-mode-allow` を実行し、作り直した `auto_mode_allow.json` を同じ PR に入れる。
