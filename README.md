# 専門医への演習

専門医レベルのオリジナル問題で内科・小児科・救急科を演習するWebアプリ（PWA）です。学会や専門医機構の試験問題・過去問ではありません。

- スマホで開いて「ホーム画面に追加」するとアプリとして使えます（一度開いた科目はオフラインでも動作）
- 学習データ（成績・段位・復習予定）は科目ごとに端末内に保存されます。Googleログインによる端末間の引き継ぎ（任意）は [docs/SYNC_SETUP.md](docs/SYNC_SETUP.md) を参照
- 学習目的の教材です。実際の診療判断には用いないでください（[利用規約](terms.html)・[プライバシーポリシー](privacy.html)）
- ライセンス: CC BY-NC-SA 4.0（[LICENSE](LICENSE)）

## ファイル構成
- `index.html` … アプリ本体（科目選択＋演習エンジン）
- `data/naika.js` `data/shouni.js` `data/kyukyu.js` … 各科目の問題データ
- `sw.js` `manifest.webmanifest` `icons/` … ホーム画面追加・オフライン用
- `sync-src/` `sync.bundle.js` `firebase-config.js` `firestore.rules` … クラウド同期（任意）
- `data/stats.json` … 問題ごとの正答率と作者の難易度固定。GitHub Actions（`.github/workflows/stats.yml`、`tools/export_stats.mjs`）が毎日 Firestore から書き出す。アプリは Firestore を直接読まずにこれを読む（無料枠の節約）
- `terms.html` `privacy.html` … 利用規約・プライバシーポリシー

## データを直したとき
```
python3 tools/check_data.py   # 問題データの検査（誤りが0件になるまで直す）
python3 tools/stamp.py        # 版番号を中身から決めて sw.js と index.html に書き込む
```
- プルリクエストごとに GitHub 上で同じ検査が走ります（`.github/workflows/check.yml`）
- 検査の中身：問題番号の重複、選択肢の数、「Nつ選べ」と正解数、選択肢の「のみ」「だけ」、暗記ポイントの体言止め・「→」「＝」の誤用、関連知識と事典の対応 など
- 関連知識は事典本文と同じ文章なので、問題側には項目名（`dd`）だけを置いています。事典にない独自の文章を出したい問題だけ `deepdive` に本文を書きます。`dd` と `deepdive` の両方があるときは、表示は `deepdive`、事典との紐づけは `dd` を使います。`python3 tools/pack_deep.py` で写しを参照に置き換えられます
- 事典の「関連項目」（`rel`）は `python3 tools/relate.py` でつなぎ直せます（名前の親子、本文に名前・略称が出てくる項目、その項目に言及している項目の順で最大10件。手でつけた関連項目は先頭に残る）。項目を足したら実行し、つながりの足りない項目は手で `rel` を足します
- 事典の並び順は読み（`k`）で決まります。疾患・薬剤を足したら `python3 tools/yomi.py` で読みをつけ直してください（要 `pip install fugashi unidic-lite jaconv`。読み違えは `READ_FIX` に足す）。英字・数字で始まる項目は「A–Z」として先頭にまとまります
- 薬剤事典（`data/ref.js`）の大きな括り（`g`）は `tools/drug_groups.cjs` で決めています。薬を足したらそこにも名前を足して `node tools/drug_groups.cjs` を実行します
- 制度やガイドラインに左右される問題は `python3 tools/review_list.py` で一覧にできます。出典に当たって確かめた問題には `chk`（例 `"2026-11"`）を書くと、解説の下に確認時期が出ます
