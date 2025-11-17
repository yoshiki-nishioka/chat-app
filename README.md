# Bedrock Chat App

Amazon Bedrock を使用したシンプルな Web ベースのチャットアプリケーション

## 機能

- Amazon Bedrock (Claude モデル) を使用したAI会話
- Web UI でのリアルタイムチャット
- 人間とAIのメッセージを視覚的に区別
- 会話履歴の保持とコンテキストを維持した対話
- セッション毎の会話管理

## 必要要件

- Python 3.8+
- AWS アカウント
- Bedrock へのアクセス権限
- AWS 認証情報 (Access Key ID と Secret Access Key)

## ディレクトリ構造

```
chat-app/
├── backend/
│   ├── app.py              # Flask アプリケーション
│   ├── bedrock_client.py   # Bedrock API クライアント
│   ├── requirements.txt    # Python 依存関係
│   └── .env.example        # 環境変数テンプレート
├── frontend/
│   ├── index.html          # メイン HTML ファイル
│   ├── styles.css          # スタイルシート
│   └── script.js           # JavaScript ロジック
└── README.md               # このファイル
```

## セットアップ手順

### 方法1: Docker Compose を使用（推奨）

#### 必要要件
- Docker
- Docker Compose
- AWS 認証情報

#### 手順

1. **環境変数の設定**

`.env` ファイルがすでに存在する場合はそのまま使用できます。存在しない場合は作成してください:

```bash
cd chat-app/backend
cp .env.example .env
```

`.env` ファイルを編集して AWS 認証情報を設定:

```
AWS_REGION=ap-northeast-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
BEDROCK_MODEL_ID=jp.anthropic.claude-sonnet-4-5-20250929-v1:0
```

2. **Docker Compose でアプリケーションを起動**

```bash
cd chat-app
docker-compose up -d
```

3. **アクセス**

ブラウザで以下にアクセス:
```
http://localhost:5000
```

4. **停止**

```bash
docker-compose down
```

#### Docker Compose の構成

- **バックエンド (Flask)**: ポート 5000
  - フロントエンド静的ファイル (HTML/CSS/JS) の配信
  - API エンドポイントの処理
- **PostgreSQL**: ポート 5432 (将来の会話履歴永続化用)
- Flask が単一コンテナで静的ファイル配信とAPIの両方を担当

---

### 方法2: ローカル環境で直接実行

#### 必要要件
- Python 3.8+
- pip

#### 手順

### 1. リポジトリのクローン

```bash
cd chat-app
```

### 2. バックエンドのセットアップ

```bash
cd backend

# 仮想環境の作成 (推奨)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係のインストール
pip install -r requirements.txt
```

### 3. 環境変数の設定

`.env.example` をコピーして `.env` ファイルを作成:

```bash
cp .env.example .env
```

`.env` ファイルを編集して AWS 認証情報を設定:

```
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

### 4. Bedrock へのアクセス権限の確認

AWS コンソールで以下を確認:
1. Bedrock サービスへのアクセス権限があること
2. 使用するモデル (Claude 3 Sonnet) が有効化されていること

### 5. アプリケーションの起動

バックエンドサーバーを起動:

```bash
python app.py
```

サーバーが起動したら、ブラウザで以下にアクセス:

```
http://localhost:5000
```

## 使用方法

1. ブラウザで `http://localhost:5000` を開く
2. テキスト入力欄にメッセージを入力
3. 「送信」ボタンをクリック、または Enter キーを押す
4. AI からの回答を待つ
5. 会話履歴は自動的に保持される
6. 「履歴をクリア」ボタンで会話をリセット可能

## API エンドポイント

### POST /api/chat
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

### GET /api/history/{session_id}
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

### DELETE /api/clear/{session_id}
会話履歴をクリア

**レスポンス:**
```json
{
  "message": "History cleared successfully"
}
```

## トラブルシューティング

### Bedrock API エラー

**問題:** `AccessDeniedException` が発生する

**解決策:**
- AWS アカウントで Bedrock へのアクセス権限を確認
- IAM ユーザーに `bedrock:InvokeModel` 権限を付与
- 使用リージョンで Bedrock が利用可能か確認

### CORS エラー

**問題:** ブラウザのコンソールに CORS エラーが表示される

**解決策:**
- バックエンドが正しく起動しているか確認
- `flask-cors` がインストールされているか確認

### モデルが見つからない

**問題:** `ModelNotFoundException` が発生する

**解決策:**
- AWS コンソールで Claude モデルを有効化
- `.env` ファイルの `BEDROCK_MODEL_ID` が正しいか確認

## 技術スタック

- **バックエンド:** Flask, boto3
- **フロントエンド:** HTML, CSS, JavaScript (Vanilla)
- **AI モデル:** Amazon Bedrock (Claude 3 Sonnet)
- **会話管理:** メモリ内セッション

## 今後の改善案

- [ ] データベースによる永続的な会話履歴保存
- [ ] ユーザー認証機能
- [ ] ストリーミングレスポンス対応
- [ ] マークダウンレンダリング
- [ ] 会話履歴のエクスポート機能
- [x] Docker 対応

## ライセンス

MIT License

## 作成者

Created with Claude Code
