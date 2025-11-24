# country_demo エンドポイントの処理フロー解説

このドキュメントでは、`/country-demo` エンドポイントが実行されるまでの処理の流れを、初心者にもわかりやすく解説します。

---

## 📋 全体像

```
リクエスト
  ↓
FastAPI (main.py)
  ↓
依存性注入 (Depends)
  ↓
環境変数読み込み (.env.local)
  ↓
YAMLファイル選択 (config_japan.yaml など)
  ↓
Pydanticモデルで型チェック
  ↓
レスポンス返却
```

---

## 🔄 詳細な処理フロー

### 1️⃣ **アプリケーション起動時**

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

- `uv run main.py` で実行すると、FastAPIアプリが起動
- ポート8000でリクエストを待ち受ける

---

### 2️⃣ **クライアントからのリクエスト**

```
GET http://127.0.0.1:8000/country-demo
```

ブラウザやcurlから上記URLにアクセスすると、`country_demo` 関数が呼ばれます。

---

### 3️⃣ **依存性注入（Depends）の実行**

```python
@app.get("/country-demo")
def country_demo(
    config: CountryConfig = Depends(get_country_config_dependency),
):
```

**ポイント**: 
- `Depends(get_country_config_dependency)` により、関数本体が実行される**前に**、`get_country_config_dependency()` が自動的に呼ばれる
- これを「依存性注入（Dependency Injection）」と呼ぶ

---

### 4️⃣ **設定の読み込み（キャッシュあり）**

#### 4-1. `get_country_config_dependency()` の実行

```python
@lru_cache
def get_country_config_dependency() -> CountryConfig:
    env_settings = get_country_env_settings()
    return get_country_config(env_settings)
```

**`@lru_cache` の役割**:
- 初回実行時のみ処理を行い、結果をメモリにキャッシュ
- 2回目以降のリクエストでは、キャッシュされた値を即座に返す
- アプリを再起動するとキャッシュはクリアされる

**処理内容**:
1. 環境変数から国名を取得
2. その国名に対応するYAML設定を読み込む

---

#### 4-2. `get_country_env_settings()` で環境変数を読み込む

```python
def get_country_env_settings() -> CountryEnvSettings:
    return CountryEnvSettings()
```

**`CountryEnvSettings` クラス**:

```python
class CountryEnvSettings(BaseSettings):
    country_name: Country = Country.JAPAN

    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        extra="ignore",
    )
```

**処理内容**:
1. `.env.local` ファイルを読み込む
2. `COUNTRY_NAME` という環境変数を探す
3. 見つかればその値を、なければデフォルト値 `japan` を使用
4. `extra="ignore"` により、他の環境変数（`DEMO_APP_NAME` など）は無視

**.env.local の例**:
```
COUNTRY_NAME=japan
```

---

#### 4-3. `get_country_config()` でYAML設定を取得

```python
def get_country_config(
    env_settings: CountryEnvSettings,
) -> CountryConfig:
    return _load_country_config(env_settings.country_name)
```

環境変数で取得した国名（例: `japan`）を使って、対応するYAMLファイルを読み込む。

---

#### 4-4. `_load_country_config()` でYAMLファイルを読み込む

```python
@lru_cache
def _load_country_config(country: Country) -> CountryConfig:
    yaml_path = Path(f"config_{country.value}.yaml")
    
    if not yaml_path.exists():
        raise FileNotFoundError(f"Config file not found: {yaml_path}")
    
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}
    return CountryConfig(**data)
```

**処理内容**:
1. 国名から YAML ファイルのパスを作成（例: `config_japan.yaml`）
2. ファイルが存在しなければエラー
3. YAMLファイルを読み込み、辞書型に変換
4. 辞書を `CountryConfig` モデルに変換（型チェック付き）

**YAMLファイルの例（config_japan.yaml）**:
```yaml
country: "Japan"
language: "Japanese"
currency: "JPY"
greeting: "こんにちは！日本へようこそ！"

locale:
  timezone: "Asia/Tokyo"
  date_format: "YYYY年MM月DD日"
  
contact:
  support_email: "support@example.jp"
  business_hours:
    start: "09:00"
    end: "18:00"

features:
  payment_methods:
    - "credit_card"
    - "convenience_store"
  beta_features:
    new_dashboard: true
    ai_chat: false
```

---

### 5️⃣ **Pydanticモデルでの型チェック**

```python
class CountryConfig(BaseModel):
    country: str
    language: str
    currency: str
    greeting: str
    locale: LocaleConfig
    contact: ContactInfo
    features: Features
```

**Pydanticの役割**:
- YAMLから読み込んだデータが正しい型かチェック
- 階層構造（`locale.timezone` など）も自動的に検証
- データに不備があれば、エラーを発生させる

---

### 6️⃣ **エンドポイント関数本体の実行**

```python
def country_demo(
    config: CountryConfig = Depends(get_country_config_dependency),
):
    env_settings = get_country_env_settings()
    return {
        "source": "country_yaml",
        "selected_country": env_settings.country_name.value,
        "country": config.country,
        "language": config.language,
        # ... 以下省略
    }
```

**処理内容**:
1. `config` には、依存性注入で取得した `CountryConfig` オブジェクトが入っている
2. 環境変数を再度取得して、選択された国名を確認
3. 辞書形式でレスポンスを作成
4. FastAPIが自動的にJSONに変換してクライアントに返す

