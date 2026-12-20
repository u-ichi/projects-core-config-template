# projects-core-config-template

plugin `projects-core` 用の設定リポジトリのひな形である。`projects-core` は、設定リポジトリ1つに置いた指示と plugin（skill・hook・output style）を、Claude Projects の全プロジェクトのコーディネーターとスレッドに自動で適用し続ける。このひな形は、ルートとプロジェクトのディレクトリの指示、コーディネーターとスレッドの最小の役割分担、および plugin `thread-conduct`（`coordinator-rules`・`thread-rules` の skill、hook、output style）を持つ。

## 使い方

1. このリポジトリの **Use this template** から自分の private リポジトリを作る（public リポジトリの fork は private にできないため、fork では作らない）。
2. `projects/example/` を自分のプロジェクトの名前に変えるか新しいディレクトリを足し、`AGENTS.md`・`AGENTS.claude.md`（Claude Projects 専用ルールを分ける場合）・`settings.md` を書き換える。複数のプロジェクトに共通する指示と設定を置きたいときは、`projects/<project-group>/<project>/` のようにプロジェクトグループのディレクトリをはさみ、そこに `AGENTS.md`・`AGENTS.claude.md`・`settings.md` を置く。ルートの `projects-core.json`（`{"schemaVersion": 2}`）は `projects-core` に `AGENTS.claude.md` の階層連結を有効化させる設定ファイルのため、そのまま残す。
3. `.claude-plugin/marketplace.json` の `name` を自分のリポジトリ名に変える。
4. `plugins/thread-conduct/` はそのまま使い、中の `coordinator-rules`・`thread-rules` などの skill や output style を自分の運用に合わせて書き換える。たとえば `thread-rules` の状態記号 `[返事待ち]` は、自分の呼び名などに書き換えて使える。
5. 自分のリポジトリを https://claude.ai/customize/plugins に marketplace として足し、自分の plugin を入れる。
6. Claude の consumer プラン（Free・Pro・Max）のクラウドセッションでは、auto mode の判定に `~/.claude/settings.json` とリポジトリの `.claude/settings.json` のどちらの `autoMode` も使えない。自分の許可規則は `plugins/thread-conduct/consumer-auto-mode/settings.json` の `autoMode` の `allow` に書く。

   手順5と同じ画面で `u-ichi/agent-plugins` も marketplace として足し、plugin [`consumer-auto-mode`](https://github.com/u-ichi/agent-plugins/tree/main/plugins/consumer-auto-mode) を入れる。この plugin が上のファイルを直接読み、auto mode で拒否された操作を自分の許可規則で判定し直す。規則の変更を `main` に入れると次のセッションから反映される。

仕組みと初期設定の手順は [projects-core の README（設定リポジトリに指示と plugin を置く）](https://github.com/u-ichi/agent-plugins/tree/main/plugins/projects-core#設定リポジトリに指示と-plugin-を置く) を参照する。
