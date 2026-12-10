# 🧠 Metin2 TR — `metin2client.exe` Bellek Dökümü (RAM Dump)

**GameForge TR Metin2 oyun istemcisinin çalışma anı bellek görüntüsü — herkese açık, SHA-256 ile doğrulanabilir ve güncel (10.12.2026).**

[![Dump tarihi](https://img.shields.io/badge/dump-10.12.2026-0b7286)](dump/metin2client.exe.unpacked.bin)
[![Build](https://img.shields.io/badge/build-metin2client.exe%406b120e7c-3b82f6)](dump/metin2client.exe.unpacked.manifest.json)
[![SHA-256](https://img.shields.io/badge/sha256-do%C4%9Fruland%C4%B1-7d1b2e)](SHA256SUMS.txt)
[![Boyut](https://img.shields.io/badge/boyut-74.0%20MiB-005cc5)](dump/metin2client.exe.unpacked.bin)
[![Lisans](https://img.shields.io/badge/tools-MIT-lightgrey)](LICENSE)

> [!IMPORTANT]
> **Veriler günceldir.** Bu depodaki döküm, istemcinin **10 Aralık 2026** tarihinde çalışma anında alınmış, **VMProtect katmanı bellekte açılmış (unpacked) halde** yakalanmış bellek görüntüsüdür.
>
> - Build etiketi: `metin2client.exe@6b120e7c` · PE zaman damgası **04.12.2026 00:51:08 UTC** (MSVC 14.28)
> - Döküm, bu build'den **6 gün sonra** alınmıştır → istemcinin güncel sürümünü kapsar
> - **Okunamayan bayt sayısı: 0** (döküm kusursuz yakalanmıştır)
> - SHA-256 değeri `SHA256SUMS.txt` dosyasından bağımsız olarak doğrulanabilir

---

## 📦 Depo içeriği

| Dosya | Boyut | Açıklama |
|---|---:|---|
| `dump/metin2client.exe.unpacked.bin` | 77.639.680 B (74,0 MiB) | **Düz bellek görüntüsü** — dosya ofseti == RVA |
| `dump/metin2client.exe.unpacked.manifest.json` | 12.047 B | Bölüm haritası, build etiketi, SHA-256 |
| `tools/dump_inspect.py` | ~9 KB | Bağımlılıksız Python 3 inceleme aracı |
| `SHA256SUMS.txt` | 102 B | Doğrulama listesi |
| `README.md` / `README.en.md` | — | Türkçe (kapsamlı) / İngilizce özet |
| `LICENSE` | — | Araçlar için MIT + ham veri uyarısı |

> [!NOTE]
> 74 MiB'lık dosya GitHub'da "large file" uyarısı üretebilir; **indirme sorunsuz çalışır**. Alternatif olarak Releases bölümünden tek tıkla da indirebilirsiniz.

---

## 🔍 Hızlı doğrulama

**PowerShell**

~~~powershell
Get-FileHash .\dump\metin2client.exe.unpacked.bin -Algorithm SHA256
# 5D3877C4D94B922FF65BFA0B4A82F17347B839F0F3FF72422D0C7C15F8474046
~~~

**Linux / macOS**

~~~bash
sha256sum -c SHA256SUMS.txt
# metin2client.exe.unpacked.bin: OK
~~~

**Python**

~~~python
import hashlib
h = hashlib.sha256()
with open("dump/metin2client.exe.unpacked.bin", "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
print(h.hexdigest())
~~~

---

## 🧬 Bu döküm nedir?

Oyun istemcisi (**metin2client.exe**) çalışırken, süreç belleğinin tamamı **düz (flat) bir görüntü** olarak dökülmüştür.

| Özellik | Değer |
|---|---|
| Format | Düz bellek görüntüsü — **dosya ofseti == RVA** (dosya boyutu == SizeOfImage) |
| PE başlığı | Offset `0x0` (MZ / PE\0\0, PE32, x86 / machine 0x014C) |
| Paketleme | **VMProtect** — katman çalışma anında bellekte açılmış halde yakalandı |
| ImageBase | `0x00350000` |
| EntryPoint RVA | `0x035E0F52` (**.vmp3** bölümü içinde) |
| SizeOfImage / SizeOfHeaders | 77.639.680 / 1.024 |
| Subsystem | 2 (Windows GUI) |
| DllCharacteristics | `0x8140` — ASLR + DEP + TERMINAL_SERVER_AWARE |
| Checksum | `0x0143309F` |

### 🗺 Bellek haritası (bölüm tablosu)

| Bölüm | RVA | VirtualSize | Boyut | Özellik |
|---|---|---:|---:|---|
| `.text` | 0x00001000 | 43.345.290 | 41,3 MiB | Kod (RX) |
| `.rdata` | 0x02958000 | 1.561.038 | 1,5 MiB | Salt okunur veri |
| `.data` | 0x02AD6000 | 5.046.396 | 4,8 MiB | R/W veri |
| `.data1` | 0x02FA7000 | 2.272 | 2,2 KiB | R/W veri |
| `.vmp1` | 0x02FA8000 | 50.294 | 49,1 KiB | VMProtect veri |
| `.vmp0` | 0x02FB5000 | 4.004.736 | 3,8 MiB | VMProtect bölümü |
| `.cb_s` | 0x03387000 | 204 | 204 B | Kod (callback) |
| `.cb_t` | 0x03388000 | 8 | 8 B | Kod (callback) |
| `.vmp2` | 0x03389000 | 2.427.861 | 2,3 MiB | VMProtect kodu (RX) |
| `.vmp3` | 0x035DA000 | 21.155.072 | 20,2 MiB | VMProtect kodu (RX) — **entrypoint burada** |
| `.reloc` | 0x04A07000 | 1.524 | 1,5 KiB | Yeniden konumlandırma tablosu |
| `.rsrc` | 0x04A08000 | 9.114 | 8,9 KiB | Kaynaklar (dizin geçerli) |

Kodun toplamı **67,6 MiB** (görüntünün %91'i): 41,3 MiB `.text` + 20,2 MiB `.vmp3` + 3,8 MiB `.vmp0` + 2,3 MiB `.vmp2`.

### 📚 İçe aktarılan kütüphaneler

Döküm, istemcinin **çalışma anındaki gerçek bağımlılıklarını** da ortaya koyar:

| DLL | Fonksiyon | Not |
|---|---:|---|
| `python27.dll` | 196 | **Gömülü Python 2.7** — oyun mantığının bir kısmı Python ile yazılmış |
| `granny2.dll` | 56 | 3B modelleme motoru |
| `mss32.dll` | 52 | Ses motoru |
| `SpeedTreeRT.dll` | 47 | Bitki örgüsü / ağaç motoru |
| `libcef.dll` | 27 | Gömülü Chromium arayüzü (CefSharp benzeri) |
| `KERNEL32.dll` | 144 + 107 + 12 | Win32 çekirdek API'leri |
| `USER32.dll` | 58 + 4 + 2 | Pencere/mesaj API'leri |
| `DecryptionModule.dll` | 12 | Kaynak şifreleme: `InitSecurity`, `UnzipAndDecryptResourceFromFile`, `GetKeyFromFile` |
| `psw_tnt.dll` | 6 | **Koruma / anti-hile modülü**: `Init`, `Shutdown`, `RegisterCallback`, `RunCallbacks` |
| `imagehlp.dll` | 3 | `StackWalk`, `EnumerateLoadedModules`, `GetTimestampForLoadedLibrary` |
| `DevIL.dll` / `d3d8.dll` / `DINPUT8.dll` | 14 / 1 / 1 | Görüntü, DirectX 8, girdi |
| `WS2_32.dll` / `ADVAPI32.dll` / `GDI32.dll` | 14 / 10 / 16 | Ağ, kayıt defteri, grafik |

### 📂 Veri dizinleri (Data Directory)

| Dizin | RVA | Boyut | Durum |
|---|---|---:|---|
| Import | 0x49fa358 | 560 | ✅ okunabilir |
| Resource | 0x4a08000 | 9.114 | ✅ geçerli kaynak dizini |
| Base Relocation | 0x4a07000 | 1524 | ✅ geçerli |
| TLS | 0x4117c80 | 100 | ✅ |
| Load Config | 0x4a06c40 | 64 | ✅ |
| IAT | 0x35db000 | 3336 | ✅ |
| Export | 0x35e1b94 | 4758 | ⚠️ VMProtect tarafından geçersiz kılınmış |

---

## 🛠 Nasıl kullanılır?

### 1) Dahili araç: `dump_inspect.py`

Harici bağımlılığı yoktur, yalnızca Python 3.8+ gerekir.

~~~bash
python tools/dump_inspect.py info
python tools/dump_inspect.py sections
python tools/dump_inspect.py hexdump --rva 0x02958000 --size 64
python tools/dump_inspect.py search "8B 05 ?? ?? ?? ??" --limit 20
python tools/dump_inspect.py search "8B 05" --section .text --limit 10
python tools/dump_inspect.py extract --section .text --out text.bin
python tools/dump_inspect.py sha256
~~~

Desenlerde `?` joker bayt olarak kullanılır; `--section` ile arama tek bir bölüme sınırlandırılabilir.

### 2) IDA Pro / Ghidra ile açma

**IDA Pro** — `File → Load file → Additional file` → tip: **Raw binary** → yükleme adresi: `0x00350000` (little endian).
**Ghidra** — `File → Import File → Raw Binary` → base address `0x00350000`, little endian.

- `.text` bölümü `0x003501000` adresinde başlar, uzunluğu `0x0295658A` bayttır.
- Bölümleri tanımlamak için `dump/metin2client.exe.unpacked.manifest.json` dosyasındaki tabloyu kullanın.
- ⚠️ **Önemli:** PE başlığındaki `PointerToRawData` alanları orijinal paketlenmiş EXE'nin *dosya* düzenine aittir (bölümlerin çoğunda 0) ve düz bellek görüntüsünde anlamsızdır. **Dosya ofsetini RVA olarak kullanın.**

### 3) Doğrudan Python ile okuma

~~~python
data = open("dump/metin2client.exe.unpacked.bin", "rb").read()

# .text icerigi (offset == RVA)
text = data[0x00001000:0x00001000 + 0x0295658A]

# .rdata icerigi
rdata = data[0x02958000:0x02958000 + 0x0017D1CE]
~~~

---

## ⚠️ Dikkat edilmesi gerekenler

1. **Bu bir çalışma anı görüntüsüdür.** Global değişkenler o andaki değerleri taşır; sıfırlanmış/başlangıç değerlerini değil. Bu yüzden ilk değerleri aramak için kendi dökümünüzü almanız gerekir.
2. **Kod bir kısmıyla hâlâ sanallaştırılmış durumdadır.** `.vmp0` / `.vmp2` / `.vmp3` bölümleri VMProtect tarafından sanallaştırılmış kod barındırır; yorumlayıcı/bytecode içeriğini de içerir.
3. **Modül listesi manifest'te doludur.** Döküm alma anında yüklü 96 modülün adı, taban adresi ve boyutu manifest'te kayıtlıdır; ancak `libcef.dll`, `psw_tnt.dll` gibi yardımcı modüllerin **belleği** bu dosyada yoktur (yalnızca `metin2client.exe` ana modülü dökülmüştür).
4. **Tarih alanı doludur.** Manifest'teki `capturedUtc` ve `pid` (7740) döküm anını gösterir; build tarihi PE zaman damgasından (**04.12.2026 00:51:08 UTC**) türetilir.
5. **DllCharacteristics ASLR içerir**; bu yüzden çalışma anındaki gerçek yükleme adresi `0x00350000`'den farklı olabilir. Kalıcı adresler için **RVA** kullanın.

---

## 📜 Lisans ve yasal durum

- Araçlar (`tools/dump_inspect.py`) **MIT** lisanslıdır.
- Ham döküm, oyun yazılımının bir parçasıdır; ilgili telif hakkı sahiplerine aittir.
- Bu depo **eğitim, araştırma ve tersine mühendislik çalışması** amacıyla yayımlanmıştır. Hile satışı, ticari kullanım ya da telif hakkı ihlali amacıyla kullanım desteklenmemektedir.
- Oyun istemcisini değiştirmek, hile eklemek veya çevrimiçi oyun kurallarını ihlal etmek ilgili hizmetin kullanım şartlarına aykırıdır.

---

## 🔗 İlgili çalışma

Bu döküm, **M2Chill** ("Metin2tr-TR Online Cheat") projesinin bellek analiz zincirinin çıktısıdır. Projenin özel deposunda imza (pattern) tabanlı offset çıkarma, doğrulama ve otomatik özellik üretme araçları bulunur. Bu depodaki veriler, o araçların çalıştığı **gerçek ve doğrulanabilir** girdidir.

---

<div align="center">
<sub>Metin2 TR bellek dökümü · herkese açık yayın · 10.12.2026 · SHA-256 doğrulamalı</sub>
</div>
