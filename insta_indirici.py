#!/usr/bin/env python3
"""
Instagram Video İndirici
------------------------
Linki yapıştır, "İndir"e bas. Video, Instagram'ın sunduğu en yüksek
kalitede (yeniden sıkıştırılmadan) seçtiğin klasöre iner.

Çalıştırmak için:  python insta_indirici.py
İlk açılışta gerekli paketleri (yt-dlp, imageio-ffmpeg) kendisi kurar.
"""
import json
import os
import queue
import shutil
import subprocess
import sys
import threading

# --------------------------------------------------------------------------
# 1) Gerekli paketleri kontrol et / kur
# --------------------------------------------------------------------------
def _pip_install(pkgs):
    base = [sys.executable, "-m", "pip", "install", "--upgrade", *pkgs]
    try:
        subprocess.check_call(base)
    except subprocess.CalledProcessError:
        # Bazı sistemlerde (ör. Homebrew Python) normal kurulum engellenir
        subprocess.check_call(base + ["--user", "--break-system-packages"])


def ensure_packages():
    missing = []
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        missing.append("yt-dlp")
    try:
        import imageio_ffmpeg  # noqa: F401
    except ImportError:
        if not shutil.which("ffmpeg"):
            missing.append("imageio-ffmpeg")
    if missing:
        print("Gerekli paketler kuruluyor:", ", ".join(missing))
        _pip_install(missing)
        import importlib
        import site
        importlib.invalidate_caches()
        site.addsitedir(site.getusersitepackages())
        try:
            import yt_dlp  # noqa: F401
        except ImportError:
            # Yeni kurulan paket bu oturumda görünmüyorsa uygulamayı yeniden başlat
            if os.environ.get("INSTA_INDIRICI_RESTARTED"):
                raise
            os.environ["INSTA_INDIRICI_RESTARTED"] = "1"
            os.execv(sys.executable, [sys.executable, *sys.argv])


ensure_packages()

import tkinter as tk  # noqa: E402
from tkinter import ttk, filedialog, messagebox  # noqa: E402
import yt_dlp  # noqa: E402

# --------------------------------------------------------------------------
# 2) Ayarlar
# --------------------------------------------------------------------------
CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".insta_indirici.json")
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Instagram")
COOKIE_FILE_OPTION = "cookies.txt dosyası"
BROWSERS = ["firefox", "chrome", "edge", "safari", "brave", "opera", COOKIE_FILE_OPTION, "yok"]
# Windows'ta bu tarayıcılar çerezleri Chrome'a özel anahtarla şifreler (Chrome 127+)
CHROMIUM = {"chrome", "edge", "brave", "opera"}


def default_browser():
    if sys.platform == "darwin":
        return "safari"
    return "firefox" if sys.platform.startswith("win") else "chrome"


