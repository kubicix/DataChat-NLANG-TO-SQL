# Setup Requirements — DataChat

Bu dosya, `IMPLEMENTATION_PLAN.md`'i uygulamaya başlamadan önce senden gereken
her şeyi listeler. Kod yazmaya **bunları beklemeden** başlayabilirim; uçtan uca
test için aşağıdakiler lazım.

İşaretle: `[ ]` bekliyor · `[x]` verildi.

---

## 1. SQLite Test DB (Chinook) — ZORUNLU

Prod hedefi MySQL ama **şimdilik SQLite + Chinook** ile çalışıyoruz (DB adapter pattern
sayesinde sonra MySQL adapter eklenince kod değişmeden geçer).

- [x] `chinook.db` indirildi → `backend/chinook.db` (11 tablo doğrulandı).
  Kaynak (endüstri standardı): https://www.sqlitetutorial.net/sqlite-sample-database/
  ```bash
  # WSL'den hızlı indirme alternatifi:
  cd backend
  curl -L -o chinook.zip https://www.sqlitetutorial.net/wp-content/uploads/2018/03/chinook.zip
  unzip chinook.zip          # -> chinook.db
  rm chinook.zip
  ```
- [ ] Doğrula (11 tablo görünmeli: albums, artists, customers, employees, invoices, ...):
  ```bash
  sqlite3 backend/chinook.db ".tables"
  ```
- [ ] `.env` (örnek aşağıda) — `DATABASE_URL` Chinook'a baksın.

```dotenv
PROJECT_NAME="DataChat"
ENVIRONMENT="development"
DATABASE_URL="sqlite+aiosqlite:///./chinook.db"

LLM_PROVIDER="ollama"          # offline test icin: stub
OLLAMA_MODEL="gemma4:12b"
# OLLAMA_BASE_URL bos birakirsan WSL gateway'den otomatik cozulur.
# Backend'i Windows'ta calistirirsan: http://localhost:11434
OLLAMA_BASE_URL=""

AGENT_MAX_CORRECTIONS=2
QUERY_ROW_LIMIT=500
CORS_ORIGINS="http://localhost:3000"
```

> Not: Read-only güvenlik koddan gelecek (SQLite `PRAGMA query_only=ON` + sqlglot guardrail).
> Chinook atılabilir test DB; yine de kod onu prod gibi salt-okunur kullanır.

---

## 2. Ollama + Model — ✅ TAMAM (sende hazır)

- [x] Ollama Windows'a kuruldu.
- [x] `gemma4:12b` indirildi + test edildi + yüklü.

**Çalışma modeli: backend Windows'ta koşar → `localhost:11434`, dışa expose YOK.**
WSL→Windows bind (0.0.0.0 + firewall) denendi, güvenlik açığı yarattığı için **geri alındı**.
Ollama `127.0.0.1`'de kalır.

- [x] Geri alma (Windows PowerShell, admin):
  ```powershell
  Remove-NetFirewallRule -DisplayName "Ollama WSL"
  [Environment]::SetEnvironmentVariable("OLLAMA_HOST", $null, "User")
  # sonra Ollama tray app: Quit + tekrar ac
  ```
- Backend'i Windows'ta çalıştırınca `.env`: `OLLAMA_BASE_URL="http://localhost:11434"`.

> Kod WSL'den yazılır (dosyalar `C:\...` üzerinde). Stub testleri (SQLite + fake LLM) WSL'den
> koşar, Ollama gerekmez. Gerçek Gemma testi Windows'ta `uvicorn` ile.

---

## 3. WSL Geliştirme Ortamı — ✅ TAMAM

- [x] Python: WSL 3.12 · Windows 3.13 (ikisi de 3.11+ ✓).
- [x] `uv` her iki tarafta mevcut (WSL 0.11.8 · Windows 0.11.7) → **paket yöneticisi: uv**.
- [x] `sqlite3` CLI WSL'de yok → doğrulama Python `sqlite3` modülüyle yapıldı, sorun değil.
- [ ] (Frontend Phase 7 — şimdilik gerekmez) `node --version` (20+).

**Venv stratejisi (cross-platform):** `.venv` paylaşılamaz (Linux≠Windows binary).
- WSL (stub testler, ben): venv WSL home'da → `uv venv ~/.venvs/datachat && uv sync`.
- Windows (gerçek Ollama run, sen): `cd backend; uv venv; uv sync` → `.\.venv`.
- `.gitignore`'da `.venv*` ignore edilir.

---

## 4. Domain / Ürün Bağlamı — ✅ DEFAULT belirlendi (sonra değiştirilebilir)

- [x] **Dil:** kullanıcı **Türkçe** sorar, özet/cevap **Türkçe**. (Tüm sohbet TR akışında geçti.)
      SQL kolon/tablo adları İngilizce kalır (Chinook şeması İngilizce).
- [x] **Çıktı:** adaptif — özet HER ZAMAN; satır dönüyorsa tablo; sayısal/zaman serisi uygunsa grafik.
- [x] **Few-shot seed soruları** (Chinook, prompt + testlerde kullanılacak):
  1. "En çok gelir getiren 10 müşteriyi göster."
  2. "Ülkelere göre toplam satış tutarı nedir?"
  3. "2013 yılında aylık fatura cirosu trendi?"
  4. "En çok satılan 5 müzik türü (genre) hangileri?"
  5. "Hangi çalışan (employee) en yüksek toplam satışa sahip?"

> Bunlar default; gerçek kullanıcı sorularını verirsen few-shot'ı onlarla güncellerim.

---

## Özet — Minimum başlangıç paketi

Uçtan uca test için lazım olanlar:
1. `chinook.db` → `backend/` içine (madde 1).
2. (WSL'de koşacaksa) WSL'den `curl .../api/tags` çıktısı.

Ollama + model zaten hazır. `chinook.db` gelince stub + gerçek Gemma ile tam pipeline'ı
çalıştırıp doğrularım. Gelene kadar kod + stub testleri ilerletebilirim.
