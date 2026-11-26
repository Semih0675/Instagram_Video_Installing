# Instagram Video İndirici

Linki yapıştır, **İndir**'e bas. Video, Instagram'ın sunduğu en yüksek kalitede bilgisayarına iner. Görüntü ve ses yeniden sıkıştırılmadan birleştirilir.

Arka planda açık kaynaklı [yt-dlp](https://github.com/yt-dlp/yt-dlp) aracını kullanan basit bir masaüstü uygulamasıdır (Python + Tkinter). Windows, macOS ve Linux'ta çalışır.

## Özellikler

- Tek tıkla indirme: link kutusu, "Yapıştır" ve "İndir" tuşları (Enter da çalışır)
- En yüksek kalite: en iyi görüntü + en iyi ses, yeniden kodlama yapılmadan `.mp4` olarak
- Birden fazla link: linkleri aralarına boşluk koyarak yapıştır, hepsi sırayla iner
- İlerleme çubuğu ve indirme hızı
- Kayıt klasörü seçimi ve "Klasörü aç" tuşu
- Giriş yapılmış tarayıcıdan oturumu kullanma (Instagram giriş istediği için gerekli)
- Son seçilen klasörü ve tarayıcıyı hatırlama
- "yt-dlp'yi güncelle" tuşu: Instagram bir şeyi değiştirip indirme bozulursa tek tıkla düzelir
- Anlaşılır Türkçe hata mesajları

## Kurulum

1. **Python 3.9 veya üstünü kur:** <https://www.python.org/downloads/>
   - Windows'ta kurulum ekranındaki **"Add Python to PATH"** kutusunu mutlaka işaretle.
2. Bu repoyu indir: yeşil **Code** tuşu → **Download ZIP**, sonra ZIP'i bir klasöre çıkar.
   (ya da `git clone https://github.com/Semih0675/Instagram_Video_Installing.git`)
3. Uygulamayı başlat:
   - **Windows:** `baslat_windows.bat` dosyasına çift tıkla.
   - **macOS:** `baslat_mac.command` dosyasına çift tıkla. İlk seferde engellenirse sağ tık → **Aç**.
   - **Terminal ile (her sistem):** `python insta_indirici.py`

İlk açılışta gerekli paketleri (`yt-dlp`, `imageio-ffmpeg`) kendisi kurar, bu bir dakika kadar sürebilir. Sonraki açılışlar hızlıdır. İstersen önceden elle de kurabilirsin:

```
pip install -r requirements.txt
```

## Kullanım

1. Instagram'da videonun **⋯** menüsünden **Bağlantıyı kopyala**'ya bas.
2. Uygulamada **Yapıştır**'a, ardından **İndir**'e bas.
3. **Giriş yapılan tarayıcı** kısmında Instagram'a giriş yaptığın tarayıcıyı seç.
4. Video, seçtiğin klasöre (varsayılan: `İndirilenler/Instagram`) iner.

## Sık karşılaşılan sorunlar

| Sorun | Çözüm |
|---|---|
| "Tarayıcı çerezleri okunamadı" (Windows + Chrome/Edge) | Chrome 127'den beri Windows'ta Chrome/Edge/Brave/Opera çerezleri şifreleniyor ve dışarıdan okunamıyor; tarayıcıyı kapatmak işe yaramaz. Uygulama bu durumda otomatik olarak **girişsiz** dener (herkese açık videolar çoğu zaman iner). Olmazsa: **Firefox**'ta Instagram'a giriş yapıp `firefox`'u seç, ya da bir tarayıcı eklentisiyle `cookies.txt` dışa aktarıp **cookies.txt dosyası** seçeneğini kullan. |
| "Instagram giriş istiyor" | Seçtiğin tarayıcıda Instagram'a giriş yap. Gizli hesaptaki videolar için o hesabı takip ediyor olmalısın. |
| Daha önce çalışıyordu, artık çalışmıyor | **yt-dlp'yi güncelle** tuşuna bas ve uygulamayı yeniden aç. |
| Video sesiz iniyor | ffmpeg kurulamamış olabilir. `pip install imageio-ffmpeg` çalıştır ya da sistemine ffmpeg kur. |
| macOS'ta Safari seçiliyken hata | Sistem Ayarları → Gizlilik ve Güvenlik → **Tam Disk Erişimi** bölümünden Terminal'e izin ver ya da Firefox/Chrome seç. |

## Tek dosyalık uygulama yapmak (isteğe bağlı)

Python kurulu olmayan bir bilgisayarda çalıştırmak için [PyInstaller](https://pyinstaller.org) ile paketleyebilirsin:

```
pip install pyinstaller yt-dlp imageio-ffmpeg
pyinstaller --onefile --windowed --name "InstagramIndirici" --collect-all imageio_ffmpeg insta_indirici.py
```

Hazır dosya `dist/` klasöründe çıkar (Windows'ta `.exe`, macOS'ta `.app`). Paketlenmiş sürümde "yt-dlp'yi güncelle" tuşu çalışmaz; güncellemek için paketi yeniden oluşturman gerekir.

## Not

Bu araç kişisel kullanım içindir. Başkalarına ait videoları yeniden paylaşmadan önce içerik sahibinden izin al. Instagram'ın kullanım koşulları içerik indirmeyi kısıtlayabilir.