def load_config():
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def find_ffmpeg():
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def open_folder(path):
    os.makedirs(path, exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def is_cookie_error(msg):
    low = msg.lower()
    return any(k in low for k in ("cookie", "dpapi", "decrypt", "keyring"))


def cookie_help(browser):
    if sys.platform.startswith("win") and browser in CHROMIUM:
        return ("Chrome/Edge/Brave/Opera, Windows'ta çerezleri güvenlik için şifreliyor ve "
                "başka programların okumasına izin vermiyor (tarayıcıyı kapatmak da işe yaramaz).\n\n"
                "Çözüm: Firefox'ta Instagram'a giriş yapıp listeden 'firefox'u seç, "
                "ya da bir eklentiyle cookies.txt dosyası alıp 'cookies.txt dosyası' seçeneğini kullan.")
    return ("Tarayıcı çerezleri okunamadı. Tarayıcıyı kapatıp tekrar dene, listeden başka "
            "bir tarayıcı seç ya da 'cookies.txt dosyası' seçeneğini kullan.")


def friendly_error(msg, browser=""):
    low = msg.lower()
    if is_cookie_error(msg):
        return cookie_help(browser)
    if any(k in low for k in ("login", "log in", "rate-limit", "not available", "private")):
        return ("Instagram giriş istiyor. Seçili tarayıcıda Instagram'a giriş yaptığından "
                "emin ol. Video gizli bir hesaptaysa o hesabı takip ediyor olmalısın.")
    if "unsupported url" in low:
        return "Bu link tanınmadı. Instagram gönderi/reel linkini kopyaladığından emin ol."
    return msg


# --------------------------------------------------------------------------
# 3) Arayüz
# --------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Instagram Video İndirici")
        self.minsize(560, 330)
        self.cfg = load_config()
        self.events = queue.Queue()
        self.busy = False
        self.cookie_note = ""
        self.ffmpeg = find_ffmpeg()

        pad = {"padx": 12, "pady": 6}
        frm = ttk.Frame(self, padding=8)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        # Link
        ttk.Label(frm, text="Video linki:").grid(row=0, column=0, sticky="w", **pad)
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(frm, textvariable=self.url_var)
        self.url_entry.grid(row=0, column=1, sticky="ew", **pad)
        self.url_entry.bind("<Return>", lambda e: self.start_download())
        ttk.Button(frm, text="Yapıştır", command=self.paste).grid(row=0, column=2, **pad)

        # Klasör
        ttk.Label(frm, text="Kayıt klasörü:").grid(row=1, column=0, sticky="w", **pad)
        self.dir_var = tk.StringVar(value=self.cfg.get("folder", DEFAULT_DIR))
        ttk.Entry(frm, textvariable=self.dir_var).grid(row=1, column=1, sticky="ew", **pad)
        ttk.Button(frm, text="Seç…", command=self.pick_dir).grid(row=1, column=2, **pad)

        # Tarayıcı (çerezler için)
        ttk.Label(frm, text="Giriş yapılan tarayıcı:").grid(row=2, column=0, sticky="w", **pad)
        self.browser_var = tk.StringVar(value=self.cfg.get("browser", default_browser()))
        self.cookiefile = self.cfg.get("cookiefile", "")
        row2 = ttk.Frame(frm)
        row2.grid(row=2, column=1, columnspan=2, sticky="ew", **pad)
        self.browser_box = ttk.Combobox(row2, textvariable=self.browser_var, values=BROWSERS,
                                        state="readonly", width=18)
        self.browser_box.pack(side="left")
        self.browser_box.bind("<<ComboboxSelected>>", self.on_browser_change)
        self.cookie_label = ttk.Label(row2, foreground="#666")
        self.cookie_label.pack(side="left", padx=8)
        self.refresh_cookie_label()

        # Butonlar
        btns = ttk.Frame(frm)
        btns.grid(row=3, column=0, columnspan=3, sticky="ew", **pad)
        self.dl_btn = ttk.Button(btns, text="⬇  İndir", command=self.start_download)
        self.dl_btn.pack(side="left")
        ttk.Button(btns, text="Klasörü aç",
                   command=lambda: open_folder(self.dir_var.get())).pack(side="left", padx=8)
        ttk.Button(btns, text="yt-dlp'yi güncelle", command=self.update_ytdlp).pack(side="right")

        # İlerleme
        self.progress = ttk.Progressbar(frm, mode="determinate", maximum=100)
        self.progress.grid(row=4, column=0, columnspan=3, sticky="ew", **pad)
        self.status_var = tk.StringVar(value="Linki yapıştır ve İndir'e bas.")
        ttk.Label(frm, textvariable=self.status_var, wraplength=520,
                  justify="left").grid(row=5, column=0, columnspan=3, sticky="w", **pad)

        if not self.ffmpeg:
            self.status_var.set("Uyarı: ffmpeg bulunamadı; bazı videolar sesiz/ayrı inebilir.")

        self.url_entry.focus_set()
        self.after(100, self.poll_events)

    # ---- yardımcılar ----
    def paste(self):
        try:
            self.url_var.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def refresh_cookie_label(self):
        b = self.browser_var.get()
        if b == COOKIE_FILE_OPTION:
            txt = os.path.basename(self.cookiefile) if self.cookiefile else "(dosya seçilmedi)"
        elif sys.platform.startswith("win") and b in CHROMIUM:
            txt = "Windows'ta çoğu zaman çalışmaz, Firefox önerilir"
        else:
            txt = ""
        self.cookie_label.configure(text=txt)

    def on_browser_change(self, _event=None):
        if self.browser_var.get() == COOKIE_FILE_OPTION:
            f = filedialog.askopenfilename(
                title="cookies.txt dosyasını seç",
                filetypes=[("Çerez dosyası", "*.txt"), ("Tüm dosyalar", "*.*")])
            if f:
                self.cookiefile = f
            elif not self.cookiefile:
                self.browser_var.set(self.cfg.get("browser", default_browser()))
        self.refresh_cookie_label()

    def pick_dir(self):
        d = filedialog.askdirectory(initialdir=self.dir_var.get() or DEFAULT_DIR)
        if d:
            self.dir_var.set(d)

    def set_busy(self, busy):
        self.busy = busy
        self.dl_btn.configure(state="disabled" if busy else "normal")

    # ---- indirme ----
    def start_download(self):
        if self.busy:
            return
        urls = self.url_var.get().split()
        if not urls:
            messagebox.showinfo("Link yok", "Önce bir Instagram linki yapıştır.")
            return
        folder = self.dir_var.get().strip() or DEFAULT_DIR
        browser = self.browser_var.get()
        if browser == COOKIE_FILE_OPTION and not os.path.isfile(self.cookiefile):
            messagebox.showinfo("cookies.txt yok", "Önce geçerli bir cookies.txt dosyası seç.")
            return
        self.cfg.update(folder=folder, browser=browser, cookiefile=self.cookiefile)
        save_config(self.cfg)

        self.set_busy(True)
        self.cookie_note = ""
        self.progress.configure(value=0)
        self.status_var.set("Başlatılıyor…")
        threading.Thread(target=self.worker, args=(urls, folder, browser), daemon=True).start()

    def build_opts(self, folder, browser):
        opts = {
            "outtmpl": os.path.join(folder, "%(uploader|instagram)s_%(id)s.%(ext)s"),
            "progress_hooks": [self.on_progress],
            "postprocessor_hooks": [self.on_postprocess],
            "noplaylist": False,
            "quiet": True,
            "noprogress": True,
            "no_warnings": True,
            "restrictfilenames": False,
            "windowsfilenames": True,
        }
        if self.ffmpeg:
            # En iyi görüntü + en iyi ses, yeniden kodlamadan mp4 içinde birleştir
            opts["format"] = "bv*+ba/b"
            opts["merge_output_format"] = "mp4"
            opts["ffmpeg_location"] = self.ffmpeg
        else:
            opts["format"] = "b"
        if browser == COOKIE_FILE_OPTION:
            opts["cookiefile"] = self.cookiefile
        elif browser and browser != "yok":
            opts["cookiesfrombrowser"] = (browser,)
        return opts

    def worker(self, urls, folder, browser):
        os.makedirs(folder, exist_ok=True)
        ok, failed = 0, []
        for i, url in enumerate(urls, 1):
            self.events.put(("status", f"[{i}/{len(urls)}] Bilgiler alınıyor…"))
            try:
                with yt_dlp.YoutubeDL(self.build_opts(folder, browser)) as ydl:
                    ydl.download([url])
                ok += 1
                continue
            except Exception as e:  # yt_dlp.utils.DownloadError dahil
                err = str(e)
            if is_cookie_error(err) and browser not in ("yok", COOKIE_FILE_OPTION):
                # Çerezler okunamadı: herkese açık videolar girişsiz de inebilir
                self.events.put(("status", f"[{i}/{len(urls)}] Çerez okunamadı, girişsiz deneniyor…"))
                try:
                    with yt_dlp.YoutubeDL(self.build_opts(folder, "yok")) as ydl:
                        ydl.download([url])
                    ok += 1
                    self.events.put(("cookie_note", cookie_help(browser)))
                    continue
                except Exception as e2:
                    failed.append(cookie_help(browser) + "\n\n(Girişsiz deneme de başarısız oldu: "
                                  + friendly_error(str(e2)) + ")")
                    continue
            failed.append(friendly_error(err, browser))
        self.events.put(("done", ok, failed, folder))

    # yt-dlp'den gelen geri çağrılar (arka plan iş parçacığında çalışır)
    def on_progress(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            pct = (done / total * 100) if total else 0
            speed = d.get("speed") or 0
            txt = f"İndiriliyor… %{pct:.0f}"
            if speed:
                txt += f"  ({speed / 1_048_576:.1f} MB/sn)"
            self.events.put(("progress", pct, txt))
        elif d["status"] == "finished":
            self.events.put(("progress", 100, "Parça indi, işleniyor…"))

    def on_postprocess(self, d):
        if d["status"] == "started" and d.get("postprocessor") == "Merger":
            self.events.put(("status", "Görüntü ve ses birleştiriliyor…"))

    def poll_events(self):
        try:
            while True:
                ev = self.events.get_nowait()
                kind = ev[0]
                if kind == "progress":
                    self.progress.configure(value=ev[1])
                    self.status_var.set(ev[2])
                elif kind == "status":
                    self.status_var.set(ev[1])
                elif kind == "done":
                    _, ok, failed, folder = ev
                    self.set_busy(False)
                    if failed:
                        self.progress.configure(value=0)
                        self.status_var.set(f"{ok} video indi, {len(failed)} hata.")
                        messagebox.showerror("İndirilemedi", "\n\n".join(failed))
                    else:
                        self.progress.configure(value=100)
                        note = " (girişsiz indirildi; tarayıcı çerezleri okunamadı)" if self.cookie_note else ""
                        self.status_var.set(f"Tamam! {ok} video indi → {folder}{note}")
                        self.url_var.set("")
                elif kind == "cookie_note":
                    self.cookie_note = ev[1]
                elif kind == "idle":
                    self.set_busy(False)
                    self.status_var.set(ev[1])
        except queue.Empty:
            pass
        self.after(100, self.poll_events)

    def update_ytdlp(self):
        if self.busy:
            return
        if getattr(sys, "frozen", False):
            messagebox.showinfo(
                "Güncelleme",
                "Paketlenmiş (.exe/.app) sürüm kendini güncelleyemez. "
                "Güncel yt-dlp ile paketi yeniden oluştur ya da .py sürümünü kullan.")
            return
        self.set_busy(True)
        self.status_var.set("yt-dlp güncelleniyor…")

        def run():
            try:
                _pip_install(["yt-dlp"])
                msg = "yt-dlp güncellendi. Değişikliğin geçmesi için uygulamayı yeniden aç."
            except Exception as e:
                msg = f"Güncelleme başarısız: {e}"
            self.events.put(("idle", msg))

        threading.Thread(target=run, daemon=True).start()


if __name__ == "__main__":
    App().mainloop()
