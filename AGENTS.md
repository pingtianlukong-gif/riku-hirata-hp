# HP（平田陸空 自己紹介サイト）— Codex/エージェント用ガイド

このファイルは Claude Code で溜まった開発経緯・失敗の教訓を、他のコーディングエージェント（Codex等）にも引き継ぐために書いたもの。**編集前に必ずこのファイルと `index.html` を読み直すこと**（後述の通り、複数エージェントを行き来して開発しているため前回の編集が丸ごと変わっていることがある）。

## 全体構成

- 単一ファイル `index.html`（CSS/JS全部インライン、ビルド不要、ダブルクリックで開ける）。写真は `images/`。
- 公開先: **Firebase Hosting** → https://riku-hirata-hp.web.app 。GitHub `pingtianlukong-gif/riku-hirata-hp`（Public）。
- `firebase.json` は `"public": "."` = このフォルダ直下を丸ごと公開する方式（`public`フォルダの二重管理はしない）。
- 更新手順: ①`python update_youtube.py`で数値更新 → ②このフォルダで `firebase deploy --only hosting`。firebase/nodeがPATHに無い場合は `$env:PATH="C:\Program Files\nodejs;$env:APPDATA\npm;$env:PATH"` を前置きして `firebase.cmd` を叩く。

## 絶対に守る開発ルール（過去の失敗から）

1. **コンテンツの可視性をCSSアニメ任せにしない。** `opacity:0`＋アニメで表示する作りは `prefers-reduced-motion` でアニメが無効化され画面が真っ白になった前例あり。常に「デフォルトで見える／アニメは装飾」にする。reduced-motion でも最終状態が見えること。
2. **「0から伸びる」系グラフは、最終値で描画してからJSで0→最終値へ動かす。** 最初から0で描画してJS頼みにすると未発火時に空になる（同じ真っ白リスク）。
3. **要素選択は focus/focusin より click を使う。** ヘッドレスプレビューではプログラム的`.focus()`が発火しないことがある。
4. **編集前に必ずファイルを再読込する。** 複数エージェント/ツールを行き来して開発しているので、思い込みで編集しない。
5. **保留事項を放置しない。** 必要情報（例: 外部リンクURLなど）は最後にまとめて確認・回収する。
6. **CSSは"後勝ち"。** レスポンシブ調整は必ずファイル末尾のブロックで行う（過去に非メディアの指定がレスポンシブ指定より後ろにあり上書きしてスマホ崩れを起こした）。
7. **APIキーはコードにベタ書きしない。** `apikey.txt`（gitignore済・環境変数 `YOUTUBE_API_KEY` でも可）から読む。過去に一度キー漏洩→ローテーション済み。

## 現在の設計（要点）

- Apple風ライトデザイン。色/フォント/角丸の調整は `</style>` 直前の最終上書きブロック（コメント `Apple-inspired refinement`）に集約。
- section順: nav → hero → 文字マーキー → #school(留学/NTU) → #products → #story(年表) → #youtube(2チャンネル) → #prep(留学準備タイムライン) → #gallery(noteリンク) → #about → #faq → #comments(ゲストブック) → CTA → footer。
- **編集モード（オーナー限定・即公開CMS）**: `?edit`でアクセス→Googleログイン(`pingtianlukong@gmail.com`のみ書込可)→「カスタマイズ」ボタンで文章/表示・非表示/フォントサイズ/アイコンを編集→Firestore(`site/main`)に即保存→全員へ即反映。ローカル`file://`では認証不可のため閲覧のみ。
- **応援コメント（ゲストブック）**: Firestore `comments`コレクション。匿名投稿可、削除はオーナーのみ。
- YouTubeデータは末尾`<script>`の`NEW_VIDEOS`/`OLD_VIDEOS`配列等、`update_youtube.py`が正規表現で書き換え。

## 週次自動更新

Windowsタスクスケジューラ「HP YouTube Weekly Update」が毎週月曜10:00に `weekly_update.ps1`（update_youtube.py→firebase deploy）を実行。ログは`weekly_update.log`。**このタスクスケジューラ設定自体はローカルWindows側の設定であり、Codexなど別ツールに切り替えても自動では引き継がれない**（このPC上に残っているので動作は継続する）。

## 開発環境の注意（Claude Code固有・参考情報）

プレビューでの全体スクリーンショットは外部フォント/YouTube CDN待ちでタイムアウトすることがあった。DOM直接検証（ブラウザのdevtools等）で代替するとよい。
