# Bedrock Chat App

Amazon Bedrock を使用したモダンな Web ベースのチャットアプリケーション

## 機能

- Amazon Bedrock (Claude モデル) を使用したAI会話
- React ベースのモダンな Web UI
- FastAPI による高速な API レスポンス
- 人間とAIのメッセージを視覚的に区別
- 会話履歴の保持とコンテキストを維持した対話
- セッション毎の会話管理
- 自動生成されたAPI仕様書 (Swagger UI)

## 技術スタック

- **フロントエンド**: React 18, Vite, Vanilla CSS
- **バックエンド**: FastAPI, Pydantic
- **AI モデル**: Amazon Bedrock (Claude Sonnet 4.5)
- **データベース**: PostgreSQL (将来の永続化用)
- **デプロイ**: Docker Compose (3コンテナ構成)

## 必要要件

- Docker & Docker Compose
- AWS アカウント
- Bedrock へのアクセス権限
- AWS 認証情報 (Access Key ID と Secret Access Key)
- Node.js 18+ (ローカル開発時)
- Python 3.10+ (ローカル開発時)

## アーキテクチャ

```
┌─────────────────────────────────┐
│  Frontend Container (Port 80)   │
│  - React SPA                    │
│  - Python HTTP Server (aiohttp) │
│  - Reverse Proxy                │
└─────────────────────────────────┘
         ↓ /api/*, /docs
┌─────────────────────────────────┐
│  Backend Container (Port 5000)  │
│  - FastAPI                      │
│  - Bedrock Integration          │
│  - Auto API Documentation       │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│  PostgreSQL (Port 5432)         │
│  - 将来の永続化用               │
└─────────────────────────────────┘
```

## クイックスタート (Docker)

### 1. 環境変数の設定

`backend/.env` ファイルを作成:

```bash
cd backend
cp .env.example .env
```

`.env` を編集してAWS認証情報を設定:

```
AWS_REGION=ap-northeast-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
BEDROCK_MODEL_ID=jp.anthropic.claude-sonnet-4-5-20250929-v1:0
```

### 2. React フロントエンドをビルド

```bash
cd frontend
npm install
npm run build
```

### 3. Docker Compose で起動

```bash
cd ..  # プロジェクトルートに戻る
docker compose up -d --build
```

### 4. アクセス

- **Web アプリ**: http://localhost
- **API 仕様書**: http://localhost/docs
- **OpenAPI JSON**: http://localhost/openapi.json

### 5. 停止

```bash
docker compose down
```

---

## ローカル開発

### バックエンド開発 (FastAPI)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# .env ファイルを設定 (上記参照)
cp .env.example .env

# 開発サーバー起動 (ホットリロード有効)
uvicorn app:app --reload --host 0.0.0.0 --port 5000
```

アクセス:
- API: http://localhost:5000/api/chat
- ドキュメント: http://localhost:5000/docs

### フロントエンド開発 (React)

```bash
cd frontend
npm install

# 開発サーバー起動
npm run dev
```

アクセス: http://localhost:5173

**注意**: 開発環境では Vite のプロキシ設定により、`/api/*` リクエストが `localhost:5000` に転送されます。

## 使用方法

1. ブラウザで `http://localhost` を開く
2. テキスト入力欄にメッセージを入力
3. 「送信」ボタンをクリック、または Enter キーを押す
4. AI からの回答を待つ
5. 会話履歴は自動的に保持される（セッション単位）
6. 「履歴をクリア」ボタンで会話をリセット可能
7. `/docs` で API 仕様書を確認可能

## API エンドポイント

FastAPI による自動生成ドキュメント: **http://localhost/docs**

### 主要エンドポイント

#### POST `/api/chat`
チャットメッセージを送信

**リクエスト:**
```json
{
  "message": "ユーザーの質問",
  "session_id": "セッションID (オプション)"
}
```

**レスポンス:**
```json
{
  "response": "AI の回答",
  "session_id": "セッションID"
}
```

#### GET `/api/history/{session_id}`
会話履歴を取得

**レスポンス:**
```json
{
  "history": [
    {
      "role": "user",
      "content": "質問",
      "timestamp": "2025-11-17T10:00:00"
    }
  ]
}
```

#### DELETE `/api/clear/{session_id}`
会話履歴をクリア

**レスポンス:**
```json
{
  "message": "History cleared successfully"
}
```

#### GET `/health`
ヘルスチェック

**レスポンス:**
```json
{
  "status": "healthy"
}
```

## トラブルシューティング

### Docker ビルドエラー

**問題:** `COPY dist /` で失敗する

**解決策:**
```bash
cd frontend
npm run build  # distディレクトリを作成
cd ..
docker compose up -d --build
```

### ポート競合

**問題:** "port already in use" エラー

**解決策:**
```bash
docker compose down
# ポート80または5000を使用しているプロセスを確認
sudo lsof -i :80
sudo lsof -i :5000
```

### Bedrock API エラー

**問題:** `AccessDeniedException` が発生する

**解決策:**
- AWS アカウントで Bedrock へのアクセス権限を確認
- IAM ユーザーに `bedrock:InvokeModel` 権限を付与
- 使用リージョンで Bedrock が利用可能か確認
- `.env` ファイルが正しく設定されているか確認

### プロキシエラー (502 Bad Gateway)

**問題:** フロントエンドからバックエンドにアクセスできない

**解決策:**
```bash
# バックエンドコンテナの状態確認
docker compose ps
docker compose logs backend

# コンテナ再起動
docker compose restart
```

### Netskope 証明書エラー

**問題:** Docker ビルド時に SSL エラー

**解決策:**
- `netskope.crt` が各ディレクトリ（backend/, frontend/, postgres/）に存在するか確認
- Dockerfile で証明書が pip install の前にコピーされているか確認

## 今後の改善案

- [ ] PostgreSQL による永続的な会話履歴保存
- [ ] ユーザー認証機能 (JWT)
- [ ] ストリーミングレスポンス対応 (SSE)
- [ ] マークダウンレンダリング (React-Markdown)
- [ ] 会話履歴のエクスポート機能 (JSON/CSV)
- [ ] 複数セッション管理UI
- [x] Docker 対応
- [x] FastAPI 移行
- [x] React フロントエンド
- [x] 3コンテナアーキテクチャ

## ライセンス

MIT License

## 作成者

Created with Claude Code
