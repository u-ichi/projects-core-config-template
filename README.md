# projects-core-config-template

Claude Projects のプロジェクト指示を GitHub で管理する plugin `projects-core` 用のひな形リポジトリであり、各段の指示と自分の plugin（skill・hook・output style）の両方の見本を持つ。

## 使い方

1. このリポジトリの **Use this template** から自分の private リポジトリを作る（public リポジトリの fork は private にできないため、fork では作らない）。
2. `projects/example/` を自分のプロジェクト名に変えるか新しいディレクトリを追加し、各段の `AGENTS.md` と `settings.md` を書き換える。
3. `.claude-plugin/marketplace.json` の `name` を自分のリポジトリ名に変える。
4. `plugins/example/` を何をするかを表す名前に変えて使い、`.claude-plugin/marketplace.json` の `name`・`source` と `plugin.json` の `name` も同じ名前に変える。
5. 自分のリポジトリを https://claude.ai/customize/plugins に marketplace として足し、自分の plugin を入れる。

仕組みと初期設定の手順は [projects-core の README（推奨運用）](https://github.com/u-ichi/agent-plugins/tree/main/plugins/projects-core#推奨運用) を参照する。
