# DataChat Design System

Bu doküman, **DataChat** projesinin belirlenen nihai tasarım dilini, renk paletini, görsel tarzını ve arayüz kurallarını tanımlar. Tasarım, koyu uzay estetiği (Cosmic Aurora) ve modern yapay zeka arayüzlerinin akıcı çizgilerinden esinlenmiştir.

---

## 🌌 Ana Görsel Referans (UI Moodboard)

Aşağıdaki görsel, DataChat'in belirlenen nihai kullanıcı arayüzü (UI) temasını, renk geçişlerini ve tipografik yapısını temsil etmektedir:

![Nihai UI Teması](assets/ui_mockup.png)

---

## 🎨 Tasarım Sistemi & Stil Kuralları

### 1. Renk Paleti (Color Palette)

Arayüz, yüksek kontrastlı bir karanlık mod (Dark Mode) üzerine inşa edilmiştir. Arka planın derinliği, alt kısımda ve etkileşimli alanlarda parlayan yumuşak kozmik gradyanlarla dengelenir.

*   **Arka Plan (Background):** `#020617` (Koyu Gece Laciverti) veya `#000000` (Saf Siyah).
*   **Grid Deseni (Dot Grid):** Arka planda 24px aralıklarla yer alan çok ince beyaz noktalar:
    ```css
    background-image: radial-gradient(rgba(255, 255, 255, 0.06) 1px, transparent 1px);
    background-size: 24px 24px;
    ```
*   **Nebula Gradyanı (Aurora Glow):** Akışkan ve hareketli hissettiren renk geçişleri:
    *   *Kozmik Mor:* `#8B5CF6` (HSL: `258°, 90%, 66%`)
    *   *Nebula Pembesi:* `#EC4899` (HSL: `330°, 81%, 60%`)
    *   *Elektrik Teal/Camgöbeği:* `#14B8A6` (HSL: `172°, 66%, 50%`)
*   **Bileşen Arka Planları (Glassmorphism Surfaces):**
    ```css
    background: rgba(15, 23, 42, 0.45);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    ```
*   **Metin Renkleri:**
    *   *Birincil Metin:* `#F8FAFC` (Saf Beyaz/Slate-50)
    *   *İkincil/Muted Metin:* `#94A3B8` (Slate-400)
    *   *Vurgulu Lavanta:* `#C084FC` (Purple-400)

---

### 2. Tipografi (Typography)

*   **Başlıklar (Headings):** **Plus Jakarta Sans** veya **Outfit** (Geometrik, modern ve geniş harf yapısı).
*   **Gövde Metinleri (Body Text):** **Inter** veya **Geist Sans** (Maksimum okunabilirlik, temiz çizgiler).
*   **SQL ve Kod Blokları:** **JetBrains Mono** veya **Fira Code** (Okunabilir monospace, SQL kodları için özel renklendirme).

---

### 3. Arayüz Bileşenleri (UI Components)

*   **Giriş Alanı (Chat Input Bar):** 
    Ekranın alt-orta kısmında yüzen (floating), kenarları yumuşatılmış (rounded-2xl) yarı saydam bir glassmorphic kart. Altındaki aurora ışığıyla parlayarak odağı üzerine çeker.
*   **Düşünme Aşaması (Thinking Logs):** 
    Yapay zekanın SQL oluştururken geçirdiği adımları (`<|channel>thought` logları) gösteren, sol taraftan yavaşça akan soluk mor/lavanta renkte ince terminal benzeri satırlar.
*   **Veri Görselleştirme (Data Visualization):** 
    Sorgu sonuçlarından dönen tablolar ve grafikler (Recharts/Chart.js), cam kartlar içerisinde neon mor ve teal renk geçişlerine sahip çizgi, bar veya alan grafikleri olarak çizilecektir.

---

## 🛡️ UI/UX Prensipleri

1.  **Sıfır Emojili İkonografi:** Arayüzde emoji kullanılmayacak; onun yerine **Lucide React** veya özel SVG ikonları kullanılacaktır.
2.  **Kararlı Hover Durumları:** Butonlar ve kartlar üzerine gelindiğinde (hover) düzen kaymasına (layout shift) neden olmayacak şekilde sadece hafif arka plan aydınlanması (`transition-all duration-300`) veya ince sınır parlaması uygulayacaktır.
3.  **İnteraktif Geri Bildirim:** Tüm tıklanabilir elementlerde `cursor: pointer` kullanılacak ve etkileşim anında mikro animasyonlar (örneğin butonun hafifçe içeri basılması) ile kullanıcıya hissettirilecektir.

---

## 🚀 Nihai Logo Tasarımı: The Query Cylinder

DataChat için belirlenen resmi logo **The Query Cylinder (Veritabanı ve Sohbet)** konseptidir. 

### 💡 Konsept Özellikleri:
*   **İkon Tasarımı:** Minimalist bir 3D veritabanı silindiri (DB Cylinder) formunda başlar, silindirin katmanlarından biri akıcı bir şekilde dışarı kıvrılarak bir konuşma balonuna (speech bubble) dönüşür.
*   **Anlamı:** Veritabanındaki ilişkisel verilerin (SQL) yapay zeka aracılığıyla doğrudan konuşabilir ve analiz edilebilir hale gelmesini simgeler.
*   **Renkler:** Mor, pembe ve camgöbeği (teal) renk geçişleriyle parlayan yüksek enerjili degrade dolgu.

---

## 📂 Üretilen Logo Varlıkları (Logo Assets)

Projenin frontend tarafında (Next.js) ihtiyaç duyulacak tüm standart logo boyutları şeffaf arka planlı (RGBA) olarak üretilmiş ve [logos](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos) klasörü altına kaydedilmiştir:

| Dosya Adı | Boyut | Kullanım Alanı | Format |
| :--- | :--- | :--- | :--- |
| [logo_master.png](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_master.png) | 512x512 | Yüksek çözünürlüklü ana logo | PNG (Transparent) |
| [logo_192.png](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_192.png) | 192x192 | PWA Web App Manifest / Android İkonu | PNG (Transparent) |
| [logo_180.png](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_180.png) | 180x180 | iOS Apple Touch Icon | PNG (Transparent) |
| [logo_32.png](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_32.png) | 32x32 | Standart Tarayıcı Favicon (PNG) | PNG (Transparent) |
| [logo_16.png](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_16.png) | 16x16 | Küçük Tarayıcı Favicon (PNG) | PNG (Transparent) |
| [favicon.ico](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/favicon.ico) | 16x16 & 32x32 | Klasik Tarayıcı Favicon | ICO (Multi-resolution) |

### Resmi Logo Görseli:
Below is the transparent official high-resolution logo preview:

![DataChat Official Logo](file:///c:/Users/kubicix/Desktop/scorpii/Scorpii%20Nebula/logos/logo_master.png)

