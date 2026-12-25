import json
import os

DEFAULTS = {
    "type": "sqlite",
    "database": "example.db",
    # Uygun olan ücretsiz bir modeli OpenRouter seçer, tek bir model kapanınca demo bozulmaz
    "model": "openrouter/free",
    "api_key": "",
    "base_url": "https://openrouter.ai/api/v1/chat/completions",
    # Bu isimdeki sütunlar şemada görünmez ve sorgulanamaz
    "hidden_columns": ["password", "password_hash", "sifre", "parola"],
    # False iken sorgu sonucundaki satırlar LLM servisine gönderilmez
    "share_rows_with_llm": False,
    "query_timeout_seconds": 5,
    "max_rows": 200,
}


def load_config(config_path="config.json"):
    """Varsayılanlar < config.json < OPENROUTER_API_KEY sırasıyla ayarları birleştirir."""
    config = dict(DEFAULTS)
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            config.update(json.load(f))
    config["api_key"] = os.getenv("OPENROUTER_API_KEY") or config["api_key"]
    return config
