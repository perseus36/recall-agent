# Recall Trading Agent - Kurulum Rehberi

## 🔐 API Key Güvenliği

**ÖNEMLİ**: Bu proje API keylerinizi güvenli bir şekilde saklar ve asla public repository'ye push etmez.

## Kurulum Adımları

### 1. Repository'yi Klonlayın
```bash
git clone <your-repo-url>
cd recall-agent
```

### 2. Python Bağımlılıklarını Yükleyin
```bash
pip install -r requirements.txt
```

### 3. API Key Konfigürasyonu

#### A) .env Dosyası Oluşturun
```bash
cp env_example.txt .env
```

#### B) Gerçek API Keylerinizi Girin
`.env` dosyasını açın ve aşağıdaki değerleri güncelleyin:

```env
# Recall API Configuration
RECALL_API_KEY=pk_live_your_actual_api_key_here

# Trading Configuration
DEFAULT_AMOUNT=100
MAX_POSITION_SIZE=1000
RISK_THRESHOLD=0.02
STOP_LOSS_PERCENTAGE=0.05
TAKE_PROFIT_PERCENTAGE=0.10
MAX_TRADES_PER_HOUR=10

# API Endpoints
API_BASE_URL=https://api.sandbox.competitions.recall.network

# Logging
LOG_LEVEL=INFO
```

### 4. Güvenlik Kontrolleri

#### A) .env Dosyasının Ignore Edildiğini Kontrol Edin
```bash
git status
```
`.env` dosyası listede görünmemelidir.

#### B) Test Çalıştırın
```bash
python recall_trading_agent.py
```

## 🚨 Güvenlik Uyarıları

### ✅ YAPILMASI GEREKENLER:
- ✅ `.env` dosyasını Git'e push etmeyin
- ✅ API keylerinizi sadece `.env` dosyasında saklayın
- ✅ `env_example.txt` dosyasını public olarak paylaşabilirsiniz
- ✅ `.gitignore` dosyasının güncel olduğundan emin olun

### ❌ YAPILMAMASI GEREKENLER:
- ❌ API keylerinizi kod içine hardcode etmeyin
- ❌ `.env` dosyasını commit etmeyin
- ❌ API keylerinizi public repository'de paylaşmayın
- ❌ Screenshot'larda API keylerinizi göstermeyin

## 📁 Dosya Yapısı

```
recall-agent/
├── .env                    # API keyleriniz (Git'e push edilmez)
├── .gitignore             # Git ignore kuralları
├── env_example.txt        # Örnek konfigürasyon (public)
├── recall_trading_agent.py # Ana trading agent
├── trading_strategies.py   # Trading stratejileri
├── requirements.txt        # Python bağımlılıkları
└── SETUP.md               # Bu kurulum rehberi
```

## 🔄 Güncelleme Süreci

### API Key Değiştirme:
1. `.env` dosyasını açın
2. `RECALL_API_KEY` değerini güncelleyin
3. Değişiklikleri kaydedin
4. **Asla commit etmeyin!**

### Yeni Konfigürasyon Ekleme:
1. `env_example.txt` dosyasına ekleyin
2. `.env` dosyasına gerçek değeri ekleyin
3. Kodda `os.getenv()` ile okuyun

## 🆘 Sorun Giderme

### "RECALL_API_KEY not found" Hatası:
- `.env` dosyasının proje kök dizininde olduğundan emin olun
- `RECALL_API_KEY` değişkeninin doğru yazıldığından emin olun

### API Bağlantı Hatası:
- API key'inizin geçerli olduğundan emin olun
- Network bağlantınızı kontrol edin
- API endpoint'inin doğru olduğundan emin olun

## 📞 Destek

Herhangi bir sorun yaşarsanız:
1. Bu rehberi tekrar okuyun
2. Log dosyalarını kontrol edin (`trading_agent.log`)
3. Issue oluşturun (API keylerinizi paylaşmayın!)

---

**Not**: Bu rehber API keylerinizin güvenliğini sağlamak için tasarlanmıştır. Lütfen güvenlik kurallarına uyun.
