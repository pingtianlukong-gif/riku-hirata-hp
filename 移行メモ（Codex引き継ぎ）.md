# HP プロジェクト 移行メモ（Codex引き継ぎ用）

このリポジトリを Claude Code から Codex に引き継ぐための移行メモ。最終更新: 2026-07-05。
開発の細かい教訓・設計は `AGENTS.md` に、本ファイルは「引き継ぎに必要な全体像」を担当する。

---

## 1. プロジェクト概要

- **目的**: 平田陸空の自己紹介サイト（自作の1ページHP）。プロフィール／留学／YouTube／活動を紹介し、**オーナー本人がブラウザ上で直接編集して即公開できるCMS**として運用する。
- **公開URL**: https://riku-hirata-hp.web.app （Firebase Hosting）
- **GitHub**: `pingtianlukong-gif/riku-hirata-hp`（Public）
- **主要な技術スタック**:
  - **フロント**: 単一ファイル `index.html`（HTML/CSS/JS を全部インライン。ビルド不要・フレームワークなし・npmなし）
  - **バックエンド/インフラ**: Firebase — **Hosting**＋**Firestore**（東京 asia-northeast1）＋**Authentication**（Googleログイン）。Firebase JS SDK v10.12.2 を gstatic の ESM モジュールでブラウザ読み込み
  - **データ更新**: `update_youtube.py`（Python 3・標準ライブラリのみ、外部依存なし）。YouTube Data API v3 でチャンネル統計と動画を取得し `index.html` を正規表現で書き換え
  - **CI**: GitHub Actions（`.github/workflows/` に Firebase Hosting 用の merge / pull-request ワークフロー）
- **アプリ/処理の入口**:
  - `index.html` … サイト本体（これが全て）
  - `update_youtube.py` … YouTubeデータの更新処理
  - `weekly_update.ps1` … 週次更新のラッパー（`update_youtube.py` → `firebase deploy` を順に実行）

---

## 2. よく使うコマンド

> **前提**: firebase/node が PATH に無いことがある。その場合は先頭に
> `$env:PATH="C:\Program Files\nodejs;$env:APPDATA\npm;$env:PATH"` を付けて `firebase.cmd` を叩く。

| 目的 | コマンド |
|---|---|
| **ローカルプレビュー起動** | `python -m http.server 8099 --directory C:\Users\Owner\Downloads\Mybrain\HP` → http://localhost:8099 |
| **YouTubeデータ更新** | `python update_youtube.py` |
| **デプロイ（公開）** | `firebase deploy --only hosting` |
| **Firestoreルールのデプロイ** | `firebase deploy --only firestore:rules` |
| **週次更新（更新＋デプロイ一括）** | `powershell -File weekly_update.ps1` |
| Firebaseログイン確認 | `firebase login:list` / 未ログインなら `firebase login` |

- **build**: なし（静的サイトなのでビルド工程は存在しない。「build 相当」＝ `firebase deploy`）。
- **test / lint / format**: **設定なし**（テスト・リンタ・フォーマッタは導入していない）。動作確認はブラウザで開いてコンソールエラーを見る方式。
- ⚠️ **ローカルプレビューは閲覧専用**。編集機能（カスタマイズ）はGoogle認証が必要で、`localhost` / `file://` では認証が通らない。編集の動作確認は**デプロイ済みドメインで `?edit`** を使う。

---

## 3. 重要なファイル

| ファイル | 役割 |
|---|---|
| **`index.html`** | サイト本体。全セクション＋インラインCSS/JS＋Firebaseモジュール(2つ)＋YouTubeデータ配列。**触る頻度が最も高い唯一の実装ファイル。** |
| **`AGENTS.md`** | 開発ガイド・過去の失敗と再発防止策（編集前に必読） |
| **`移行メモ（Codex引き継ぎ）.md`** | 本ファイル |
| `firebase.json` | Hosting設定（`public: "."`＝直下を丸ごと公開／ignoreリスト／`/`と`/index.html`は no-cache ヘッダ）＋Firestoreルール参照 |
| `.firebaserc` | プロジェクトエイリアス（default = `riku-hirata-hp`） |
| `firestore.rules` | Firestoreセキュリティルール（`site/main`はオーナーのみ書込／`comments`は誰でも投稿・オーナーのみ削除） |
| `update_youtube.py` | YouTubeデータ更新スクリプト |
| `weekly_update.ps1` / `weekly_update.log` | 週次更新ラッパーと実行ログ |
| `apikey.txt` | YouTube APIキー（**gitignore済・絶対にコミットしない**） |
| `.github/workflows/` | Firebase Hosting CI（merge / pull-request） |
| `images/` `videos/` | 画像・動画アセット |
| `_originals/` | 元データ退避（gitignore済） |
| `.claude/launch.json`（作業フォルダ側） | プレビューサーバ "hp"（python http.server:8099）の定義 |

- **設定ファイル**: `firebase.json` / `.firebaserc` / `firestore.rules` / `.gitignore`
- **触る頻度が高い場所**: ほぼ `index.html` のみ。特に `</style>` 直前の最終上書きブロック（コメント `Apple-inspired refinement`＝色/フォント/角丸の集約）と、末尾 `<script>` の YouTubeデータ配列（`NEW_VIDEOS` / `OLD_VIDEOS` 等）。

---

## 4. 現在の作業状況

