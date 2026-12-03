# 🥷 Django Ninja Skills

> Django を使用して、高性能でタイプセーフ、かつ非同期優先の API を構築するためのエキスパートレベルのパターン。

[![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Django Version](https://img.shields.io/badge/django-4.2+-092e20.svg)](https://www.djangoproject.com/)
[![Framework](https://img.shields.io/badge/framework-Django--Ninja-ff69b4.svg)](https://django-ninja.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](/LICENSE)

このプロジェクトは、Python 3.10+ のタイプヒントと Pydantic を使用して RESTful API を開発するための包括的なガイドです。[Django Ninja](https://django-ninja.dev/) の 3 つの柱である「非同期並行処理」、「自動ドキュメント化」、「厳格なタイプセーフ」の習得に焦点を当てています。

サンプルは Django Ninja 1.8 と Pydantic 2 を対象にしています。[スキルの説明](SKILL.md)と[バージョンおよびアップグレード情報](references/version-upgrades.md)も参照してください。

## 🚀 コアコンピテンシー

1. 高度なデータ処理
* 精密なパース: タイプヒントを使用して Path, Query, Header, Cookie パラメータを処理。
* 複雑なペイロード: Pydantic Schemas を使用して堅牢なリクエストボディを定義。
* インジェクションの習熟: フォームデータ、マルチパートリクエスト、ファイルアップロードをシームレスに処理。

2. レスポンスの最適化
* 効率的なシリアライゼーション: ModelSchema を使用して、Django モデルへの直接的で高性能なマッピングを実現。
* きめ細やかな制御: HTTP ステータスコードごとに特定のレスポンスモデルを定義。
* 内蔵ユーティリティ: ネイティブのページネーション (Pagination) とカスタムレスポンスレンダラー (Response Renderers) を活用。

3. スケーラブルなアーキテクチャ
* モジュール式ルーティング: Router クラスを使用してビジネスドメインを切り離し。
* 依存性の注入: 認証とデータ注入のための再利用可能なロジックを実装。

## 💡 ベストプラクティス

| カテゴリ | 標準操作手順 (SOP) | 
|---	|---	|
| 設計 | スキーマ優先: データ交換には常に Pydantic Schemas を定義する。|
| 並行処理 | 依存先が非同期処理に対応している場合は非同期ビューを使い、レスポンスで参照する関連データを事前に取得する。|
| エラー | API のエラー形式を維持し、独自のステータスコードは `response=` に宣言する。|
| セキュリティ | 注入による保護: ```Router``` または ```NinjaAPI``` の ```auth``` パラメータを介して認証を強制する。 |
| クリーンコード | 命名規則: スキーマクラスに ```In``` または ```Out``` サフィックスを付ける (例: ```UserIn```, ```UserOut```)。 |
| 構造 | シンビュー: ロジックは API ハンドラーではなく、専用の ```services.py``` レイヤーに保持する。| 

## 📚 実装リファレンス

貢献またはコード生成を行う際は、以下のローカルモジュールで確立されたパターンに従ってください：

* 📂 [Schemas](snippets/schemas.py): ModelSchema の定義とフィールド命名の標準。
* 📂 [Async CRUD](snippets/crud_async.py): async def とモダンな Django ORM コールのパターン。
* 📂 [Authentication](snippets/auth.py): APIKey, JWT, および依存ベースのセキュリティ実装。
* 📂 [JWT 認証 (Ninja-JWT)](snippets/ninja_jwt.py): 高度な JWT 実装パターン。
* 📂 [CSRF 保護](snippets/csrf.py)では、セッション認証と CSRF トークンの取得方法を扱います。
* 📂 [ページネーション](snippets/pagination.py)と[レート制限](snippets/throttles.py)では、一覧エンドポイントとリクエスト数の制限を扱います。
* 📂 [エンドポイントの例](snippets/comparison.py)では、レスポンスの仕様、同期・非同期ビュー、所有者に限定したアクセスを扱います。
* 📂 [プロジェクトへの組み込み](references/project-integration.md)では、URLconf、ルーターの登録、URL 名、API のバージョン管理を扱います。
* 📂 [ファイルアップロード](snippets/uploads.py)、[エラーレスポンス](references/error-contracts.md)、[テスト](references/testing.md)では、multipart リクエスト、例外処理、HTTP と OpenAPI の検証を扱います。

---