---

## 🎯 キーポイント

### **依存性注入（Depends）とは？**

関数の引数に `Depends(関数)` を指定すると、FastAPIが自動的にその関数を実行してくれる仕組み。

**メリット**:
- コードの再利用性が高い
- テストしやすい
- 設定の読み込みロジックを関数から分離できる

---

### **キャッシュ（@lru_cache）の使いどころ**

- **使うべき場合**: 
  - 起動時に1度だけ読み込む設定ファイル
  - 変更されない環境変数
  
- **使わない方がいい場合**:
  - リクエストごとに変わる可能性のあるデータ
  - データベースからの最新情報

今回のデモでは、起動後に `.env.local` や YAML ファイルは変更されない想定なので、キャッシュを使用しています。

---

### **BaseSettings の `extra="ignore"`**

複数の設定クラスが同じ `.env.local` を共有する場合、`extra="ignore"` を指定しないと、他のクラスの環境変数を読み込んでエラーになります。

```python
# ❌ extra="ignore" がない場合
# DEMO_APP_NAME が CountryEnvSettings にないため、エラーになる

# ✅ extra="ignore" がある場合
# DEMO_APP_NAME は無視され、COUNTRY_NAME だけを読み込む
```

---

## 🔄 処理フローまとめ（シーケンス図風）

```
クライアント → FastAPI: GET /country-demo
FastAPI → get_country_config_dependency: Depends実行
get_country_config_dependency → get_country_env_settings: 環境変数取得
get_country_env_settings → .env.local: ファイル読み込み
.env.local → get_country_env_settings: COUNTRY_NAME=japan
get_country_env_settings → get_country_config_dependency: CountryEnvSettings
get_country_config_dependency → _load_country_config: YAML読み込み
_load_country_config → config_japan.yaml: ファイル読み込み
config_japan.yaml → _load_country_config: YAML辞書データ
_load_country_config → CountryConfig: Pydantic型チェック
CountryConfig → _load_country_config: 検証済みオブジェクト
_load_country_config → get_country_config_dependency: キャッシュに保存
get_country_config_dependency → country_demo: CountryConfig
country_demo → FastAPI: 辞書形式レスポンス
FastAPI → クライアント: JSONレスポンス
```

---

## 🛠️ 同じような実装をする際のステップ

### ステップ1: Enum で選択肢を定義

```python
class Country(str, Enum):
    AMERICA = "america"
    JAPAN = "japan"
    FRANCE = "france"
```

### ステップ2: 環境変数を読み込む設定クラスを作成

```python
class CountryEnvSettings(BaseSettings):
    country_name: Country = Country.JAPAN
    
    model_config = SettingsConfigDict(
        env_file=".env.local",
        extra="ignore",
    )
```

### ステップ3: YAMLの構造に対応するPydanticモデルを作成

```python
class CountryConfig(BaseModel):
    country: str
    language: str
    # ... 階層構造も含める
```

### ステップ4: YAML読み込み関数を作成（キャッシュ付き）

```python
@lru_cache
def _load_country_config(country: Country) -> CountryConfig:
    yaml_path = Path(f"config_{country.value}.yaml")
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    return CountryConfig(**data)
```

### ステップ5: 依存性注入用の関数を作成

```python
@lru_cache
def get_country_config_dependency() -> CountryConfig:
    env_settings = get_country_env_settings()
    return get_country_config(env_settings)
```

### ステップ6: エンドポイントで Depends を使用

```python
@app.get("/country-demo")
def country_demo(
    config: CountryConfig = Depends(get_country_config_dependency),
):
    return {"country": config.country}
```

---

## ✅ 動作確認方法

### 1. アプリ起動

```bash
uv run main.py
```

### 2. デフォルト設定で確認

```bash
curl http://127.0.0.1:8000/country-demo
```

### 3. 環境変数を変更して確認

`.env.local` を編集:
```
COUNTRY_NAME=america
```

アプリを再起動してアクセス:
```bash
uv run main.py
curl http://127.0.0.1:8000/country-demo
```

→ アメリカの設定が返ってくる

---

## 🤔 よくある質問

### Q1: なぜ環境変数とYAMLの両方を使うの？

**A**: 
- **環境変数**: どの設定を使うかの「選択」（例: 本番環境か開発環境か）
- **YAML**: 具体的な設定値の「詳細」（例: タイムゾーン、連絡先など）

この分離により、環境ごとに設定ファイルを切り替えやすくなります。

### Q2: `@lru_cache` は必須？

**A**: 必須ではありませんが、パフォーマンス向上のために推奨されます。毎リクエストでファイルを読み込むのは無駄なので、1度だけ読み込んでキャッシュします。

### Q3: YAMLファイルが見つからない場合はどうなる？

**A**: `FileNotFoundError` が発生し、FastAPIが500エラーを返します。開発時は起動時にエラーが出るので、すぐに気づけます。

### Q4: 本番環境で設定を変更したい場合は？

**A**: 
1. `.env.local` または YAML ファイルを編集
2. アプリを再起動（キャッシュがクリアされる）
3. 新しい設定が反映される

---

## 📚 参考資料

- [FastAPI 依存性注入ドキュメント](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [Pydantic Settings ドキュメント](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Python functools.lru_cache](https://docs.python.org/ja/3/library/functools.html#functools.lru_cache)

---