- **直近の変更（2026-07-05コミット `51b33d2`）**: サイト編集（`index.html`）・`firebase.json`・`firestore.rules`・`weekly_update.ps1`・`AGENTS.md` をまとめてコミット。ログファイルは gitignore に追加。
  - ⚠️ **このコミットはローカルのみ。GitHubへ push していない。**
- **移行状況**: 開発ツールを Claude Code → Codex へ移行中。本メモと `AGENTS.md` がその引き継ぎ資料。
- **未完了/次にやるべきこと**:
  - [ ] 上記コミットを GitHub に push するか判断する
  - [ ] 生成済みの GitHub Actions（自動デプロイ）を有効運用するか判断する
- **既知の注意/課題**:
  - `index.html` の editable 要素のキーは「出現順index」。要素を増減すると既存の保存テキストがズレ得る。
  - YouTube の uploads プレイリスト埋め込み（`videoseries?list=UU...`）はエラー153で不可 → **単体動画埋め込み方式**を使う。
  - サンドボックスのプレビューは外部フォント/YouTube CDN待ちで**全体スクショがタイムアウト**する（DOM検証で代替）。

---

## 5. 開発上の注意

- **触ってはいけない/慎重に扱うもの**:
  - `apikey.txt` … **絶対にコミット・外部送信しない**（過去に一度キー漏洩→ローテーション済み）。キー更新はこのファイルを書き換えるだけ。コードにベタ書き禁止。
  - `firestore.rules` … 書込権限（オーナー限定）を緩めない。変更時は必ずデプロイして反映。
  - `.firebase/` `.agents/` `_originals/` `skills-lock.json` … 補助/キャッシュ（gitignore対象、基本触らない）。
- **生成物/ビルド成果物**: 静的サイトなのでビルド成果物は無い。`weekly_update.log` は実行ログ（gitignore済）。デプロイ成果物は Firebase 側（`.firebase/` はローカルキャッシュ）。
- **コーディング規約/設計方針**（詳細は `AGENTS.md`）:
  1. **コンテンツの可視性をCSSアニメ任せにしない**（reduced-motionで真っ白になった前例）。デフォルトで見える＋アニメは装飾。
  2. **「0から伸びる」グラフは最終値で描画してからJSで0→最終値へ**。
  3. **CSSは"後勝ち"**。レスポンシブ調整は必ずファイル末尾ブロックで。
  4. **要素選択はfocusよりclick**。
  5. **編集前に必ず `index.html` を読み直す**（複数ツールを行き来しているため、前回の編集が変わっていることがある）。
- **テスト時の注意**: 自動テストは無い。確認はブラウザ手動＋コンソール。**編集機能はデプロイ済みドメイン＋オーナーGoogleログインでのみ動作**（localhost/file://は閲覧専用）。

---

## 6. 環境情報

- **環境変数（名前のみ・値は書かない）**:
  - `YOUTUBE_API_KEY` … 任意。未設定なら `apikey.txt` から読む（`update_youtube.py`用）。
  - ※ Firebase の Web設定（apiKey等）は公開前提で `index.html` にインライン（Web標準で公開可・安全はFirestoreルールで担保）。秘密の環境変数ではない。
- **必要な外部サービス**:
  - Firebase（Hosting / Firestore / Authentication＝Googleログイン）… プロジェクト `riku-hirata-hp`
  - YouTube Data API v3
  - GitHub（リポジトリ＋Actions）
- **ローカル実行の前提条件**:
  - Python 3（pip追加インストール不要・標準ライブラリのみ）
  - Node.js ＋ Firebase CLI（`firebase-tools`）… デプロイ用
  - ブラウザ（プレビュー確認用）
  - `update_youtube.py` を動かすなら `apikey.txt` を配置
  - デプロイするなら `firebase login`（オーナーのGoogleアカウント）済みであること
- **参考: 週次自動更新**: Windowsタスクスケジューラ「HP YouTube Weekly Update」が毎週月曜10:00に `weekly_update.ps1` を実行。**これはこのPCローカルの設定で、Claudeのクラウド定期実行（全停止済み）とは別物**。ツールを移行してもこのPC上では動き続ける。

---

## 7. Codexへの引き継ぎメッセージ（そのまま渡す用）

```
このフォルダ（C:\Users\Owner\Downloads\Mybrain\HP）は、平田陸空の自己紹介サイトのリポジトリです。
Claude Codeから開発を引き継ぎます。まず AGENTS.md と 移行メモ（Codex引き継ぎ）.md を読んでください。

要点:
- 単一ファイル index.html（HTML/CSS/JS全部インライン、ビルド/npm/テストなし）。
- 公開は Firebase Hosting（プロジェクト riku-hirata-hp）。デプロイは `firebase deploy --only hosting`。
- 編集CMSは Firestore + Googleログイン。編集機能はデプロイ済みドメインでのみ動作（localhostは閲覧専用）。
- YouTubeデータ更新は `python update_youtube.py`。APIキーは apikey.txt（絶対にコミットしない）。

守ること:
- 編集前に必ず index.html を読み直す。
- CSSは後勝ち＝レスポンシブ調整は末尾ブロックで。コンテンツの可視性をアニメ任せにしない。
- apikey.txt / firestore.rules の権限は触らない・緩めない。

現状: 直近の変更はローカルにコミット済み（未push）。作業スタイルは提案ベースで、
ユーザーはコマンドを覚えるのが苦手なので「○○しましょうか?」と具体的に提案してください。

まず上記2ファイルを読んで、理解した内容を要約して教えてください。
```
