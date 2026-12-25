# Veritabanı Sorgu Sistemi

🇹🇷 Türkçe | [🇬🇧 English](README_EN.md)

LLM tabanlı ajanlar kullanarak doğal dil ile veritabanı sorgulama sistemi. Kullanıcı Türkçe veya İngilizce bir soru sorar, sistem bunu SQL'e çevirip çalıştırır.

```mermaid
flowchart LR
    A[👤 Sorgu] --> B[📋 Planner] --> C[💻 Coder] --> D[⚡ Executor] --> E[✅ Verifier]
    E -->|Başarılı| F[📊 Sonuç]
    E -->|Tekrar| C
    D <--> G[(Database)]
```

## 🏗️ Mimari

| Ajan | Görev |
|------|-------|
| **Explorer** | Veritabanı şemasını keşfeder ve özetler |
| **Planner** | Kullanıcı isteğine göre sorgu planı oluşturur |
| **Coder** | Plana göre SQL sorgusu üretir |
| **Verifier** | Sonuçları değerlendirir, yetersizse tekrar dener |

## ⚙️ Kurulum

### 1. Gereksinimleri Yükle
```bash
pip install -r requirements.txt
```

### 2. API Anahtarını Ayarla

**Seçenek A: Ortam Değişkeni (Önerilen)**
```bash
# Windows PowerShell
$env:OPENROUTER_API_KEY = "your-api-key"

# Linux/Mac
export OPENROUTER_API_KEY="your-api-key"
```

**Seçenek B: Config Dosyası**
```bash
cp config.example.json config.json
# config.json içinde api_key alanını düzenleyin
```

### 3. Örnek Veritabanını Oluştur
```bash
python create_example_db.py
```

Kendi veritabanınızı kullanmak için `config.json` içinde `database` alanını değiştirin.

## 🚀 Çalıştırma

```bash
python main.py
```

Örnek sorular:
- "Hangi şehirde kaç müşteri var?"
- "En çok satan ürün hangisi?"

## 🔒 Güvenlik

LLM'in yazdığı SQL'e güvenilmez, her sorgu şu katmanlardan geçer:

- **Salt okunur bağlantı**: Veritabanı `mode=ro` ile açılır, silme ve değiştirme mümkün değildir
- **Gizli sütunlar**: `hidden_columns` listesindeki sütunlar şemada görünmez ve sorgulanamaz
- **Sınırlar**: Uzun süren sorgular durdurulur, dönen satır sayısı sınırlıdır
- **Veri gizliliği**: Satırlar LLM servisine gönderilmez (`share_rows_with_llm` ile açılabilir). Sorunuz, tablo ve sütun isimleri gönderilir
- **API anahtarı**: Ortam değişkeninden okunur, repoya dahil değildir

> `hidden_columns` yalnızca isme göre çalışır. Kendi veritabanınızdaki hassas sütunları listeye ekleyin.

## 📋 Model

Varsayılan `openrouter/free`, uygun bir ücretsiz modeli kendisi seçer. Belirli bir model için `config.json` içindeki `model` alanını, OpenAI uyumlu başka bir servis için `base_url` alanını değiştirin.

## 🧪 Testler

```bash
pip install pytest
python -m pytest
```

## 📄 Lisans

MIT