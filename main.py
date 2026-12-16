import json
import math
import os
import random
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path

try:
    import ctypes
except ImportError:
    ctypes = None

try:
    import winsound
except ImportError:
    winsound = None


def get_bundled_icon_path() -> Path | None:
    """Sadece uygulamanın kendi paketli simge dosyasını (anstion.ico) döndürür."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        aday = Path(meipass) / "anstion.ico"
        if aday.is_file():
            return aday
    aday = Path(__file__).resolve().parent / "anstion.ico"
    if aday.is_file():
        return aday
    return None


def get_data_dir() -> Path:
    """
    Soru havuzlarını (.json) ve ayar dosyasını kalıcı olarak saklamak için
    Windows'ta AppData\\Local\\anstion klasörünü döndürür ve yoksa oluşturur.
    """
    if os.name == "nt":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            veri_klasoru = Path(local_app_data) / "anstion"
        else:
            veri_klasoru = Path.home() / "AppData" / "Local" / "anstion"
    else:
        veri_klasoru = Path.home() / ".local" / "share" / "anstion"

    veri_klasoru.mkdir(parents=True, exist_ok=True)
    return veri_klasoru


VARSAYILAN_DOSYA = "sorucevap.json"
AYAR_DOSYA_ADI = "anstion_ayar.cfg"
HARFLER = ("A", "B", "C", "D")

# Renk paleti (Minimalist Kağıt & Mürekkep / Karanlık Mod)
TEMALAR = {
    "light": {
        "RENK_ARKA_PLAN": "#F6F6F3",
        "RENK_KART": "#FFFFFF",
        "RENK_KART_KENAR": "#E2E1DC",
        "RENK_SIK": "#F3F2EE",
        "RENK_SIK_HOVER": "#EAE8E2",
        "RENK_METIN": "#141413",
        "RENK_METIN_IKINCIL": "#6E6D68",
        "RENK_HINT": "#9E9D97",
        "RENK_VURGU": "#141413",
        "RENK_VURGU_HOVER": "#2B2B29",
        "RENK_BUTON_METIN": "#FFFFFF",
        "RENK_DOGRU": "#61C8E1",
        "RENK_DOGRU_HALO": "#BAEBF7",
        "RENK_DOGRU_ARKA": "#ECF9FC",
        "RENK_DOGRU_HOVER": "#D8F3FA",
        "RENK_DOGRU_BUTON_METIN": "#141413",
        "RENK_YANLIS": "#DC2626",
        "RENK_YANLIS_HALO": "#FCA5A5",
        "RENK_YANLIS_ARKA": "#FEE2E2",
        "RENK_YANLIS_HOVER": "#B91C1C",
        "RENK_YANLIS_HOVER_ARKA": "#FECACA",
        "RENK_YANLIS_METIN": "#DC2626",
        "RENK_YANLIS_SECILI_METIN": "#7F1D1D",
        "RENK_YANLIS_BUTON_METIN": "#FFFFFF",
        "RENK_CHECKBOX_KENAR": "#C8C7C0",
        "RENK_INCELEME_DOGRU_ARKA": "#F4FBFD",
        "RENK_INCELEME_YANLIS_ARKA": "#FFF6F6",
        "RENK_MODAL_ARKA": "#E4E3DD",
        "RENK_BLUR_ARKA": "#EAE9E4",
        "RENK_BLUR_KART": "#F5F4F0",
        "RENK_BLUR_KENAR": "#DFDED8",
        "RENK_BLUR_SATIR": "#E2E1DC",
    },
    "dark": {
        "RENK_ARKA_PLAN": "#0F0F10",
        "RENK_KART": "#18181A",
        "RENK_KART_KENAR": "#2C2C30",
        "RENK_SIK": "#222225",
        "RENK_SIK_HOVER": "#2D2D32",
        "RENK_METIN": "#F5F5F4",
        "RENK_METIN_IKINCIL": "#A1A1AA",
        "RENK_HINT": "#71717A",
        "RENK_VURGU": "#FFFFFF",
        "RENK_VURGU_HOVER": "#E4E4E7",
        "RENK_BUTON_METIN": "#141413",
        "RENK_DOGRU": "#61C8E1",
        "RENK_DOGRU_HALO": "#1E4B57",
        "RENK_DOGRU_ARKA": "#132930",
        "RENK_DOGRU_HOVER": "#1B3A44",
        "RENK_DOGRU_BUTON_METIN": "#141413",
        "RENK_YANLIS": "#DC2626",
        "RENK_YANLIS_HALO": "#7F1D1D",
        "RENK_YANLIS_ARKA": "#2C1416",
        "RENK_YANLIS_HOVER": "#B91C1C",
        "RENK_YANLIS_HOVER_ARKA": "#451A1C",
        "RENK_YANLIS_METIN": "#F87171",
        "RENK_YANLIS_SECILI_METIN": "#FCA5A5",
        "RENK_YANLIS_BUTON_METIN": "#FFFFFF",
        "RENK_CHECKBOX_KENAR": "#52525B",
        "RENK_INCELEME_DOGRU_ARKA": "#13262C",
        "RENK_INCELEME_YANLIS_ARKA": "#281416",
        "RENK_MODAL_ARKA": "#09090B",
        "RENK_BLUR_ARKA": "#141416",
        "RENK_BLUR_KART": "#1C1C1F",
        "RENK_BLUR_KENAR": "#2A2A2E",
        "RENK_BLUR_SATIR": "#27272A",
    },
}

RENK_ARKA_PLAN = TEMALAR["light"]["RENK_ARKA_PLAN"]
RENK_KART = TEMALAR["light"]["RENK_KART"]
RENK_KART_KENAR = TEMALAR["light"]["RENK_KART_KENAR"]
RENK_SIK = TEMALAR["light"]["RENK_SIK"]
RENK_SIK_HOVER = TEMALAR["light"]["RENK_SIK_HOVER"]
RENK_METIN = TEMALAR["light"]["RENK_METIN"]
RENK_METIN_IKINCIL = TEMALAR["light"]["RENK_METIN_IKINCIL"]
RENK_HINT = TEMALAR["light"]["RENK_HINT"]
RENK_VURGU = TEMALAR["light"]["RENK_VURGU"]
RENK_VURGU_HOVER = TEMALAR["light"]["RENK_VURGU_HOVER"]
RENK_BUTON_METIN = TEMALAR["light"]["RENK_BUTON_METIN"]
RENK_DOGRU = TEMALAR["light"]["RENK_DOGRU"]
RENK_DOGRU_HALO = TEMALAR["light"]["RENK_DOGRU_HALO"]
RENK_DOGRU_ARKA = TEMALAR["light"]["RENK_DOGRU_ARKA"]
RENK_DOGRU_HOVER = TEMALAR["light"]["RENK_DOGRU_HOVER"]
RENK_DOGRU_BUTON_METIN = TEMALAR["light"]["RENK_DOGRU_BUTON_METIN"]
RENK_YANLIS = TEMALAR["light"]["RENK_YANLIS"]
RENK_YANLIS_HALO = TEMALAR["light"]["RENK_YANLIS_HALO"]
RENK_YANLIS_ARKA = TEMALAR["light"]["RENK_YANLIS_ARKA"]
RENK_YANLIS_HOVER = TEMALAR["light"]["RENK_YANLIS_HOVER"]
RENK_YANLIS_HOVER_ARKA = TEMALAR["light"]["RENK_YANLIS_HOVER_ARKA"]
RENK_YANLIS_METIN = TEMALAR["light"]["RENK_YANLIS_METIN"]
RENK_YANLIS_SECILI_METIN = TEMALAR["light"]["RENK_YANLIS_SECILI_METIN"]
RENK_YANLIS_BUTON_METIN = TEMALAR["light"]["RENK_YANLIS_BUTON_METIN"]
RENK_CHECKBOX_KENAR = TEMALAR["light"]["RENK_CHECKBOX_KENAR"]
RENK_INCELEME_DOGRU_ARKA = TEMALAR["light"]["RENK_INCELEME_DOGRU_ARKA"]
RENK_INCELEME_YANLIS_ARKA = TEMALAR["light"]["RENK_INCELEME_YANLIS_ARKA"]
RENK_MODAL_ARKA = TEMALAR["light"]["RENK_MODAL_ARKA"]
RENK_BLUR_ARKA = TEMALAR["light"]["RENK_BLUR_ARKA"]
RENK_BLUR_KART = TEMALAR["light"]["RENK_BLUR_KART"]
RENK_BLUR_KENAR = TEMALAR["light"]["RENK_BLUR_KENAR"]
RENK_BLUR_SATIR = TEMALAR["light"]["RENK_BLUR_SATIR"]
FONT_BASLIK = "Segoe UI"
FONT_ANA = "Segoe UI"


def _tema_paletini_guncelle(tema: str) -> None:
    palet = TEMALAR.get(tema, TEMALAR["light"])
    globals().update(palet)

METINLER = {
    "en": {
        "nav_home": "Play",
        "nav_editor": "Editor",
        "nav_howto": "Guide",
        "refresh_pool": "Refresh",
        "open_file": "Open File",
        "open_folder": "Open Folder",
        "open_err_title": "Open Error",
        "pool_synced": "Up to date",
        "pool_outdated": "Outdated — refresh",
        "pool_empty_folder": "No question pool found (folder is empty)",
        "pool_questions_inactive": "Questions are not active",
        "no_pool_short": "No pool",
        "no_pool_path_note": "folder is empty",
        "loaded_count": "{} Questions",
        "loaded_count_active": "{} Questions ({} Active)",
        "no_questions": "No Questions",
        "total_points": "{} Pts",
        "tagline": "Pick a pool and play.",
        "shortcut_hint": "A–D answer  ·  Enter next  ·  P pause  ·  0s no limit",
        "source_file": "Folder",
        "select_pool": "Pool",
        "shuffle_label": "Shuffle questions & options",
        "start_game": "Start Game",
        "start_mixed_game": "Start Mixed Game",
        "mixed_prompt": "Select the question pools you want to include.",
        "mixed_empty_warn": "Select at least one pool.",
        "mixed_summary": "{} pool(s) · {} active question(s)",
        "mixed_pool_count": "{} Q",
        "mixed_pool_partial": "{}/{} active",
        "mixed_pool_inactive": "Inactive",
        "no_q_btn": "No Questions",
        "inactive_warn_title": "Inactive Questions Found",
        "inactive_warn_msg": "{} question(s) are disabled.\nStart with the {} active question(s) only?",
        "inactive_warn_yes": "Start with Active",
        "open_editor": "Edit Questions",
        "editor_title": "Question Editor ({})",
        "pool_label": "Pool:",
        "new_pool": "+ New Pool",
        "rename_pool": "Rename",
        "delete_pool": "Delete",
        "add_question": "+ Add Question",
        "save_json": "Save",
        "empty_editor": "No questions yet. Click '+ Add Question' below.",
        "empty_no_pool": "No .json question pools found in AppData\\Local\\anstion.\nCreate one with '+ New Pool' or add a .json file via 'Open Folder'.",
        "question_n": "Question {}",
        "points_label": "Points:",
        "time_label": "Time (s):",
        "disable_q": "Disable",
        "enable_q": "Enable",
        "disabled_badge": "DISABLED",
        "delete_q": "Delete",
        "new_q_hint": "Write your question...",
        "opt_hints": ("Option A", "Option B", "Option C", "Option D"),
        "tr_toggle_show": "+ Translation (EN / TR)",
        "tr_toggle_hide": "Hide Translation",
        "tr_lang_label": "Language:",
        "tr_q_hint": "Translated question (optional)...",
        "tr_opt_hints": (
            "Translated A",
            "Translated B",
            "Translated C",
            "Translated D",
        ),
        "new_pool_title": "New Pool",
        "new_pool_prompt": "Enter a name for the new .json pool (e.g. math):",
        "rename_pool_title": "Rename Pool",
        "rename_pool_prompt": "Enter the new pool name:",
        "invalid_name": "Enter a valid pool name.",
        "exists_name": "A pool with this name already exists.",
        "delete_pool_confirm": "Delete '{}.json'?",
        "saved_title": "Saved",
        "saved_msg": "{} questions saved to {}.",
        "refreshed_title": "Refreshed",
        "refreshed_msg": "{} questions loaded from {}.",
        "refresh_empty_msg": "No .json pools found in:\n{}\n\nAdd a .json file or create one in Question Editor.",
        "file_err_title": "File Error",
        "json_err_title": "JSON Error",
        "empty_q_warn": "Question #{} cannot be empty.",
        "modal_ok": "OK",
        "modal_cancel": "Cancel",
        "modal_confirm": "Confirm",
        "modal_create": "Create",
        "modal_save": "Save",
        "modal_delete": "Delete",
        "q_counter": "Question {} / {}",
        "q_value": "+{} Pts",
        "streak": "Streak: {}",
        "score": "Score: {}",
        "time_left": "Time: {}s",
        "time_unlimited": "Time: No limit",
        "pause_game": "Pause",
        "resume_game": "Resume",
        "paused_title": "PAUSED",
        "paused_subtitle": "Question hidden · Timer stopped",
        "finish_game": "Finish",
        "finish_confirm_title": "Finish Game?",
        "finish_confirm_msg": "Unanswered questions will be marked wrong.",
        "finish_confirm_yes": "Yes, Finish",
        "choose_prompt": "Select an option (A–D).",
        "correct_fb": "+{} Pts",
        "wrong_fb": "Wrong — Correct: {}",
        "timeout_fb": "Time's up — Correct: {}",
        "next_q": "Next Question →",
        "see_results": "See Results →",
        "game_over": "Game Completed",
        "summary_line": "{} of {} answered correctly.",
        "stat_score": "Total Score",
        "stat_correct": "Correct",
        "stat_accuracy": "Accuracy",
        "stat_streak": "Best Streak",
        "view_questions": "View Questions",
        "correct_answer_short": "Correct Answer",
        "play_again": "Play Again",
        "replay_wrong": "Replay Wrong Questions",
        "back_home": "Home",
        "howto_title": "How to Use Anstion",
        "howto_sections": [
            (
                "1. Question Pools",
                "Reads .json files in AppData\\Local\\anstion automatically. Create, rename, or open pools anytime from Question Editor or Home.",
            ),
            (
                "2. Mixed Mode & Bilingual",
                "Use Start Mixed Game to combine multiple pools. Add optional EN/TR translations in the editor to switch languages seamlessly.",
            ),
            (
                "3. Points, Timer & Hiding",
                "Set points and seconds per question (0 = no limit). Use Disable on any question card to hide it temporarily without deleting it.",
            ),
            (
                "4. Sync, Wrong Replay & Keys",
                "Sync turns red if a .json file changed on disk. Replay Wrong Questions practices missed items. Keys: A–D / 1–4, Enter, P (pause).",
            ),
        ],
        "lang_button": "ENGLISH",
    },
    "tr": {
        "nav_home": "Oyna",
        "nav_editor": "Editör",
        "nav_howto": "Rehber",
        "refresh_pool": "Yenile",
        "open_file": "Dosyayı Aç",
        "open_folder": "Klasörü Aç",
        "open_err_title": "Açma Hatası",
        "pool_synced": "Güncel",
        "pool_outdated": "Güncel değil",
        "pool_empty_folder": "Soru havuzu bulunamadı (klasör boş)",
        "pool_questions_inactive": "Sorular aktif değil",
        "no_pool_short": "Havuz yok",
        "no_pool_path_note": "klasör boş",
        "loaded_count": "{} Soru",
        "loaded_count_active": "{} Soru ({} Aktif)",
        "no_questions": "Soru Yok",
        "total_points": "{} Puan",
        "tagline": "Havuzu seç ve başla.",
        "shortcut_hint": "A–D şık  ·  Enter sonraki  ·  P duraklat  ·  0 sn süresiz",
        "source_file": "Klasör",
        "select_pool": "Havuz",
        "shuffle_label": "Soruları ve şıkları karıştır",
        "start_game": "Oyunu Başlat",
        "start_mixed_game": "Karma Oyunu Başlat",
        "mixed_prompt": "Bulunmasını istediğiniz soru havuzlarını seçiniz.",
        "mixed_empty_warn": "En az bir havuz seçin.",
        "mixed_summary": "{} havuz · {} aktif soru",
        "mixed_pool_count": "{} soru",
        "mixed_pool_partial": "{}/{} aktif",
        "mixed_pool_inactive": "Aktif değil",
        "no_q_btn": "Soru Yok",
        "inactive_warn_title": "Aktif Olmayan Sorular Mevcut",
        "inactive_warn_msg": "Devre dışı {} soru var.\nYalnızca aktif {} soru ile başlansın mı?",
        "inactive_warn_yes": "Aktiflerle Başla",
        "open_editor": "Soruları Düzenle",
        "editor_title": "Soru Editörü ({})",
        "pool_label": "Havuz:",
        "new_pool": "+ Yeni Havuz",
        "rename_pool": "Yeniden Adlandır",
        "delete_pool": "Sil",
        "add_question": "+ Yeni Soru",
        "save_json": "Kaydet",
        "empty_editor": "Henüz soru yok. Aşağıdan '+ Yeni Soru' ile ekleyin.",
        "empty_no_pool": "AppData\\Local\\anstion klasöründe .json havuzu bulunamadı.\n'+ Yeni Havuz' oluşturabilir veya 'Klasörü Aç' ile dosya ekleyebilirsiniz.",
        "question_n": "Soru {}",
        "points_label": "Puan:",
        "time_label": "Süre (sn):",
        "disable_q": "Devre Dışı Bırak",
        "enable_q": "Aktifleştir",
        "disabled_badge": "DEVRE DIŞI",
        "delete_q": "Sil",
        "new_q_hint": "Soruyu yazın...",
        "opt_hints": ("A şıkkı", "B şıkkı", "C şıkkı", "D şıkkı"),
        "tr_toggle_show": "+ Çeviri (EN / TR)",
        "tr_toggle_hide": "Çeviriyi Gizle",
        "tr_lang_label": "Dil:",
        "tr_q_hint": "Çevrilmiş soru (isteğe bağlı)...",
        "tr_opt_hints": (
            "Çevrilmiş A",
            "Çevrilmiş B",
            "Çevrilmiş C",
            "Çevrilmiş D",
        ),
        "new_pool_title": "Yeni Havuz",
        "new_pool_prompt": "Yeni .json havuzu için isim girin (ör. matematik):",
        "rename_pool_title": "Havuzu Yeniden Adlandır",
        "rename_pool_prompt": "Yeni havuz adını girin:",
        "invalid_name": "Geçerli bir isim girin.",
        "exists_name": "Bu isimde bir havuz zaten var.",
        "delete_pool_confirm": "'{}.json' silinsin mi?",
        "saved_title": "Kaydedildi",
        "saved_msg": "{} soru {} dosyasına kaydedildi.",
        "refreshed_title": "Yenilendi",
        "refreshed_msg": "{} dosyasından {} soru yüklendi.",
        "refresh_empty_msg": "Bu klasörde .json havuzu yok:\n{}\n\nDosya ekleyin veya Editör'den oluşturun.",
        "file_err_title": "Dosya Hatası",
        "json_err_title": "JSON Hatası",
        "empty_q_warn": "{}. sorunun metni boş olamaz.",
        "modal_ok": "Tamam",
        "modal_cancel": "Vazgeç",
        "modal_confirm": "Onayla",
        "modal_create": "Oluştur",
        "modal_save": "Kaydet",
        "modal_delete": "Sil",
        "q_counter": "Soru {} / {}",
        "q_value": "+{} Puan",
        "streak": "Seri: {}",
        "score": "Puan: {}",
        "time_left": "Süre: {} sn",
        "time_unlimited": "Süre: Süresiz",
        "pause_game": "Duraklat",
        "resume_game": "Devam Et",
        "paused_title": "DURAKLATILDI",
        "paused_subtitle": "Soru gizlendi · Süre durdu",
        "finish_game": "Bitir",
        "finish_confirm_title": "Oyunu Bitir?",
        "finish_confirm_msg": "Cevaplanmayan sorular yanlış sayılacaktır.",
        "finish_confirm_yes": "Evet, Bitir",
        "choose_prompt": "Bir şık seçin (A–D).",
        "correct_fb": "+{} Puan",
        "wrong_fb": "Yanlış — Doğru şık: {}",
        "timeout_fb": "Süre doldu — Doğru şık: {}",
        "next_q": "Sonraki Soru →",
        "see_results": "Sonuçları Gör →",
        "game_over": "Oyun Tamamlandı",
        "summary_line": "{} sorudan {} doğru.",
        "stat_score": "Toplam Puan",
        "stat_correct": "Doğru",
        "stat_accuracy": "Başarı",
        "stat_streak": "En Yüksek Seri",
        "view_questions": "Soruları Görüntüle",
        "correct_answer_short": "Doğru Cevap",
        "play_again": "Tekrar Oyna",
        "replay_wrong": "Yanlış Yapılan Sorular ile Tekrar Oyna",
        "back_home": "Anasayfa",
        "howto_title": "Anstion Nasıl Kullanılır?",
        "howto_sections": [
            (
                "1. Soru Havuzları",
                "AppData\\Local\\anstion içindeki .json dosyalarını otomatik görür. Soru Editörü veya Anasayfa kısayollarıyla kolayca yönetebilirsiniz.",
            ),
            (
                "2. Karma Mod ve Çift Dil",
                "Karma Oyunu Başlat ile birden fazla havuzu birleştirin. Editör'den EN/TR çeviri eklerseniz dil değişince sorular da çevrilir.",
            ),
            (
                "3. Puan, Süre ve Gizleme",
                "Her soruya puan ve saniye süresi verin (0 = süresiz). Silmek istemediğiniz soruları Devre Dışı Bırak ile geçici gizleyebilirsiniz.",
            ),
            (
                "4. Güncellik, Yanlış Tekrarı ve Tuşlar",
                "Diskteki dosya değişirse ışık kırmızı yanar. Sonuçta yanlışları tekrar çözebilirsiniz. Tuşlar: A–D / 1–4, Enter, P (duraklat).",
            ),
        ],
        "lang_button": "TÜRKÇE",
    },
}


def ses_cal(tur: str) -> None:
    if winsound is None:
        return

    def _cal() -> None:
        try:
            if tur == "dogru":
                winsound.Beep(880, 110)
            elif tur == "yanlis":
                winsound.Beep(280, 180)
            elif tur == "tik":
                winsound.Beep(740, 70)
            elif tur == "bitis":
                winsound.Beep(660, 100)
                winsound.Beep(880, 140)
        except Exception:
            pass

    threading.Thread(target=_cal, daemon=True).start()


def dosya_adi_temizle(ham_ad: str) -> str:
    temiz = ham_ad.strip()
    if temiz.lower().endswith(".json"):
        temiz = temiz[:-5].strip()
    temiz = re.sub(r'[\\/:*?"<>|]+', "_", temiz)
    return temiz.strip(". ")


def cevirileri_temizle(ham_ceviriler: dict | None) -> dict | None:
    if not isinstance(ham_ceviriler, dict):
        return None
    sonuc: dict[str, dict] = {}
    for dil_kodu in ("en", "tr"):
        blok = ham_ceviriler.get(dil_kodu)
        if not isinstance(blok, dict):
            continue
        soru_tr = str(blok.get("soru", ""))
        siklar_ham = blok.get("siklar", {})
        if not isinstance(siklar_ham, dict):
            siklar_ham = {}
        siklar_tr = {h: str(siklar_ham.get(h, "")) for h in HARFLER}
        dolu_mu = bool(soru_tr.strip()) or any(v.strip() for v in siklar_tr.values())
        if dolu_mu:
            sonuc[dil_kodu] = {"soru": soru_tr, "siklar": siklar_tr}
    return sonuc if sonuc else None


def soru_temel_imzasi(soru_verisi: dict) -> str:
    siklar = soru_verisi.get("siklar", {})
    parcalar = [
        str(soru_verisi.get("soru", "")).strip(),
        str(siklar.get("A", "")).strip(),
        str(siklar.get("B", "")).strip(),
        str(siklar.get("C", "")).strip(),
        str(siklar.get("D", "")).strip(),
    ]
    return json.dumps(parcalar, ensure_ascii=False)


def soru_anahtarlari_uret(liste: list[dict]) -> list[str]:
    sayac: dict[str, int] = {}
    sonuc: list[str] = []
    for madde in liste:
        imza = soru_temel_imzasi(madde)
        tekrar = sayac.get(imza, 0)
        sayac[imza] = tekrar + 1
        sonuc.append(f"{imza}#{tekrar}")
    return sonuc


def _ebeveyn_arkaplan(widget: tk.Misc) -> str:
    ic = getattr(widget, "_card_bg", None)
    if isinstance(ic, str) and ic:
        return ic
    try:
        return str(widget.cget("bg"))
    except Exception:
        return RENK_ARKA_PLAN


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int] | None:
    if not isinstance(hex_color, str):
        return None
    s = hex_color.strip()
    if len(s) == 7 and s.startswith("#"):
        try:
            return int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)
        except ValueError:
            return None
    return None


def _renk_karistir(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, float(t)))
    if t <= 0.0:
        return c1
    if t >= 1.0:
        return c2
    rgb1 = _hex_to_rgb(c1)
    rgb2 = _hex_to_rgb(c2)
    if rgb1 is None or rgb2 is None:
        return c2 if t >= 0.5 else c1
    r = round(rgb1[0] + (rgb2[0] - rgb1[0]) * t)
    g = round(rgb1[1] + (rgb2[1] - rgb1[1]) * t)
    b = round(rgb1[2] + (rgb2[2] - rgb1[2]) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def _ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    return 1.0 - (1.0 - t) ** 3


def _ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def _yuvarlak_dikdortgen_ciz(
    canvas: tk.Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: float,
    fill: str,
    outline: str = "",
    width: int = 0,
) -> None:
    w = x1 - x0
    h = y1 - y0
    if w <= 2 or h <= 2:
        return

    if width > 0 and outline:
        inset = max(0.5, width / 2.0)
        x0 += inset
        y0 += inset
        x1 -= inset
        y1 -= inset
        w = x1 - x0
        h = y1 - y0
        if w <= 2 or h <= 2:
            return

    r = max(1.0, min(float(radius), (w / 2.0) - 0.5, (h / 2.0) - 0.5))
    adim = 14
    noktalar: list[float] = []
    koseler = [
        (x1 - r, y0 + r, -math.pi / 2.0, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2.0),
        (x0 + r, y1 - r, math.pi / 2.0, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, bas, bit in koseler:
        for i in range(adim + 1):
            aci = bas + (bit - bas) * (i / adim)
            noktalar.extend((cx + r * math.cos(aci), cy + r * math.sin(aci)))

    canvas.create_polygon(
        noktalar,
        smooth=False,
        fill=fill,
        outline=outline if (width > 0 and outline) else "",
        width=width if (width > 0 and outline) else 0,
    )


class RoundedCard(tk.Frame):
    """Yuvarlatılmış köşeli minimalist kart/kutu bileşeni."""

    def __init__(
        self,
        master: tk.Misc,
        bg: str | None = None,
        highlightbackground: str | None = None,
        highlightthickness: int = 1,
        radius: int = 14,
        padx: int = 0,
        pady: int = 0,
        **kwargs,
    ) -> None:
        parent_bg = kwargs.pop("parent_bg", None) or _ebeveyn_arkaplan(master)
        self._padx = int(padx)
        self._pady = int(pady)
        super().__init__(
            master,
            bg=parent_bg,
            bd=0,
            highlightthickness=0,
            padx=self._padx,
            pady=self._pady,
            **kwargs,
        )
        self._parent_bg = parent_bg
        self._card_bg = RENK_KART if bg is None else bg
        self._border_color = RENK_KART_KENAR if highlightbackground is None else highlightbackground
        self._border_width = int(highlightthickness)
        self._radius = int(radius)

        self._bg_canvas = tk.Canvas(self, bg=parent_bg, bd=0, highlightthickness=0)
        self._bg_canvas.place(x=-self._padx, y=-self._pady, width=10, height=10)
        tk.Misc.lower(self._bg_canvas)
        super().bind("<Configure>", self._arkaplan_ciz, add="+")

    def _arkaplan_ciz(self, event=None) -> None:
        w = event.width if event is not None and getattr(event, "width", 0) > 2 else self.winfo_width()
        h = event.height if event is not None and getattr(event, "height", 0) > 2 else self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self._bg_canvas.place(x=-self._padx, y=-self._pady, width=w, height=h)
        tk.Misc.lower(self._bg_canvas)
        self._bg_canvas.delete("all")
        self._bg_canvas.configure(bg=self._parent_bg)
        _yuvarlak_dikdortgen_ciz(
            self._bg_canvas,
            1,
            1,
            w - 2,
            h - 2,
            self._radius,
            self._card_bg,
            self._border_color,
            self._border_width,
        )

    def configure(self, cnf=None, **kw):
        if isinstance(cnf, dict):
            kw = {**cnf, **kw}
        yenile = False
        bg_degisti = False
        if "bg" in kw:
            self._card_bg = kw.pop("bg")
            yenile = True
            bg_degisti = True
        if "background" in kw:
            self._card_bg = kw.pop("background")
            yenile = True
            bg_degisti = True
        if "highlightbackground" in kw:
            self._border_color = kw.pop("highlightbackground")
            yenile = True
        if "highlightthickness" in kw:
            self._border_width = int(kw.pop("highlightthickness"))
            yenile = True
        if "radius" in kw:
            self._radius = int(kw.pop("radius"))
            yenile = True
        sonuc = super().configure(**kw) if kw else None
        if bg_degisti:
            for cocuk in self.winfo_children():
                if isinstance(cocuk, RoundedButton):
                    cocuk._parent_bg = self._card_bg
                    cocuk._ciz()
                elif isinstance(cocuk, RoundedCard):
                    cocuk._parent_bg = self._card_bg
                    cocuk._arkaplan_ciz()
        if yenile:
            self._arkaplan_ciz()
        return sonuc

    config = configure

    def cget(self, key: str):
        if key in ("bg", "background"):
            return self._card_bg
        return super().cget(key)

    def __getitem__(self, key: str):
        return self.cget(key)

    def __setitem__(self, key: str, value) -> None:
        self.configure(**{key: value})

    def bind(self, sequence=None, func=None, add=None):
        if sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>") and hasattr(self, "_bg_canvas"):
            self._bg_canvas.bind(sequence, func, add)
        return super().bind(sequence, func, add)


class RoundedButton(tk.Canvas):
    """Yuvarlatılmış köşeli özel buton bileşeni (akıcı geçiş, basma tepkisi ve titreşim destekli)."""

    def __init__(
        self,
        master: tk.Misc,
        text: str = "",
        font=None,
        fg: str | None = None,
        bg: str | None = None,
        activebackground: str | None = None,
        activeforeground: str | None = None,
        disabledforeground: str | None = None,
        relief: str = "flat",
        bd: int = 0,
        padx: int = 14,
        pady: int = 6,
        width: int | None = None,
        anchor: str = "center",
        justify: str = "center",
        wraplength: int = 0,
        highlightbackground: str = "",
        highlightthickness: int = 0,
        state: str = "normal",
        cursor: str = "hand2",
        command=None,
        radius: int = 10,
        parent_bg: str | None = None,
    ) -> None:
        del relief, bd
        p_bg = parent_bg or _ebeveyn_arkaplan(master)
        resolved_fg = RENK_METIN if fg is None else fg
        resolved_bg = RENK_KART if bg is None else bg
        resolved_disabled_fg = RENK_HINT if disabledforeground is None else disabledforeground
        self._parent_bg = p_bg
        self._text = text
        self._font = font or (FONT_ANA, 10, "bold")
        self._fg = resolved_fg
        self._bg = resolved_bg
        self._activebackground = activebackground or resolved_bg
        self._activeforeground = activeforeground or resolved_fg
        self._disabledforeground = resolved_disabled_fg
        self._border_color = highlightbackground
        self._border_width = int(highlightthickness)
        self._state = state
        self._command = command
        self._padx = int(padx)
        self._pady = int(pady)
        self._char_width = width
        self._anchor = anchor
        self._justify = justify
        self._wraplength = int(wraplength)
        self._radius = int(radius)
        self._hovered = False
        self._hover_t = 0.0
        self._hover_after_id: str | None = None
        self._color_after_id: str | None = None
        self._shake_after_id: str | None = None
        self._shake_dx = 0.0
        self._pressed = False
        self._min_h = 28
        self._son_olculen_h: int | None = None

        req_w, req_h = self._boyut_hesapla()
        self._min_h = req_h

        super().__init__(
            master,
            width=req_w,
            height=req_h,
            bg=p_bg,
            bd=0,
            highlightthickness=0,
            cursor=cursor if state == "normal" else "arrow",
        )
        self.bind("<Configure>", self._ciz)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event=None) -> None:
        if event is not None and event.widget is not self:
            return
        for attr in ("_hover_after_id", "_color_after_id", "_shake_after_id"):
            aid = getattr(self, attr, None)
            if aid is not None:
                try:
                    self.after_cancel(aid)
                except Exception:
                    pass
                setattr(self, attr, None)

    def _boyut_hesapla(self) -> tuple[int, int]:
        try:
            f_obj = tkfont.Font(font=self._font)
            line_h = max(14, int(f_obj.metrics("linespace")))
            lines = (self._text or " ").split("\n")
            text_w = max(int(f_obj.measure(satir)) for satir in lines)
            char_w = max(8, int(f_obj.measure("W")))
        except Exception:
            line_h = 18
            lines = (self._text or " ").split("\n")
            text_w = max(len(satir) * 8 for satir in lines)
            char_w = 10

        if self._char_width is not None:
            req_w = max(28, char_w * int(self._char_width) + max(0, self._padx) * 2)
        else:
            req_w = max(28, text_w + self._padx * 2 + 4)
        req_h = max(28, line_h * len(lines) + self._pady * 2 + 4)
        return req_w, req_h

    def _ciz(self, _event=None) -> None:
        if not self.winfo_exists():
            return
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self.delete("all")
        super().configure(bg=self._parent_bg)

        if self._state == "disabled":
            cur_bg = self._bg
            cur_fg = self._disabledforeground
        else:
            t = _ease_out_cubic(self._hover_t)
            cur_bg = _renk_karistir(self._bg, self._activebackground, t)
            cur_fg = _renk_karistir(self._fg, self._activeforeground, t)

        dx = self._shake_dx
        dy = 1.0 if (self._pressed and self._state == "normal") else 0.0

        _yuvarlak_dikdortgen_ciz(
            self,
            1 + dx,
            1 + dy,
            w - 2 + dx,
            h - 2 + dy,
            self._radius,
            cur_bg,
            self._border_color,
            self._border_width,
        )

        if self._anchor == "w":
            wrap_w = max(120, w - self._padx * 2)
            txt_id = self.create_text(
                self._padx + dx,
                (h / 2.0) + dy,
                text=self._text,
                font=self._font,
                fill=cur_fg,
                anchor="w",
                justify="left",
                width=wrap_w,
            )
            bbox = self.bbox(txt_id)
            if bbox:
                needed_h = max(self._min_h, (bbox[3] - bbox[1]) + self._pady * 2 + 4)
                if abs(needed_h - h) > 2 and self._son_olculen_h != needed_h:
                    self._son_olculen_h = needed_h
                    super().configure(height=needed_h)
        else:
            self.create_text(
                (w / 2.0) + dx,
                (h / 2.0) + dy,
                text=self._text,
                font=self._font,
                fill=cur_fg,
                anchor="center",
                justify=self._justify,
                width=self._wraplength if self._wraplength > 0 else 0,
            )

    def _hover_anim_baslat(self, hedef: float) -> None:
        if self._hover_after_id is not None:
            try:
                self.after_cancel(self._hover_after_id)
            except Exception:
                pass
            self._hover_after_id = None

        bas_t = self._hover_t
        if abs(hedef - bas_t) < 0.01:
            self._hover_t = hedef
            self._ciz()
            return

        baslangic = time.monotonic()
        sure = 0.11

        def _adim() -> None:
            self._hover_after_id = None
            if not self.winfo_exists():
                return
            ilerleme = min(1.0, (time.monotonic() - baslangic) / sure)
            self._hover_t = bas_t + (hedef - bas_t) * _ease_out_cubic(ilerleme)
            self._ciz()
            if ilerleme < 1.0:
                self._hover_after_id = self.after(16, _adim)

        _adim()

    def animate_colors(
        self,
        *,
        bg: str | None = None,
        activebackground: str | None = None,
        fg: str | None = None,
        activeforeground: str | None = None,
        highlightbackground: str | None = None,
        highlightthickness: int | None = None,
        duration_ms: int = 190,
    ) -> None:
        if self._color_after_id is not None:
            try:
                self.after_cancel(self._color_after_id)
            except Exception:
                pass
            self._color_after_id = None

        bas_bg = self._bg
        bas_abg = self._activebackground
        bas_fg = self._fg
        bas_afg = self._activeforeground
        bas_brd = self._border_color or bas_bg

        hedef_bg = bas_bg if bg is None else bg
        hedef_abg = hedef_bg if activebackground is None else activebackground
        hedef_fg = bas_fg if fg is None else fg
        hedef_afg = hedef_fg if activeforeground is None else activeforeground
        hedef_brd = self._border_color if highlightbackground is None else highlightbackground

        if highlightthickness is not None:
            self._border_width = int(highlightthickness)

        baslangic = time.monotonic()
        sure = max(0.04, duration_ms / 1000.0)

        def _adim() -> None:
            self._color_after_id = None
            if not self.winfo_exists():
                return
            p = min(1.0, (time.monotonic() - baslangic) / sure)
            e = _ease_out_cubic(p)
            self._bg = _renk_karistir(bas_bg, hedef_bg, e)
            self._activebackground = _renk_karistir(bas_abg, hedef_abg, e)
            self._fg = _renk_karistir(bas_fg, hedef_fg, e)
            self._activeforeground = _renk_karistir(bas_afg, hedef_afg, e)
            self._border_color = _renk_karistir(bas_brd, hedef_brd, e) if hedef_brd else ""
            self._ciz()
            if p < 1.0:
                self._color_after_id = self.after(16, _adim)

        _adim()

    def shake(self, amplitude: float = 8.0, duration_ms: int = 260) -> None:
        if self._shake_after_id is not None:
            try:
                self.after_cancel(self._shake_after_id)
            except Exception:
                pass
            self._shake_after_id = None

        baslangic = time.monotonic()
        sure = max(0.08, duration_ms / 1000.0)

        def _adim() -> None:
            self._shake_after_id = None
            if not self.winfo_exists():
                return
            p = min(1.0, (time.monotonic() - baslangic) / sure)
            if p >= 1.0:
                self._shake_dx = 0.0
                self._ciz()
                return
            sonum = 1.0 - p
            self._shake_dx = math.sin(p * math.pi * 5.0) * amplitude * sonum
            self._ciz()
            self._shake_after_id = self.after(16, _adim)

        _adim()

    def _on_enter(self, _event=None) -> None:
        if self._state == "normal":
            self._hovered = True
            self._hover_anim_baslat(1.0)

    def _on_leave(self, _event=None) -> None:
        self._hovered = False
        self._pressed = False
        self._hover_anim_baslat(0.0)

    def _on_press(self, _event=None) -> None:
        if self._state == "normal":
            self._pressed = True
            self._ciz()

    def _on_release(self, event: tk.Event) -> None:
        basiliydi = self._pressed
        self._pressed = False
        self._ciz()
        if (
            basiliydi
            and self._state == "normal"
            and 0 <= event.x <= self.winfo_width()
            and 0 <= event.y <= self.winfo_height()
            and callable(self._command)
        ):
            self._command()

    def configure(self, cnf=None, **kw):
        if isinstance(cnf, dict):
            kw = {**cnf, **kw}
        canvas_kw: dict = {}
        yenile = False
        boyut_yenile = False

        esleme = {
            "text": "_text",
            "font": "_font",
            "fg": "_fg",
            "foreground": "_fg",
            "bg": "_bg",
            "background": "_bg",
            "activebackground": "_activebackground",
            "activeforeground": "_activeforeground",
            "disabledforeground": "_disabledforeground",
            "highlightbackground": "_border_color",
            "command": "_command",
            "anchor": "_anchor",
            "justify": "_justify",
        }

        for k, v in kw.items():
            if k in esleme:
                setattr(self, esleme[k], v)
                yenile = True
                if k in ("text", "font", "anchor"):
                    boyut_yenile = True
            elif k == "highlightthickness":
                self._border_width = int(v)
                yenile = True
            elif k == "padx":
                self._padx = int(v)
                yenile = True
                boyut_yenile = True
            elif k == "pady":
                self._pady = int(v)
                yenile = True
                boyut_yenile = True
            elif k == "radius":
                self._radius = int(v)
                yenile = True
            elif k == "state":
                self._state = str(v)
                if self._state == "disabled":
                    self._hovered = False
                    self._hover_t = 0.0
                    self._pressed = False
                canvas_kw.setdefault("cursor", "hand2" if self._state == "normal" else "arrow")
                yenile = True
            elif k in ("relief", "bd", "borderwidth"):
                continue
            elif k == "cursor":
                canvas_kw["cursor"] = v
            else:
                canvas_kw[k] = v

        if boyut_yenile:
            self._son_olculen_h = None
            if self._anchor != "w":
                req_w, req_h = self._boyut_hesapla()
                self._min_h = req_h
                canvas_kw.setdefault("width", req_w)
                canvas_kw.setdefault("height", req_h)

        sonuc = super().configure(**canvas_kw) if canvas_kw else None
        if yenile:
            self._ciz()
        return sonuc

    config = configure

    def cget(self, key: str):
        if key in ("bg", "background"):
            return self._bg
        if key in ("fg", "foreground"):
            return self._fg
        if key == "text":
            return self._text
        if key == "state":
            return self._state
        return super().cget(key)

    def __getitem__(self, key: str):
        return self.cget(key)

    def __setitem__(self, key: str, value) -> None:
        self.configure(**{key: value})


class CircleCheckbox(tk.Frame):
    """Yuvarlak onay kutusu bileşeni."""

    def __init__(
        self,
        master: tk.Misc,
        text: str,
        variable: tk.BooleanVar,
        font=None,
        fg: str | None = None,
        bg: str | None = None,
        command=None,
    ) -> None:
        p_bg = bg or _ebeveyn_arkaplan(master)
        resolved_fg = RENK_METIN if fg is None else fg
        super().__init__(master, bg=p_bg, cursor="hand2")
        self._var = variable
        self._command = command
        self._bg = p_bg
        self._fg = resolved_fg

        self._circle = tk.Canvas(
            self,
            width=20,
            height=20,
            bg=p_bg,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self._circle.pack(side="left", padx=(0, 8))

        self._label = tk.Label(
            self,
            text=text,
            font=font or (FONT_ANA, 10),
            fg=resolved_fg,
            bg=p_bg,
            cursor="hand2",
        )
        self._label.pack(side="left")

        for w in (self, self._circle, self._label):
            w.bind("<Button-1>", self._tiklandi)

        self._pop_scale = 1.0
        self._pop_after_id: str | None = None
        self._trace_id = self._var.trace_add("write", lambda *_args: self._degisti())
        self.bind("<Destroy>", self._temizle)
        self._ciz()

    def _temizle(self, event=None) -> None:
        if event is not None and event.widget is not self:
            return
        if self._pop_after_id is not None:
            try:
                self.after_cancel(self._pop_after_id)
            except Exception:
                pass
            self._pop_after_id = None
        try:
            self._var.trace_remove("write", self._trace_id)
        except Exception:
            pass

    def _tiklandi(self, _event=None) -> None:
        self._var.set(not self._var.get())
        if callable(self._command):
            self._command()

    def _degisti(self) -> None:
        if self._pop_after_id is not None:
            try:
                self.after_cancel(self._pop_after_id)
            except Exception:
                pass
            self._pop_after_id = None
        if not self._var.get():
            self._pop_scale = 1.0
            self._ciz()
            return
        baslangic = time.monotonic()
        sure = 0.17

        def _adim() -> None:
            self._pop_after_id = None
            if not self._circle.winfo_exists():
                return
            p = min(1.0, (time.monotonic() - baslangic) / sure)
            self._pop_scale = 0.65 + 0.35 * _ease_out_back(p)
            self._ciz()
            if p < 1.0:
                self._pop_after_id = self.after(16, _adim)

        _adim()

    def _ciz(self) -> None:
        if not self._circle.winfo_exists():
            return
        self._circle.delete("all")
        if self._var.get():
            r = max(4.0, 8.0 * self._pop_scale)
            cx, cy = 10.0, 10.0
            self._circle.create_oval(
                cx - r, cy - r, cx + r, cy + r, fill=RENK_VURGU, outline=RENK_VURGU, width=1
            )
            self._circle.create_line(
                6.0, 10.5, 9.0, 13.5, 14.5, 7.0,
                fill=RENK_BUTON_METIN,
                width=2,
                capstyle="round",
                joinstyle="round",
            )
        else:
            self._circle.create_oval(
                2, 2, 18, 18, fill=RENK_KART, outline=RENK_CHECKBOX_KENAR, width=1.5
            )


class ThemeToggleButton(tk.Canvas):
    """Aydınlık temada siyah güneş, karanlık temada beyaz ay simgesi çizen buton."""

    def __init__(
        self,
        master: tk.Misc,
        tema: str = "light",
        width: int = 34,
        height: int = 30,
        radius: int = 999,
        parent_bg: str | None = None,
        command=None,
    ) -> None:
        p_bg = parent_bg or _ebeveyn_arkaplan(master)
        self._parent_bg = p_bg
        self._tema = tema
        self._radius = int(radius)
        self._command = command
        self._hovered = False
        self._hover_t = 0.0
        self._hover_after_id: str | None = None
        self._pressed = False
        super().__init__(
            master,
            width=width,
            height=height,
            bg=p_bg,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.bind("<Configure>", self._ciz)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event=None) -> None:
        if event is not None and event.widget is not self:
            return
        if self._hover_after_id is not None:
            try:
                self.after_cancel(self._hover_after_id)
            except Exception:
                pass
            self._hover_after_id = None

    def _hover_anim_baslat(self, hedef: float) -> None:
        if self._hover_after_id is not None:
            try:
                self.after_cancel(self._hover_after_id)
            except Exception:
                pass
            self._hover_after_id = None
        bas_t = self._hover_t
        baslangic = time.monotonic()
        sure = 0.11

        def _adim() -> None:
            self._hover_after_id = None
            if not self.winfo_exists():
                return
            p = min(1.0, (time.monotonic() - baslangic) / sure)
            self._hover_t = bas_t + (hedef - bas_t) * _ease_out_cubic(p)
            self._ciz()
            if p < 1.0:
                self._hover_after_id = self.after(16, _adim)

        _adim()

    def _ciz(self, _event=None) -> None:
        if not self.winfo_exists():
            return
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self.delete("all")
        super().configure(bg=self._parent_bg)
        cur_bg = _renk_karistir(RENK_KART, RENK_SIK_HOVER, _ease_out_cubic(self._hover_t))
        dy = 1.0 if self._pressed else 0.0
        _yuvarlak_dikdortgen_ciz(
            self,
            1,
            1 + dy,
            w - 2,
            h - 2 + dy,
            self._radius,
            cur_bg,
            RENK_KART_KENAR,
            1,
        )
        cx = w / 2.0
        cy = (h / 2.0) + dy
        if self._tema == "dark":
            # Karanlık temada beyaz ay
            self.create_oval(
                cx - 6.8, cy - 6.2, cx + 5.8, cy + 6.4,
                fill="#FFFFFF",
                outline="",
            )
            self.create_oval(
                cx - 2.4, cy - 7.6, cx + 8.0, cy + 2.8,
                fill=cur_bg,
                outline="",
            )
        else:
            # Aydınlık temada siyah güneş
            sun_color = "#141413"
            self.create_oval(
                cx - 3.6, cy - 3.6, cx + 3.6, cy + 3.6,
                fill=sun_color,
                outline="",
            )
            for i in range(8):
                aci = i * (math.pi / 4.0)
                x1 = cx + 5.6 * math.cos(aci)
                y1 = cy + 5.6 * math.sin(aci)
                x2 = cx + 7.9 * math.cos(aci)
                y2 = cy + 7.9 * math.sin(aci)
                self.create_line(
                    x1, y1, x2, y2,
                    fill=sun_color,
                    width=1.6,
                    capstyle="round",
                )

    def _on_enter(self, _event=None) -> None:
        self._hovered = True
        self._hover_anim_baslat(1.0)

    def _on_leave(self, _event=None) -> None:
        self._hovered = False
        self._pressed = False
        self._hover_anim_baslat(0.0)

    def _on_press(self, _event=None) -> None:
        self._pressed = True
        self._ciz()

    def _on_release(self, event: tk.Event) -> None:
        basiliydi = self._pressed
        self._pressed = False
        self._ciz()
        if (
            basiliydi
            and 0 <= event.x <= self.winfo_width()
            and 0 <= event.y <= self.winfo_height()
            and callable(self._command)
        ):
            self._command()


class HintEntry(tk.Entry):
    """Metin kutusu boşken şeffaf/soluk ipucu metni gösteren özel Entry bileşeni."""

    def __init__(
        self,
        master: tk.Misc,
        hint: str = "",
        normal_fg: str | None = None,
        hint_fg: str | None = None,
        **kwargs,
    ) -> None:
        resolved_normal = RENK_METIN if normal_fg is None else normal_fg
        resolved_hint = RENK_HINT if hint_fg is None else hint_fg
        super().__init__(master, fg=resolved_normal, **kwargs)
        self._hint = hint
        self._normal_fg = resolved_normal
        self._hint_fg = resolved_hint
        self._has_hint = False

        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)

    def _ipucu_goster(self) -> None:
        self.delete(0, "end")
        if self._hint:
            self.insert(0, self._hint)
            self.configure(fg=self._hint_fg)
            self._has_hint = True
        else:
            self.configure(fg=self._normal_fg)
            self._has_hint = False

    def _on_focus_in(self, _event: tk.Event) -> None:
        if self._has_hint:
            self.delete(0, "end")
            self.configure(fg=self._normal_fg)
            self._has_hint = False

    def _on_focus_out(self, _event: tk.Event) -> None:
        if not self.get():
            self._ipucu_goster()

    def set_hint(self, new_hint: str) -> None:
        mevcut_deger = self.get_value()
        self._hint = new_hint
        self.set_value(mevcut_deger)

    def set_value(self, text: str) -> None:
        self.delete(0, "end")
        if text:
            self.insert(0, text)
            self.configure(fg=self._normal_fg)
            self._has_hint = False
        else:
            self._ipucu_goster()

    def get_value(self) -> str:
        if self._has_hint:
            return ""
        return self.get()


class AnstionOyunu:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Anstion")
        self.root.geometry("960x700")
        self.root.minsize(800, 600)
        self._fontlari_ayarla()
        self._uygulama_ikonunu_ayarla()

        self.base_dir = get_data_dir()
        self.ayar_yolu = self.base_dir / AYAR_DOSYA_ADI
        self.devre_disi_haritasi: dict[str, set[str]] = {}
        self.dil, self.tema = self._ayarlari_yukle()
        self._temayi_uygula(self.tema)

        self.havuz_yollari: list[Path] = []
        self.aktif_json_yolu: Path | None = None
        self.yuklenen_ham_icerik: str = ""
        self.havuz_guncel: bool = False

        self.tum_sorular: list[dict] = []
        self.aktif_sorular: list[dict] = []
        self.yanlis_sorular: list[dict] = []
        self.soru_gecmisi: list[dict] = []
        self.son_oyun_modu: str = "tekli"
        self.son_karma_havuzlari: list[Path] = []
        self.son_yanlis_kaynak: list[dict] = []

        self.soru_indeksi = 0
        self.puan = 0
        self.dogru_sayisi = 0
        self.seri = 0
        self.en_yuksek_seri = 0
        self.cevaplandi = False
        self.secilen_sik: str | None = None
        self.sure_doldu_durumu = False
        self.kalan_sure = 0
        self.sayac_duraklatildi = False
        self.oyun_duraklatildi = False
        self.karistir_var = tk.BooleanVar(value=False)

        self.sayac_after_id: str | None = None
        self.dosya_izleme_after_id: str | None = None
        self._ekran_anim_after_ids: list[str] = []
        self._son_ilerleme_orani: float = 0.0
        self.aktif_ekran = "anasayfa"
        self.aktif_modal: tk.Frame | None = None

        self.sik_butonlari: dict[str, RoundedButton] = {}
        self.sik_cerceveleri: dict[str, RoundedButton] = {}
        self.sure_etiketi: tk.Label | None = None
        self.sure_cerceve: RoundedCard | None = None
        self.isik_canvas: tk.Canvas | None = None
        self.isik_yazi: tk.Label | None = None
        self.tema_buton: ThemeToggleButton | None = None
        self.dil_buton: RoundedButton | None = None
        self.duraklat_buton: RoundedButton | None = None
        self.duraklat_overlay: tk.Frame | None = None
        self.oyun_icerik_alani: tk.Frame | None = None

        self.editor_satirlari: list[dict] = []
        self.editor_canvas: tk.Canvas | None = None

        self.ana_cerceve = tk.Frame(self.root, bg=RENK_ARKA_PLAN)
        self.ana_cerceve.pack(fill="both", expand=True, padx=28, pady=(20, 22))

        self.root.bind("<Key>", self._klavye_dinle)
        self.havuzlari_tara()
        self.sorulari_yukle(sessiz=True)
        self.baslangic_ekrani_ciz()
        self._dosya_izlemeyi_baslat()

    def t(self, anahtar: str):
        return METINLER[self.dil][anahtar]

    # ======================== SİMGE & KALICI AYARLAR ========================

    def _fontlari_ayarla(self) -> None:
        global FONT_BASLIK, FONT_ANA
        try:
            mevcut = set(tkfont.families(self.root))
        except Exception:
            mevcut = set()
        FONT_BASLIK = "Outfit" if "Outfit" in mevcut else "Segoe UI"
        FONT_ANA = "Quicksand" if "Quicksand" in mevcut else "Segoe UI"

    def _uygulama_ikonunu_ayarla(self) -> None:
        try:
            ikon_yolu = get_bundled_icon_path()
            if ikon_yolu is not None:
                self.root.iconbitmap(default=str(ikon_yolu))
            elif os.name == "nt" and getattr(sys, "frozen", False):
                self.root.iconbitmap(default=sys.executable)
        except Exception:
            pass

    def _temayi_uygula(self, tema: str) -> None:
        self.tema = tema if tema in ("light", "dark") else "light"
        _tema_paletini_guncelle(self.tema)
        self.root.configure(bg=RENK_ARKA_PLAN)
        if hasattr(self, "ana_cerceve") and self.ana_cerceve.winfo_exists():
            self.ana_cerceve.configure(bg=RENK_ARKA_PLAN)

    def _ayarlari_yukle(self) -> tuple[str, str]:
        dil_secimi = "en"
        tema_secimi = "light"
        try:
            if self.ayar_yolu.exists():
                veri = json.loads(self.ayar_yolu.read_text(encoding="utf-8"))
                secili = veri.get("dil")
                if secili in ("en", "tr"):
                    dil_secimi = secili
                secili_tema = veri.get("tema")
                if secili_tema in ("light", "dark"):
                    tema_secimi = secili_tema
                ham_devre_disi = veri.get("devre_disi_sorular")
                if isinstance(ham_devre_disi, dict):
                    yuklenen: dict[str, set[str]] = {}
                    for dosya_adi, anahtar_listesi in ham_devre_disi.items():
                        if isinstance(dosya_adi, str) and isinstance(anahtar_listesi, list):
                            temiz_kume = {str(x) for x in anahtar_listesi if isinstance(x, str)}
                            if temiz_kume:
                                yuklenen[dosya_adi] = temiz_kume
                    self.devre_disi_haritasi = yuklenen
        except Exception:
            pass
        return dil_secimi, tema_secimi

    def _ayarlari_kaydet(self) -> None:
        try:
            temiz_harita = {
                dosya_adi: sorted(anahtarlar)
                for dosya_adi, anahtarlar in self.devre_disi_haritasi.items()
                if anahtarlar
            }
            self.ayar_yolu.write_text(
                json.dumps(
                    {
                        "dil": self.dil,
                        "tema": self.tema,
                        "devre_disi_sorular": temiz_harita,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass

    def _havuzun_aktif_sorulari(self, yol: Path, sorular: list[dict]) -> list[dict]:
        devre_disi_kumesi = self.devre_disi_haritasi.get(yol.name, set())
        if not devre_disi_kumesi:
            return list(sorular)
        anahtarlar = soru_anahtarlari_uret(sorular)
        return [
            soru
            for soru, anahtar in zip(sorular, anahtarlar)
            if anahtar not in devre_disi_kumesi
        ]

    def _aktif_sorulari_getir(self) -> list[dict]:
        if self.aktif_json_yolu is None:
            return []
        return self._havuzun_aktif_sorulari(self.aktif_json_yolu, self.tum_sorular)

    # ======================== UYGULAMA İÇİ MODALLAR ========================

    def _kart_yukari_kaydir(
        self,
        widget: tk.Widget,
        bas_rely: float = 0.54,
        bit_rely: float = 0.50,
        sure_ms: int = 190,
        width: int | None = None,
    ) -> None:
        place_kw: dict = {"relx": 0.5, "rely": bas_rely, "anchor": "center"}
        if width is not None:
            place_kw["width"] = width
        widget.place(**place_kw)

        baslangic = time.monotonic()
        sure = max(0.05, sure_ms / 1000.0)
        aid_holder: list[str | None] = [None]

        def _temizle(_event=None) -> None:
            if aid_holder[0] is not None:
                try:
                    self.root.after_cancel(aid_holder[0])
                except Exception:
                    pass
                aid_holder[0] = None

        widget.bind("<Destroy>", _temizle, add="+")

        def _adim() -> None:
            aid_holder[0] = None
            if not widget.winfo_exists():
                return
            p = min(1.0, (time.monotonic() - baslangic) / sure)
            e = _ease_out_cubic(p)
            cur_rely = bas_rely + (bit_rely - bas_rely) * e
            widget.place_configure(rely=cur_rely)
            if p < 1.0:
                aid_holder[0] = self.root.after(16, _adim)

        _adim()

    def _modali_kapat(self) -> None:
        if self.aktif_modal is not None:
            try:
                self.aktif_modal.destroy()
            except Exception:
                pass
            self.aktif_modal = None
        self.sayac_duraklatildi = False

    def _bilgi_modali(self, baslik: str, mesaj: str, vurgu_renk: str | None = None) -> None:
        self._modali_kapat()
        vurgu = RENK_VURGU if vurgu_renk is None else vurgu_renk

        overlay = tk.Frame(self.root, bg=RENK_MODAL_ARKA)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.aktif_modal = overlay

        kutu = RoundedCard(
            overlay,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=28,
            pady=24,
        )
        self._kart_yukari_kaydir(kutu, bas_rely=0.54, bit_rely=0.50, sure_ms=190, width=440)

        tk.Frame(kutu, bg=vurgu, height=3).pack(fill="x", pady=(0, 14))

        tk.Label(
            kutu,
            text=baslik,
            font=(FONT_ANA, 14, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            kutu,
            text=mesaj,
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            wraplength=384,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(8, 20))

        buton_satir = tk.Frame(kutu, bg=RENK_KART)
        buton_satir.pack(fill="x")

        if vurgu == RENK_DOGRU:
            ok_fg = RENK_DOGRU_BUTON_METIN
        elif vurgu == RENK_YANLIS:
            ok_fg = RENK_YANLIS_BUTON_METIN
        else:
            ok_fg = RENK_BUTON_METIN
        ok_btn = RoundedButton(
            buton_satir,
            text=self.t("modal_ok"),
            font=(FONT_ANA, 10, "bold"),
            fg=ok_fg,
            bg=vurgu,
            activebackground=RENK_VURGU_HOVER if vurgu == RENK_VURGU else vurgu,
            activeforeground=ok_fg,
            padx=20,
            pady=8,
            radius=10,
            cursor="hand2",
            command=self._modali_kapat,
        )
        ok_btn.pack(side="right")
        ok_btn.focus_set()

        ok_btn.bind("<Return>", lambda _e: self._modali_kapat())
        ok_btn.bind("<Escape>", lambda _e: self._modali_kapat())
        overlay.bind("<Escape>", lambda _e: self._modali_kapat())

    def _onay_modali(
        self,
        baslik: str,
        mesaj: str,
        onay_metni: str,
        on_onay,
        tehlikeli: bool = False,
        on_iptal=None,
    ) -> None:
        self._modali_kapat()
        if self.aktif_ekran == "oyun":
            self.sayac_duraklatildi = True

        overlay = tk.Frame(self.root, bg=RENK_MODAL_ARKA)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.aktif_modal = overlay

        kutu = RoundedCard(
            overlay,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=28,
            pady=24,
        )
        self._kart_yukari_kaydir(kutu, bas_rely=0.54, bit_rely=0.50, sure_ms=190, width=460)

        vurgu = RENK_YANLIS if tehlikeli else RENK_VURGU
        tk.Frame(kutu, bg=vurgu, height=3).pack(fill="x", pady=(0, 14))

        tk.Label(
            kutu,
            text=baslik,
            font=(FONT_ANA, 14, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            kutu,
            text=mesaj,
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            wraplength=404,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(8, 22))

        buton_satir = tk.Frame(kutu, bg=RENK_KART)
        buton_satir.pack(fill="x")

        def _iptal(_event=None) -> None:
            self._modali_kapat()
            if on_iptal is not None:
                on_iptal()

        def _onayla(_event=None) -> None:
            self._modali_kapat()
            on_onay()

        onay_btn = RoundedButton(
            buton_satir,
            text=onay_metni,
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_YANLIS_BUTON_METIN if tehlikeli else RENK_BUTON_METIN,
            bg=RENK_YANLIS if tehlikeli else RENK_VURGU,
            activebackground=RENK_YANLIS_HOVER if tehlikeli else RENK_VURGU_HOVER,
            activeforeground=RENK_YANLIS_BUTON_METIN if tehlikeli else RENK_BUTON_METIN,
            padx=18,
            pady=8,
            radius=10,
            cursor="hand2",
            command=_onayla,
        )
        onay_btn.pack(side="right")

        iptal_btn = RoundedButton(
            buton_satir,
            text=self.t("modal_cancel"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_SIK,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            padx=18,
            pady=8,
            radius=10,
            cursor="hand2",
            command=_iptal,
        )
        iptal_btn.pack(side="right", padx=(0, 10))
        iptal_btn.focus_set()

        iptal_btn.bind("<Escape>", _iptal)
        iptal_btn.bind("<Return>", _iptal)
        onay_btn.bind("<Escape>", _iptal)
        onay_btn.bind("<Return>", _onayla)
        overlay.bind("<Escape>", _iptal)

    def _girdi_modali(
        self,
        baslik: str,
        mesaj: str,
        onay_metni: str,
        on_gonder,
        baslangic_degeri: str = "",
        uzanti_etiketi: str = ".json",
    ) -> None:
        self._modali_kapat()

        overlay = tk.Frame(self.root, bg=RENK_MODAL_ARKA)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.aktif_modal = overlay

        kutu = RoundedCard(
            overlay,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=28,
            pady=24,
        )
        self._kart_yukari_kaydir(kutu, bas_rely=0.54, bit_rely=0.50, sure_ms=190, width=460)

        tk.Frame(kutu, bg=RENK_VURGU, height=3).pack(fill="x", pady=(0, 14))

        tk.Label(
            kutu,
            text=baslik,
            font=(FONT_ANA, 14, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            kutu,
            text=mesaj,
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            wraplength=404,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(8, 14))

        girdi_cerceve = RoundedCard(
            kutu,
            bg=RENK_ARKA_PLAN,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=10,
            padx=12,
            pady=8,
        )
        girdi_cerceve.pack(fill="x")

        girdi = tk.Entry(
            girdi_cerceve,
            font=(FONT_ANA, 11),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=0,
        )
        girdi.pack(side="left", fill="x", expand=True)
        if baslangic_degeri:
            girdi.insert(0, baslangic_degeri)
            girdi.select_range(0, "end")

        if uzanti_etiketi:
            tk.Label(
                girdi_cerceve,
                text=uzanti_etiketi,
                font=(FONT_ANA, 10),
                fg=RENK_METIN_IKINCIL,
                bg=RENK_ARKA_PLAN,
            ).pack(side="right", padx=(6, 0))

        hata_etiketi = tk.Label(
            kutu,
            text="",
            font=(FONT_ANA, 9),
            fg=RENK_YANLIS_METIN,
            bg=RENK_KART,
            anchor="w",
        )
        hata_etiketi.pack(fill="x", pady=(6, 12))

        buton_satir = tk.Frame(kutu, bg=RENK_KART)
        buton_satir.pack(fill="x")

        def _gonder(_event=None) -> None:
            hata_mesaji = on_gonder(girdi.get())
            if hata_mesaji:
                hata_etiketi.configure(text=hata_mesaji)
            else:
                self._modali_kapat()

        RoundedButton(
            buton_satir,
            text=onay_metni,
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=18,
            pady=8,
            radius=10,
            cursor="hand2",
            command=_gonder,
        ).pack(side="right")

        RoundedButton(
            buton_satir,
            text=self.t("modal_cancel"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_SIK,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            padx=18,
            pady=8,
            radius=10,
            cursor="hand2",
            command=self._modali_kapat,
        ).pack(side="right", padx=(0, 10))

        girdi.focus_set()
        girdi.bind("<Return>", _gonder)
        girdi.bind("<Escape>", lambda _e: self._modali_kapat())
        overlay.bind("<Escape>", lambda _e: self._modali_kapat())

    # ======================== HAVUZ & DOSYA YÖNETİMİ ========================

    def havuzlari_tara(self) -> None:
        self.base_dir.mkdir(parents=True, exist_ok=True)
        bulunan = sorted(
            [p for p in self.base_dir.glob("*.json") if p.is_file()],
            key=lambda p: (0 if p.name.lower() == VARSAYILAN_DOSYA else 1, p.stem.lower()),
        )
        self.havuz_yollari = bulunan
        if not bulunan:
            self.aktif_json_yolu = None
            return

        mevcut_adlar = {p.resolve() for p in self.havuz_yollari}
        if self.aktif_json_yolu is None or self.aktif_json_yolu.resolve() not in mevcut_adlar:
            self.aktif_json_yolu = self.havuz_yollari[0]

    def _yolu_ac(self, hedef: Path) -> None:
        try:
            if not hedef.exists():
                self.base_dir.mkdir(parents=True, exist_ok=True)
                self.havuzlari_tara()
            if os.name == "nt":
                os.startfile(str(hedef))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(hedef)])
            else:
                subprocess.Popen(["xdg-open", str(hedef)])
        except Exception as hata:
            self._bilgi_modali(
                self.t("open_err_title"),
                f"{hedef}:\n{hata}",
                RENK_YANLIS,
            )

    def _aktif_dosyayi_ac(self) -> None:
        if self.aktif_json_yolu is None or not self.aktif_json_yolu.exists():
            return
        self._yolu_ac(self.aktif_json_yolu)

    def _veri_klasorunu_ac(self) -> None:
        self._yolu_ac(self.base_dir)

    def _dosyadan_sorulari_oku(self, yol: Path) -> tuple[list[dict], str]:
        icerik = yol.read_text(encoding="utf-8")
        veri = json.loads(icerik)
        if not isinstance(veri, list):
            raise ValueError("JSON root must be an array ([...]).")

        dogrulanmis: list[dict] = []
        for idx, madde in enumerate(veri, start=1):
            if not isinstance(madde, dict):
                raise ValueError(f"Item #{idx} must be a JSON object ({{...}}).")
            soru_metni = str(madde.get("soru", "")).strip()
            siklar = madde.get("siklar", {})
            dogru = str(madde.get("dogru", "")).strip().upper()
            puan = int(madde.get("puan", 10))
            sure = int(madde.get("sure", 0))
            ceviriler = cevirileri_temizle(madde.get("ceviriler"))

            if not soru_metni:
                raise ValueError(f"Question #{idx} text cannot be empty.")
            if not isinstance(siklar, dict) or not all(k in siklar for k in HARFLER):
                raise ValueError(f"Question #{idx} must include A, B, C, and D options.")
            if dogru not in HARFLER:
                raise ValueError(f"Question #{idx} 'dogru' must be A, B, C, or D.")

            kayit = {
                "soru": soru_metni,
                "siklar": {k: str(siklar[k]) for k in HARFLER},
                "dogru": dogru,
                "puan": max(1, puan),
                "sure": max(0, sure),
            }
            if ceviriler:
                kayit["ceviriler"] = ceviriler
            dogrulanmis.append(kayit)

        return dogrulanmis, icerik

    def sorulari_yukle(self, sessiz: bool = False) -> bool:
        if self.aktif_json_yolu is None or not self.aktif_json_yolu.exists():
            self.havuzlari_tara()
        if self.aktif_json_yolu is None or not self.aktif_json_yolu.exists():
            self.tum_sorular = []
            self.yuklenen_ham_icerik = ""
            self.havuz_guncel = False
            return False

        try:
            dogrulanmis, icerik = self._dosyadan_sorulari_oku(self.aktif_json_yolu)
            self.tum_sorular = dogrulanmis
            self.yuklenen_ham_icerik = icerik
            self.havuz_guncel = True
            return True
        except Exception as hata:
            if not sessiz:
                self._bilgi_modali(
                    self.t("json_err_title"),
                    f"{self.aktif_json_yolu.name}:\n\n{hata}",
                    RENK_YANLIS,
                )
            return False

    def sorulari_kaydet_json(self, liste: list[dict]) -> bool:
        if self.aktif_json_yolu is None:
            return False
        try:
            temiz_liste = []
            for madde in liste:
                kayit = {
                    "soru": madde["soru"],
                    "siklar": {h: madde["siklar"][h] for h in HARFLER},
                    "dogru": madde["dogru"],
                    "puan": madde["puan"],
                    "sure": madde.get("sure", 0),
                }
                temiz_cev = cevirileri_temizle(madde.get("ceviriler"))
                if temiz_cev:
                    kayit["ceviriler"] = temiz_cev
                temiz_liste.append(kayit)

            icerik = json.dumps(temiz_liste, ensure_ascii=False, indent=2)
            self.aktif_json_yolu.write_text(icerik, encoding="utf-8")
            self.tum_sorular = temiz_liste
            self.yuklenen_ham_icerik = icerik
            self.havuz_guncel = True
            return True
        except OSError as hata:
            self._bilgi_modali(
                self.t("file_err_title"),
                f"{self.aktif_json_yolu.name}:\n{hata}",
                RENK_YANLIS,
            )
            return False

    def _dosya_izlemeyi_baslat(self) -> None:
        self._dosya_degisimi_kontrol()

    def _dosya_degisimi_kontrol(self) -> None:
        if self.aktif_ekran in ("anasayfa", "editor") and self.aktif_modal is None:
            eski_adlar = [p.name for p in self.havuz_yollari]
            eski_aktif = self.aktif_json_yolu.name if self.aktif_json_yolu is not None else None
            self.havuzlari_tara()
            yeni_adlar = [p.name for p in self.havuz_yollari]
            yeni_aktif = self.aktif_json_yolu.name if self.aktif_json_yolu is not None else None

            havuzlar_degisti = eski_adlar != yeni_adlar or eski_aktif != yeni_aktif
            if havuzlar_degisti:
                if self.aktif_json_yolu is None:
                    self.tum_sorular = []
                    self.yuklenen_ham_icerik = ""
                    self.havuz_guncel = False
                elif eski_aktif is None or eski_aktif != yeni_aktif:
                    self.sorulari_yukle(sessiz=True)

                if self.aktif_ekran == "anasayfa":
                    self.baslangic_ekrani_ciz()
                elif self.aktif_ekran == "editor" and (
                    eski_aktif is None or yeni_aktif is None or eski_aktif != yeni_aktif
                ):
                    self.editor_ekrani_ciz()

            if self.aktif_json_yolu is None or not self.havuz_yollari:
                guncel_mi = False
            else:
                try:
                    if self.aktif_json_yolu.exists():
                        disk_icerik = self.aktif_json_yolu.read_text(encoding="utf-8")
                        guncel_mi = disk_icerik == self.yuklenen_ham_icerik
                    else:
                        guncel_mi = False
                except OSError:
                    guncel_mi = False

            if havuzlar_degisti or guncel_mi != self.havuz_guncel:
                self.havuz_guncel = guncel_mi
                self._isik_gorselini_guncelle()

        self.dosya_izleme_after_id = self.root.after(1000, self._dosya_degisimi_kontrol)

    def _isik_gorselini_guncelle(self) -> None:
        tum_devre_disi = (
            self.aktif_json_yolu is not None
            and len(self.tum_sorular) > 0
            and len(self._aktif_sorulari_getir()) == 0
        )
        if self.aktif_json_yolu is None or not self.havuz_yollari:
            renk = RENK_YANLIS
            yazi_renk = RENK_YANLIS_METIN
            halo = RENK_YANLIS_HALO
            metin = self.t("pool_empty_folder")
        elif tum_devre_disi:
            renk = RENK_YANLIS
            yazi_renk = RENK_YANLIS_METIN
            halo = RENK_YANLIS_HALO
            metin = self.t("pool_questions_inactive")
        elif self.havuz_guncel:
            renk = RENK_DOGRU
            yazi_renk = RENK_DOGRU
            halo = RENK_DOGRU_HALO
            metin = self.t("pool_synced")
        else:
            renk = RENK_YANLIS
            yazi_renk = RENK_YANLIS_METIN
            halo = RENK_YANLIS_HALO
            metin = self.t("pool_outdated")

        if self.isik_canvas is not None and self.isik_canvas.winfo_exists():
            self.isik_canvas.delete("all")
            self.isik_canvas.create_oval(1, 1, 15, 15, fill=halo, outline="")
            self.isik_canvas.create_oval(4, 4, 12, 12, fill=renk, outline="")
        if self.isik_yazi is not None and self.isik_yazi.winfo_exists():
            self.isik_yazi.configure(text=metin, fg=yazi_renk)

    def _havuz_degistir_ad_ile(self, secilen_ad_uzantisiz: str) -> None:
        for p in self.havuz_yollari:
            if p.stem == secilen_ad_uzantisiz:
                self.aktif_json_yolu = p
                self.sorulari_yukle(sessiz=False)
                if self.aktif_ekran == "editor":
                    self.editor_ekrani_ciz()
                else:
                    self.baslangic_ekrani_ciz()
                break

    # ======================== DİL & YERELLEŞTİRME ========================

    def _soru_yerellestir(self, soru_verisi: dict) -> tuple[str, dict[str, str]]:
        ceviriler = soru_verisi.get("ceviriler", {})
        blok = ceviriler.get(self.dil) if isinstance(ceviriler, dict) else None
        baz_soru = soru_verisi["soru"]
        baz_siklar = soru_verisi["siklar"]

        if not isinstance(blok, dict):
            return baz_soru, dict(baz_siklar)

        soru_metni = str(blok.get("soru", "")).strip() or baz_soru
        blok_siklar = blok.get("siklar", {}) if isinstance(blok.get("siklar"), dict) else {}
        siklar_metni = {
            h: (str(blok_siklar.get(h, "")).strip() or baz_siklar[h])
            for h in HARFLER
        }
        return soru_metni, siklar_metni

    def _havuz_menusu_ac(self, buton: RoundedButton) -> None:
        if not self.havuz_yollari:
            return
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=RENK_KART,
            fg=RENK_METIN,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            bd=1,
            font=(FONT_ANA, 10, "bold"),
        )
        for yol in self.havuz_yollari:
            secili = self.aktif_json_yolu is not None and yol == self.aktif_json_yolu
            menu.add_command(
                label=("✓ " if secili else "   ") + yol.stem,
                command=lambda ad=yol.stem: self._havuz_degistir_ad_ile(ad),
            )
        x = buton.winfo_rootx()
        y = buton.winfo_rooty() + buton.winfo_height() + 4
        menu.tk_popup(x, y)

    def _dil_menusu_ac(self) -> None:
        if self.dil_buton is None or not self.dil_buton.winfo_exists():
            return
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=RENK_KART,
            fg=RENK_METIN,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_VURGU,
            bd=1,
            font=(FONT_ANA, 9, "bold"),
        )
        menu.add_command(
            label=("✓ " if self.dil == "en" else "   ") + "ENGLISH",
            command=lambda: self._dil_degistir("en"),
        )
        menu.add_command(
            label=("✓ " if self.dil == "tr" else "   ") + "TÜRKÇE",
            command=lambda: self._dil_degistir("tr"),
        )
        x = self.dil_buton.winfo_rootx()
        y = self.dil_buton.winfo_rooty() + self.dil_buton.winfo_height() + 4
        menu.tk_popup(x, y)

    def _aktif_ekrani_yeniden_ciz(self) -> None:
        if self.aktif_ekran == "anasayfa":
            self.baslangic_ekrani_ciz()
        elif self.aktif_ekran == "editor":
            taslak = self._editor_verilerini_topla(gecici_durumu_koru=True)
            self.editor_ekrani_ciz(taslak)
        elif self.aktif_ekran == "howto":
            self.nasil_kullanilir_ekrani_ciz()
        elif self.aktif_ekran == "oyun":
            self.soru_ekrani_ciz(sureyi_koru=True)
        elif self.aktif_ekran == "bitis":
            self.bitis_ekrani_ciz()

    def _dil_degistir(self, yeni_dil: str) -> None:
        if yeni_dil == self.dil:
            return
        self.dil = yeni_dil
        self._ayarlari_kaydet()
        self._aktif_ekrani_yeniden_ciz()

    def _temayi_degistir(self) -> None:
        yeni_tema = "dark" if self.tema == "light" else "light"
        self._temayi_uygula(yeni_tema)
        self._ayarlari_kaydet()
        self._aktif_ekrani_yeniden_ciz()

    def _zamanlayicilari_iptal_et(self) -> None:
        if self.sayac_after_id is not None:
            try:
                self.root.after_cancel(self.sayac_after_id)
            except Exception:
                pass
            self.sayac_after_id = None
        for aid in self._ekran_anim_after_ids:
            try:
                self.root.after_cancel(aid)
            except Exception:
                pass
        self._ekran_anim_after_ids.clear()

    def ekrani_temizle(self) -> None:
        self._zamanlayicilari_iptal_et()
        self._modali_kapat()
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")
        self.editor_canvas = None
        self.sure_etiketi = None
        self.isik_canvas = None
        self.isik_yazi = None
        self.tema_buton = None
        self.dil_buton = None
        self.duraklat_buton = None
        self.duraklat_overlay = None
        self.oyun_icerik_alani = None

        for widget in self.ana_cerceve.winfo_children():
            widget.destroy()
        self.sik_butonlari.clear()
        self.sik_cerceveleri.clear()

    def _logo_rozet_ekle(
        self, parent: tk.Misc, boyut: int = 26, bg: str | None = None
    ) -> tk.Canvas:
        resolved_bg = RENK_ARKA_PLAN if bg is None else bg
        c = tk.Canvas(
            parent,
            width=boyut,
            height=boyut,
            bg=resolved_bg,
            bd=0,
            highlightthickness=0,
        )
        _yuvarlak_dikdortgen_ciz(
            c,
            1,
            1,
            boyut - 2,
            boyut - 2,
            max(4.0, boyut * 0.28),
            RENK_VURGU,
            "",
            0,
        )
        olcek = boyut / 64.0
        kalin = max(2.0, 6.2 * olcek)
        c.create_line(
            20.0 * olcek,
            47.0 * olcek,
            32.0 * olcek,
            17.0 * olcek,
            44.0 * olcek,
            47.0 * olcek,
            fill=RENK_BUTON_METIN,
            width=kalin,
            capstyle="round",
            joinstyle="round",
        )
        c.create_line(
            23.8 * olcek,
            37.5 * olcek,
            40.2 * olcek,
            37.5 * olcek,
            fill=RENK_BUTON_METIN,
            width=max(1.8, 5.2 * olcek),
            capstyle="round",
        )
        return c

    def _akici_kaydirma_bagla(
        self, canvas: tk.Canvas, sadece_modalsiz: bool = False
    ):
        durum: dict[str, float | str | None] = {"hedef": None, "after_id": None}

        def _olculer() -> tuple[float, float, float]:
            try:
                sr = canvas.cget("scrollregion")
                parcalar = str(sr).split()
                if len(parcalar) == 4:
                    toplam_h = float(parcalar[3]) - float(parcalar[1])
                else:
                    bbox = canvas.bbox("all")
                    toplam_h = float(bbox[3] - bbox[1]) if bbox else 0.0
            except Exception:
                toplam_h = 0.0
            gorunen_h = float(max(1, canvas.winfo_height()))
            if toplam_h <= gorunen_h + 1.0:
                return toplam_h, gorunen_h, 0.0
            return toplam_h, gorunen_h, max(0.0, 1.0 - gorunen_h / toplam_h)

        def _adim() -> None:
            durum["after_id"] = None
            if not canvas.winfo_exists():
                return
            if sadece_modalsiz and self.aktif_modal is not None:
                durum["hedef"] = None
                return
            toplam_h, _gorunen_h, max_ust = _olculer()
            if max_ust <= 0.0 or durum["hedef"] is None:
                durum["hedef"] = None
                return
            hedef = min(max_ust, max(0.0, float(durum["hedef"])))
            mevcut = float(canvas.yview()[0])
            fark = hedef - mevcut
            if abs(fark) * toplam_h <= 0.6:
                canvas.yview_moveto(hedef)
                durum["hedef"] = None
                return
            yeni = mevcut + fark * 0.18
            canvas.yview_moveto(min(max_ust, max(0.0, yeni)))
            durum["after_id"] = self.root.after(12, _adim)

        def _tekerlek(event: tk.Event) -> None:
            if not canvas.winfo_exists():
                return
            if sadece_modalsiz and self.aktif_modal is not None:
                return
            toplam_h, _gorunen_h, max_ust = _olculer()
            if max_ust <= 0.0 or toplam_h <= 0.0:
                return

            if getattr(event, "num", None) == 4:
                tik = -1.0
            elif getattr(event, "num", None) == 5:
                tik = 1.0
            else:
                delta = getattr(event, "delta", 0)
                if delta == 0:
                    return
                tik = -delta / 120.0

            adim_oran = (tik * 72.0) / toplam_h
            if durum["after_id"] is None or durum["hedef"] is None:
                baz = float(canvas.yview()[0])
            else:
                baz = float(durum["hedef"])
            durum["hedef"] = min(max_ust, max(0.0, baz + adim_oran))
            if durum["after_id"] is None:
                durum["after_id"] = self.root.after(12, _adim)

        def _temizle(_event=None) -> None:
            aid = durum.get("after_id")
            if aid is not None:
                try:
                    self.root.after_cancel(str(aid))
                except Exception:
                    pass
                durum["after_id"] = None

        canvas.bind("<Destroy>", _temizle, add="+")
        return _tekerlek

    def _ust_bar_ciz(self, aktif_sekme: str) -> None:
        ust_kapsayici = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        ust_kapsayici.pack(fill="x", pady=(0, 22))

        ust_bar = tk.Frame(ust_kapsayici, bg=RENK_ARKA_PLAN)
        ust_bar.pack(fill="x", pady=(0, 10))

        marka_kutu = tk.Frame(ust_bar, bg=RENK_ARKA_PLAN)
        marka_kutu.pack(side="left")
        self._logo_rozet_ekle(marka_kutu, boyut=24, bg=RENK_ARKA_PLAN).pack(
            side="left", padx=(0, 8)
        )
        tk.Label(
            marka_kutu,
            text="Anstion",
            font=(FONT_BASLIK, 15, "bold"),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(side="left")

        sekmeler = tk.Frame(ust_bar, bg=RENK_ARKA_PLAN)
        sekmeler.pack(side="left", padx=(28, 0))

        buton_tanimlari = [
            ("anasayfa", self.t("nav_home"), self.baslangic_ekrani_ciz),
            ("editor", self.t("nav_editor"), lambda: self.editor_ekrani_ciz()),
            ("howto", self.t("nav_howto"), self.nasil_kullanilir_ekrani_ciz),
        ]

        for kod, etiket, komut in buton_tanimlari:
            aktif_mi = aktif_sekme == kod
            RoundedButton(
                sekmeler,
                text=etiket,
                font=(FONT_ANA, 10, "bold" if aktif_mi else "normal"),
                fg=RENK_METIN if aktif_mi else RENK_METIN_IKINCIL,
                bg=RENK_SIK if aktif_mi else RENK_ARKA_PLAN,
                activebackground=RENK_SIK_HOVER,
                activeforeground=RENK_METIN,
                padx=12,
                pady=5,
                radius=999,
                parent_bg=RENK_ARKA_PLAN,
                command=komut,
            ).pack(side="left", padx=(0, 4))

        # Sağ üstte oval/yuvarlatılmış aktif dil butonu (ENGLISH / TÜRKÇE) ve yanında tema düğmesi
        self.dil_buton = RoundedButton(
            ust_bar,
            text=f"{self.t('lang_button')}  ▾",
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            padx=14,
            pady=5,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=999,
            parent_bg=RENK_ARKA_PLAN,
            command=self._dil_menusu_ac,
        )
        self.dil_buton.pack(side="right")

        self.tema_buton = ThemeToggleButton(
            ust_bar,
            tema=self.tema,
            width=34,
            height=30,
            radius=999,
            parent_bg=RENK_ARKA_PLAN,
            command=self._temayi_degistir,
        )
        self.tema_buton.pack(side="right", padx=(0, 8))

        tk.Frame(ust_kapsayici, bg=RENK_KART_KENAR, height=1).pack(fill="x")

    # ======================== ANASAYFA ========================

    def baslangic_ekrani_ciz(self) -> None:
        self.ekrani_temizle()
        self.oyun_duraklatildi = False
        self.aktif_ekran = "anasayfa"
        self._ust_bar_ciz("anasayfa")

        merkez = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        merkez.pack(fill="both", expand=True)

        kart = tk.Frame(merkez, bg=RENK_ARKA_PLAN, width=640)
        self._kart_yukari_kaydir(kart, bas_rely=0.49, bit_rely=0.45, sure_ms=210, width=640)

        aktif_sorular_liste = self._aktif_sorulari_getir()
        soru_sayisi = len(self.tum_sorular)
        aktif_sayisi = len(aktif_sorular_liste)
        toplam_puan = sum(s["puan"] for s in aktif_sorular_liste)
        if soru_sayisi == 0:
            durum_metni = self.t("no_questions")
        elif aktif_sayisi < soru_sayisi:
            durum_metni = self.t("loaded_count_active").format(soru_sayisi, aktif_sayisi)
        else:
            durum_metni = self.t("loaded_count").format(soru_sayisi)

        tk.Label(
            kart,
            text=f"{durum_metni}  ·  {self.t('total_points').format(toplam_puan)}",
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
        ).pack(anchor="w")

        tk.Label(
            kart,
            text="Anstion",
            font=(FONT_BASLIK, 30, "bold"),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(anchor="w", pady=(2, 2))

        tk.Label(
            kart,
            text=self.t("tagline"),
            font=(FONT_ANA, 11),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

        # Tek Sade Havuz Kutusu
        havuz_kutusu = RoundedCard(
            kart,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=14,
            padx=18,
            pady=14,
        )
        havuz_kutusu.pack(fill="x", pady=(0, 16))

        ust_satir = tk.Frame(havuz_kutusu, bg=RENK_KART)
        ust_satir.pack(fill="x")

        secim_alani = tk.Frame(ust_satir, bg=RENK_KART)
        secim_alani.pack(side="left")

        tk.Label(
            secim_alani,
            text=f"{self.t('select_pool')}",
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
        ).pack(side="left", padx=(0, 8))

        havuz_adlari = [p.stem for p in self.havuz_yollari]
        havuz_var_mi = bool(havuz_adlari) and self.aktif_json_yolu is not None
        secili_ad = self.aktif_json_yolu.stem if havuz_var_mi else self.t("no_pool_short")
        havuz_sec_btn = RoundedButton(
            secim_alani,
            text=f"{secili_ad}  ▾" if havuz_var_mi else secili_ad,
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN if havuz_var_mi else RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            disabledforeground=RENK_METIN_IKINCIL,
            highlightthickness=1,
            highlightbackground=RENK_KART_KENAR,
            padx=12,
            pady=4,
            radius=10,
            state="normal" if havuz_var_mi else "disabled",
            cursor="hand2" if havuz_var_mi else "arrow",
        )
        havuz_sec_btn.configure(command=lambda b=havuz_sec_btn: self._havuz_menusu_ac(b))
        havuz_sec_btn.pack(side="left")

        isik_cerceve = tk.Frame(ust_satir, bg=RENK_KART)
        isik_cerceve.pack(side="right")

        self.isik_canvas = tk.Canvas(
            isik_cerceve,
            width=16,
            height=16,
            bg=RENK_KART,
            highlightthickness=0,
        )
        self.isik_canvas.pack(side="left", padx=(0, 6))

        self.isik_yazi = tk.Label(
            isik_cerceve,
            text="",
            font=(FONT_ANA, 9, "bold"),
            bg=RENK_KART,
        )
        self.isik_yazi.pack(side="left")
        self._isik_gorselini_guncelle()

        tk.Frame(havuz_kutusu, bg=RENK_KART_KENAR, height=1).pack(fill="x", pady=(12, 10))

        alt_satir = tk.Frame(havuz_kutusu, bg=RENK_KART)
        alt_satir.pack(fill="x")

        kaynak_metin = (
            f"{self.aktif_json_yolu}"
            if self.aktif_json_yolu is not None
            else f"{self.base_dir} ({self.t('no_pool_path_note')})"
        )
        tk.Label(
            alt_satir,
            text=kaynak_metin,
            font=(FONT_ANA, 8),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            wraplength=310,
            justify="left",
        ).pack(side="left")

        sag_butonlar = tk.Frame(alt_satir, bg=RENK_KART)
        sag_butonlar.pack(side="right")

        RoundedButton(
            sag_butonlar,
            text=self.t("refresh_pool"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            activebackground=RENK_SIK,
            activeforeground=RENK_METIN,
            padx=9,
            pady=4,
            radius=8,
            cursor="hand2",
            command=self._json_yenile_ve_guncelle,
        ).pack(side="left", padx=(0, 4))

        dosya_acik = self.aktif_json_yolu is not None and self.aktif_json_yolu.is_file()
        RoundedButton(
            sag_butonlar,
            text=self.t("open_file"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN if dosya_acik else RENK_HINT,
            bg=RENK_KART,
            activebackground=RENK_SIK,
            activeforeground=RENK_METIN,
            disabledforeground=RENK_HINT,
            padx=9,
            pady=4,
            radius=8,
            state="normal" if dosya_acik else "disabled",
            cursor="hand2" if dosya_acik else "arrow",
            command=self._aktif_dosyayi_ac,
        ).pack(side="left", padx=(0, 4))

        RoundedButton(
            sag_butonlar,
            text=self.t("open_folder"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            activebackground=RENK_SIK,
            activeforeground=RENK_METIN,
            padx=9,
            pady=4,
            radius=8,
            cursor="hand2",
            command=self._veri_klasorunu_ac,
        ).pack(side="left")

        CircleCheckbox(
            kart,
            text=self.t("shuffle_label"),
            variable=self.karistir_var,
            font=(FONT_ANA, 10),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(anchor="w", pady=(0, 18))

        buton_satiri = tk.Frame(kart, bg=RENK_ARKA_PLAN)
        buton_satiri.pack(anchor="w")

        oynanabilir = aktif_sayisi > 0
        baslat_durum = "normal" if oynanabilir else "disabled"
        RoundedButton(
            buton_satiri,
            text=self.t("start_game") if oynanabilir else self.t("no_q_btn"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN if oynanabilir else RENK_HINT,
            bg=RENK_VURGU if oynanabilir else RENK_KART_KENAR,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=22,
            pady=11,
            radius=12,
            cursor="hand2" if oynanabilir else "arrow",
            state=baslat_durum,
            command=self.oyunu_baslat,
        ).pack(side="left", padx=(0, 10))

        karma_aktif = len(self.havuz_yollari) > 0
        RoundedButton(
            buton_satiri,
            text=self.t("start_mixed_game"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN if karma_aktif else RENK_HINT,
            bg=RENK_VURGU if karma_aktif else RENK_KART_KENAR,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=20,
            pady=11,
            radius=12,
            cursor="hand2" if karma_aktif else "arrow",
            state="normal" if karma_aktif else "disabled",
            command=self._karma_havuz_secici_ac,
        ).pack(side="left", padx=(0, 10))

        RoundedButton(
            buton_satiri,
            text=self.t("open_editor"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            padx=18,
            pady=10,
            radius=12,
            cursor="hand2",
            command=lambda: self.editor_ekrani_ciz(),
        ).pack(side="left")

    def _karma_havuz_secici_ac(self) -> None:
        self.havuzlari_tara()
        if not self.havuz_yollari:
            return

        self._modali_kapat()
        overlay = tk.Frame(self.root, bg=RENK_MODAL_ARKA)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.aktif_modal = overlay

        kutu = RoundedCard(
            overlay,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=26,
            pady=22,
        )
        self._kart_yukari_kaydir(kutu, bas_rely=0.54, bit_rely=0.50, sure_ms=190, width=500)

        tk.Frame(kutu, bg=RENK_VURGU, height=3).pack(fill="x", pady=(0, 14))

        tk.Label(
            kutu,
            text=self.t("start_mixed_game"),
            font=(FONT_ANA, 15, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            kutu,
            text=self.t("mixed_prompt"),
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            wraplength=444,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(6, 12))

        liste_cerceve = RoundedCard(
            kutu,
            bg=RENK_ARKA_PLAN,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=12,
            padx=4,
            pady=4,
            height=240,
        )
        liste_cerceve.pack(fill="x")
        liste_cerceve.pack_propagate(False)

        canvas = tk.Canvas(
            liste_cerceve,
            bg=RENK_ARKA_PLAN,
            highlightthickness=0,
            bd=0,
        )
        scrollbar = tk.Scrollbar(liste_cerceve, orient="vertical", command=canvas.yview)
        ic_cerceve = tk.Frame(canvas, bg=RENK_ARKA_PLAN, padx=8, pady=6)

        ic_cerceve.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas_pencere = canvas.create_window((0, 0), window=ic_cerceve, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(canvas_pencere, width=e.width),
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        _on_wheel = self._akici_kaydirma_bagla(canvas)
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            canvas.bind(seq, _on_wheel)
            ic_cerceve.bind(seq, _on_wheel)

        secim_kayitlari: list[tuple[Path, tk.BooleanVar, list[dict]]] = []
        ozet_etiket = tk.Label(
            kutu,
            text=self.t("mixed_summary").format(0, 0),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_VURGU,
            bg=RENK_KART,
            anchor="w",
        )
        hata_etiket = tk.Label(
            kutu,
            text="",
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_YANLIS_METIN,
            bg=RENK_KART,
            anchor="w",
        )

        def _ozet_guncelle() -> None:
            hata_etiket.configure(text="")
            secili_havuz = 0
            toplam_aktif = 0
            for _yol, var, aktif_liste in secim_kayitlari:
                if var.get():
                    secili_havuz += 1
                    toplam_aktif += len(aktif_liste)
            ozet_etiket.configure(text=self.t("mixed_summary").format(secili_havuz, toplam_aktif))

        for yol in self.havuz_yollari:
            try:
                tum, _ = self._dosyadan_sorulari_oku(yol)
                aktif = self._havuzun_aktif_sorulari(yol, tum)
            except Exception:
                tum = []
                aktif = []

            var = tk.BooleanVar(value=False)
            satir = RoundedCard(
                ic_cerceve,
                bg=RENK_KART if aktif else RENK_ARKA_PLAN,
                highlightbackground=RENK_KART_KENAR,
                highlightthickness=1,
                radius=10,
                padx=12,
                pady=8,
            )
            satir.pack(fill="x", pady=3)

            cb = tk.Checkbutton(
                satir,
                text=yol.stem,
                variable=var,
                font=(FONT_ANA, 10, "bold"),
                fg=RENK_METIN if aktif else RENK_METIN_IKINCIL,
                bg=satir["bg"],
                selectcolor=RENK_ARKA_PLAN,
                activebackground=satir["bg"],
                activeforeground=RENK_METIN,
                state="normal" if aktif else "disabled",
                cursor="hand2" if aktif else "arrow",
                command=_ozet_guncelle,
            )
            cb.pack(side="left")

            if len(tum) == 0:
                bilgi = self.t("no_questions")
            elif len(aktif) == 0:
                bilgi = self.t("mixed_pool_inactive")
            elif len(aktif) < len(tum):
                bilgi = self.t("mixed_pool_partial").format(len(aktif), len(tum))
            else:
                bilgi = self.t("mixed_pool_count").format(len(aktif))

            bilgi_lbl = tk.Label(
                satir,
                text=bilgi,
                font=(FONT_ANA, 9),
                fg=RENK_METIN_IKINCIL if aktif else RENK_YANLIS_METIN,
                bg=satir["bg"],
            )
            bilgi_lbl.pack(side="right")

            for w in (satir, cb, bilgi_lbl):
                for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                    w.bind(seq, _on_wheel)

            secim_kayitlari.append((yol, var, aktif))

        ozet_etiket.pack(fill="x", pady=(10, 2))
        hata_etiket.pack(fill="x", pady=(0, 10))

        alt_butonlar = tk.Frame(kutu, bg=RENK_KART)
        alt_butonlar.pack(fill="x")

        def _karma_baslat_tiklandi() -> None:
            secilen_yollar = [yol for yol, var, aktif in secim_kayitlari if var.get() and aktif]
            if not secilen_yollar:
                hata_etiket.configure(text=self.t("mixed_empty_warn"))
                return
            self._modali_kapat()
            self._karma_oyunu_baslat(secilen_yollar)

        RoundedButton(
            alt_butonlar,
            text=self.t("start_mixed_game"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=20,
            pady=9,
            radius=10,
            cursor="hand2",
            command=_karma_baslat_tiklandi,
        ).pack(side="right")

        RoundedButton(
            alt_butonlar,
            text=self.t("modal_cancel"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_SIK,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            padx=16,
            pady=9,
            radius=10,
            cursor="hand2",
            command=self._modali_kapat,
        ).pack(side="right", padx=(0, 8))

    # ======================== NASIL KULLANILIR ========================

    def nasil_kullanilir_ekrani_ciz(self) -> None:
        self.ekrani_temizle()
        self.aktif_ekran = "howto"
        self._ust_bar_ciz("howto")

        kart = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        kart.pack(fill="both", expand=True)

        tk.Label(
            kart,
            text=self.t("howto_title"),
            font=(FONT_ANA, 20, "bold"),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(anchor="w", pady=(0, 14))

        liste = RoundedCard(
            kart,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=14,
            padx=22,
            pady=14,
        )
        liste.pack(fill="x")

        bolumler = self.t("howto_sections")
        for idx, (baslik, icerik) in enumerate(bolumler):
            satir = tk.Frame(liste, bg=RENK_KART, pady=10)
            satir.pack(fill="x")

            tk.Label(
                satir,
                text=baslik,
                font=(FONT_ANA, 10, "bold"),
                fg=RENK_METIN,
                bg=RENK_KART,
            ).pack(anchor="w")

            tk.Label(
                satir,
                text=icerik,
                font=(FONT_ANA, 10),
                fg=RENK_METIN_IKINCIL,
                bg=RENK_KART,
                wraplength=760,
                justify="left",
            ).pack(anchor="w", pady=(3, 0))

            if idx < len(bolumler) - 1:
                tk.Frame(liste, bg=RENK_KART_KENAR, height=1).pack(fill="x")

    # ======================== SORU EDİTÖRÜ ========================

    def _editor_verilerini_topla(self, gecici_durumu_koru: bool = False) -> list[dict]:
        toplanan: list[dict] = []
        for satir in self.editor_satirlari:
            try:
                puan = max(1, int(satir["puan_var"].get().strip()))
            except ValueError:
                puan = 10

            try:
                sure = max(0, int(satir["sure_var"].get().strip()))
            except ValueError:
                sure = 0

            dogru = satir["dogru_var"].get().strip().upper()
            if dogru not in HARFLER:
                dogru = "A"

            satir["ceviri_senkronla"]()
            temiz_cev = cevirileri_temizle(satir["ceviri_deposu"])

            kayit: dict = {
                "soru": satir["soru_entry"].get_value(),
                "siklar": {h: satir["sik_entries"][h].get_value() for h in HARFLER},
                "dogru": dogru,
                "puan": puan,
                "sure": sure,
            }
            if temiz_cev:
                kayit["ceviriler"] = temiz_cev

            if gecici_durumu_koru:
                kayit["_ceviri_acik"] = satir["ceviri_acik_getter"]()
                kayit["_ceviri_dil"] = satir["ceviri_dil_getter"]()
                kayit["_devre_disi"] = bool(satir.get("devre_disi", False))

            toplanan.append(kayit)
        return toplanan

    def editor_ekrani_ciz(self, taslak_listesi: list[dict] | None = None) -> None:
        self.ekrani_temizle()
        self.aktif_ekran = "editor"
        self._ust_bar_ciz("editor")
        self.havuzlari_tara()
        havuz_var_mi = self.aktif_json_yolu is not None and len(self.havuz_yollari) > 0

        if taslak_listesi is not None and havuz_var_mi:
            kaynak_liste = taslak_listesi
        elif havuz_var_mi:
            anahtarlar = soru_anahtarlari_uret(self.tum_sorular)
            devre_disi_kumesi = self.devre_disi_haritasi.get(self.aktif_json_yolu.name, set())
            kaynak_liste = [
                {
                    "soru": s["soru"],
                    "siklar": dict(s["siklar"]),
                    "dogru": s["dogru"],
                    "puan": s["puan"],
                    "sure": s.get("sure", 0),
                    "_devre_disi": anahtarlar[idx] in devre_disi_kumesi,
                    **({"ceviriler": s["ceviriler"]} if s.get("ceviriler") else {}),
                }
                for idx, s in enumerate(self.tum_sorular)
            ]
        else:
            kaynak_liste = []

        # Havuz Seçim & Playlist Barı
        havuz_bar = RoundedCard(
            self.ana_cerceve,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=14,
            padx=16,
            pady=12,
        )
        havuz_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            havuz_bar,
            text=self.t("pool_label"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
        ).pack(side="left", padx=(0, 8))

        editor_secili_ad = self.aktif_json_yolu.stem if havuz_var_mi else self.t("no_pool_short")
        opt_btn = RoundedButton(
            havuz_bar,
            text=f"{editor_secili_ad}  ▾" if havuz_var_mi else editor_secili_ad,
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_VURGU if havuz_var_mi else RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_VURGU,
            disabledforeground=RENK_METIN_IKINCIL,
            highlightthickness=1,
            highlightbackground=RENK_KART_KENAR,
            padx=12,
            pady=5,
            radius=10,
            state="normal" if havuz_var_mi else "disabled",
            cursor="hand2" if havuz_var_mi else "arrow",
        )
        opt_btn.configure(command=lambda b=opt_btn: self._havuz_menusu_ac(b))
        opt_btn.pack(side="left", padx=(0, 10))

        RoundedButton(
            havuz_bar,
            text=self.t("new_pool"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=12,
            pady=6,
            radius=10,
            cursor="hand2",
            command=self._yeni_havuz_olustur,
        ).pack(side="left", padx=(0, 6))

        RoundedButton(
            havuz_bar,
            text=self.t("rename_pool"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN if havuz_var_mi else RENK_METIN_IKINCIL,
            bg=RENK_SIK if havuz_var_mi else RENK_ARKA_PLAN,
            activebackground=RENK_SIK_HOVER,
            disabledforeground=RENK_HINT,
            padx=12,
            pady=6,
            radius=10,
            state="normal" if havuz_var_mi else "disabled",
            cursor="hand2" if havuz_var_mi else "arrow",
            command=self._havuzu_yeniden_adlandir,
        ).pack(side="left", padx=(0, 6))

        if havuz_var_mi:
            RoundedButton(
                havuz_bar,
                text=self.t("delete_pool"),
                font=(FONT_ANA, 9, "bold"),
                fg=RENK_YANLIS_METIN,
                bg=RENK_YANLIS_ARKA,
                activebackground=RENK_YANLIS_HOVER_ARKA,
                activeforeground=RENK_YANLIS_METIN,
                padx=12,
                pady=6,
                radius=10,
                highlightbackground=RENK_YANLIS_HALO,
                highlightthickness=1,
                cursor="hand2",
                command=self._havuzu_sil,
            ).pack(side="left")

        # Üst Araç Çubuğu
        arac_cubugu = RoundedCard(
            self.ana_cerceve,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=14,
            padx=16,
            pady=12,
        )
        arac_cubugu.pack(fill="x", pady=(0, 12))

        tk.Label(
            arac_cubugu,
            text=self.t("editor_title").format(len(kaynak_liste)),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
        ).pack(side="left")

        RoundedButton(
            arac_cubugu,
            text=self.t("save_json"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_BUTON_METIN if havuz_var_mi else RENK_HINT,
            bg=RENK_VURGU if havuz_var_mi else RENK_SIK,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            disabledforeground=RENK_HINT,
            padx=14,
            pady=6,
            radius=10,
            highlightbackground=RENK_VURGU if havuz_var_mi else RENK_KART_KENAR,
            highlightthickness=0 if havuz_var_mi else 1,
            state="normal" if havuz_var_mi else "disabled",
            cursor="hand2" if havuz_var_mi else "arrow",
            command=self._editor_kaydet,
        ).pack(side="right")

        RoundedButton(
            arac_cubugu,
            text=self.t("add_question"),
            font=(FONT_ANA, 10, "bold"),
            fg=RENK_BUTON_METIN if havuz_var_mi else RENK_HINT,
            bg=RENK_VURGU if havuz_var_mi else RENK_SIK,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            disabledforeground=RENK_HINT,
            padx=14,
            pady=6,
            radius=10,
            state="normal" if havuz_var_mi else "disabled",
            cursor="hand2" if havuz_var_mi else "arrow",
            command=self._editor_soru_ekle,
        ).pack(side="right", padx=(0, 8))

        # Kaydırılabilir Liste Alanı
        dis_cerceve = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        dis_cerceve.pack(fill="both", expand=True)

        canvas = tk.Canvas(dis_cerceve, bg=RENK_ARKA_PLAN, highlightthickness=0)
        scrollbar = tk.Scrollbar(dis_cerceve, orient="vertical", command=canvas.yview)
        icerik_cerceve = tk.Frame(canvas, bg=RENK_ARKA_PLAN)

        icerik_pencere = canvas.create_window((0, 0), window=icerik_cerceve, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.editor_canvas = canvas

        def _icerik_boyut_degisti(_event: tk.Event) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _canvas_boyut_degisti(event: tk.Event) -> None:
            canvas.itemconfigure(icerik_pencere, width=event.width)

        icerik_cerceve.bind("<Configure>", _icerik_boyut_degisti)
        canvas.bind("<Configure>", _canvas_boyut_degisti)

        _tekerlek = self._akici_kaydirma_bagla(canvas, sadece_modalsiz=True)
        self.root.bind_all("<MouseWheel>", _tekerlek)
        self.root.bind_all("<Button-4>", _tekerlek)
        self.root.bind_all("<Button-5>", _tekerlek)

        self.editor_satirlari = []

        if len(kaynak_liste) == 0:
            bos_kart = RoundedCard(
                icerik_cerceve,
                bg=RENK_KART,
                highlightbackground=RENK_KART_KENAR,
                highlightthickness=1,
                radius=14,
                padx=28,
                pady=32,
            )
            bos_kart.pack(fill="x", pady=8)
            tk.Label(
                bos_kart,
                text=self.t("empty_editor") if havuz_var_mi else self.t("empty_no_pool"),
                font=(FONT_ANA, 11),
                fg=RENK_METIN_IKINCIL,
                bg=RENK_KART,
                justify="center",
            ).pack(anchor="center")
            return

        for idx, soru in enumerate(kaynak_liste):
            self._editor_soru_karti_olustur(icerik_cerceve, idx, len(kaynak_liste), soru)

    def _yeni_havuz_olustur(self) -> None:
        def _olustur(ham: str) -> str | None:
            temiz_ad = dosya_adi_temizle(ham)
            if not temiz_ad:
                return self.t("invalid_name")
            yeni_yol = self.base_dir / f"{temiz_ad}.json"
            if yeni_yol.exists():
                return self.t("exists_name")
            try:
                yeni_yol.write_text("[]", encoding="utf-8")
            except OSError as hata:
                return str(hata)

            self.aktif_json_yolu = yeni_yol
            self.havuzlari_tara()
            self.sorulari_yukle(sessiz=True)
            self.root.after(10, self.editor_ekrani_ciz)
            return None

        self._girdi_modali(
            self.t("new_pool_title"),
            self.t("new_pool_prompt"),
            self.t("modal_create"),
            _olustur,
        )

    def _havuzu_yeniden_adlandir(self) -> None:
        if self.aktif_json_yolu is None:
            return
        eski_yol = self.aktif_json_yolu

        def _adlandir(ham: str) -> str | None:
            temiz_ad = dosya_adi_temizle(ham)
            if not temiz_ad:
                return self.t("invalid_name")
            if temiz_ad == eski_yol.stem:
                return None
            hedef_yol = self.base_dir / f"{temiz_ad}.json"
            if hedef_yol.exists():
                return self.t("exists_name")
            try:
                taslak = self._editor_verilerini_topla(gecici_durumu_koru=True)
                eski_yol.rename(hedef_yol)
                if eski_yol.name in self.devre_disi_haritasi:
                    self.devre_disi_haritasi[hedef_yol.name] = self.devre_disi_haritasi.pop(eski_yol.name)
                    self._ayarlari_kaydet()
                self.aktif_json_yolu = hedef_yol
                self.havuzlari_tara()
                self.root.after(10, lambda: self.editor_ekrani_ciz(taslak))
                return None
            except OSError as hata:
                return str(hata)

        self._girdi_modali(
            self.t("rename_pool_title"),
            self.t("rename_pool_prompt"),
            self.t("modal_save"),
            _adlandir,
            baslangic_degeri=eski_yol.stem,
        )

    def _havuzu_sil(self) -> None:
        if self.aktif_json_yolu is None:
            return
        silinecek_yol = self.aktif_json_yolu

        def _sil_onay() -> None:
            try:
                silinecek_yol.unlink(missing_ok=True)
                if silinecek_yol.name in self.devre_disi_haritasi:
                    self.devre_disi_haritasi.pop(silinecek_yol.name, None)
                    self._ayarlari_kaydet()
                self.havuzlari_tara()
                if self.havuz_yollari:
                    self.aktif_json_yolu = self.havuz_yollari[0]
                    self.sorulari_yukle(sessiz=True)
                else:
                    self.aktif_json_yolu = None
                    self.tum_sorular = []
                    self.yuklenen_ham_icerik = ""
                    self.havuz_guncel = False
                self.editor_ekrani_ciz()
            except OSError as hata:
                self._bilgi_modali(self.t("file_err_title"), str(hata), RENK_YANLIS)

        self._onay_modali(
            self.t("delete_pool"),
            self.t("delete_pool_confirm").format(silinecek_yol.stem),
            self.t("modal_delete"),
            _sil_onay,
            tehlikeli=True,
        )

    def _editor_soru_karti_olustur(
        self, parent: tk.Frame, idx: int, toplam: int, soru: dict
    ) -> None:
        devre_disi = bool(soru.get("_devre_disi", False))
        kart_bg = (
            _renk_karistir(RENK_KART, RENK_YANLIS, 0.18 if self.tema == "dark" else 0.14)
            if devre_disi
            else RENK_KART
        )
        kart_kenar = RENK_YANLIS if devre_disi else RENK_KART_KENAR
        ic_kutu_bg = (
            _renk_karistir(kart_bg, RENK_YANLIS, 0.11 if self.tema == "dark" else 0.09)
            if devre_disi
            else RENK_ARKA_PLAN
        )
        ic_kart_bg = (
            _renk_karistir(ic_kutu_bg, RENK_YANLIS, 0.08 if self.tema == "dark" else 0.06)
            if devre_disi
            else RENK_KART
        )
        ic_kenar = (
            _renk_karistir(RENK_KART_KENAR, RENK_YANLIS, 0.35)
            if devre_disi
            else RENK_KART_KENAR
        )
        ic_hover_bg = (
            _renk_karistir(ic_kutu_bg, RENK_YANLIS, 0.14)
            if devre_disi
            else RENK_SIK_HOVER
        )
        dogru_sik_bg = (
            _renk_karistir(kart_bg, RENK_DOGRU, 0.18)
            if devre_disi
            else RENK_DOGRU_ARKA
        )
        ikincil_metin = RENK_YANLIS_METIN if devre_disi else RENK_METIN_IKINCIL
        ipucu_rengi = (
            _renk_karistir(RENK_HINT, RENK_YANLIS, 0.25)
            if devre_disi
            else RENK_HINT
        )

        kart = RoundedCard(
            parent,
            bg=kart_bg,
            highlightbackground=kart_kenar,
            highlightthickness=2 if devre_disi else 1,
            radius=14,
            padx=18,
            pady=14,
        )
        kart.pack(fill="x", pady=(0, 12))

        ust = tk.Frame(kart, bg=kart_bg)
        ust.pack(fill="x", pady=(0, 10))

        sol_baslik = tk.Frame(ust, bg=kart_bg)
        sol_baslik.pack(side="left")

        tk.Label(
            sol_baslik,
            text=self.t("question_n").format(idx + 1),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_YANLIS_METIN if devre_disi else RENK_VURGU,
            bg=kart_bg,
        ).pack(side="left")

        sag_kontroller = tk.Frame(ust, bg=kart_bg)
        sag_kontroller.pack(side="right")

        puan_var = tk.StringVar(value=str(soru.get("puan", 10)))
        tk.Label(
            sag_kontroller,
            text=self.t("points_label"),
            font=(FONT_ANA, 9),
            fg=ikincil_metin,
            bg=kart_bg,
        ).pack(side="left", padx=(0, 4))

        puan_kutu = RoundedCard(
            sag_kontroller,
            bg=ic_kutu_bg,
            highlightbackground=ic_kenar,
            highlightthickness=1,
            radius=8,
            padx=6,
            pady=3,
        )
        puan_kutu.pack(side="left", padx=(0, 10))
        tk.Entry(
            puan_kutu,
            textvariable=puan_var,
            width=4,
            font=(FONT_ANA, 10),
            fg=RENK_METIN,
            bg=ic_kutu_bg,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=0,
        ).pack()

        sure_var = tk.StringVar(value=str(soru.get("sure", 0)))
        tk.Label(
            sag_kontroller,
            text=self.t("time_label"),
            font=(FONT_ANA, 9),
            fg=ikincil_metin,
            bg=kart_bg,
        ).pack(side="left", padx=(0, 4))

        sure_kutu = RoundedCard(
            sag_kontroller,
            bg=ic_kutu_bg,
            highlightbackground=ic_kenar,
            highlightthickness=1,
            radius=8,
            padx=6,
            pady=3,
        )
        sure_kutu.pack(side="left", padx=(0, 10))
        tk.Entry(
            sure_kutu,
            textvariable=sure_var,
            width=4,
            font=(FONT_ANA, 10),
            fg=RENK_METIN,
            bg=ic_kutu_bg,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=0,
        ).pack()

        RoundedButton(
            sag_kontroller,
            text=self.t("enable_q") if devre_disi else self.t("disable_q"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_BUTON_METIN if devre_disi else RENK_METIN_IKINCIL,
            bg=RENK_VURGU if devre_disi else RENK_ARKA_PLAN,
            activebackground=RENK_VURGU_HOVER if devre_disi else RENK_SIK_HOVER,
            activeforeground=RENK_BUTON_METIN if devre_disi else RENK_METIN,
            padx=10,
            pady=3,
            radius=8,
            cursor="hand2",
            highlightbackground=RENK_VURGU if devre_disi else RENK_KART_KENAR,
            highlightthickness=1,
            command=lambda i=idx: self._editor_devre_disi_degistir(i),
        ).pack(side="left", padx=(0, 6))

        RoundedButton(
            sag_kontroller,
            text="↑",
            font=(FONT_ANA, 9, "bold"),
            fg=(RENK_YANLIS_METIN if devre_disi else RENK_METIN) if idx > 0 else ipucu_rengi,
            bg=ic_kutu_bg,
            activebackground=ic_hover_bg,
            padx=8,
            pady=3,
            radius=8,
            highlightbackground=ic_kenar if devre_disi else "",
            highlightthickness=1 if devre_disi else 0,
            state="normal" if idx > 0 else "disabled",
            cursor="hand2" if idx > 0 else "arrow",
            command=lambda i=idx: self._editor_tasi(i, -1),
        ).pack(side="left", padx=(0, 4))

        RoundedButton(
            sag_kontroller,
            text="↓",
            font=(FONT_ANA, 9, "bold"),
            fg=(RENK_YANLIS_METIN if devre_disi else RENK_METIN) if idx < toplam - 1 else ipucu_rengi,
            bg=ic_kutu_bg,
            activebackground=ic_hover_bg,
            padx=8,
            pady=3,
            radius=8,
            highlightbackground=ic_kenar if devre_disi else "",
            highlightthickness=1 if devre_disi else 0,
            state="normal" if idx < toplam - 1 else "disabled",
            cursor="hand2" if idx < toplam - 1 else "arrow",
            command=lambda i=idx: self._editor_tasi(i, 1),
        ).pack(side="left", padx=(0, 4))

        RoundedButton(
            sag_kontroller,
            text=self.t("delete_q"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_YANLIS_METIN,
            bg=RENK_YANLIS_ARKA,
            activebackground=RENK_YANLIS_HOVER_ARKA,
            activeforeground=RENK_YANLIS_METIN,
            padx=10,
            pady=3,
            radius=8,
            highlightbackground=RENK_YANLIS_HALO,
            highlightthickness=1,
            cursor="hand2",
            command=lambda i=idx: self._editor_sil(i),
        ).pack(side="left")

        soru_kutu = RoundedCard(
            kart,
            bg=ic_kutu_bg,
            highlightbackground=ic_kenar,
            highlightthickness=1,
            radius=10,
            padx=12,
            pady=8,
        )
        soru_kutu.pack(fill="x", pady=(0, 12))

        soru_entry = HintEntry(
            soru_kutu,
            hint=self.t("new_q_hint"),
            hint_fg=ipucu_rengi,
            font=(FONT_ANA, 11),
            bg=ic_kutu_bg,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=0,
        )
        soru_entry.set_value(soru.get("soru", ""))
        soru_entry.pack(fill="x")

        dogru_var = tk.StringVar(value=str(soru.get("dogru", "A")).upper())
        sik_entries: dict[str, HintEntry] = {}
        onay_butonlari: dict[str, RoundedButton] = {}
        sik_kutulari: dict[str, RoundedCard] = {}

        siklar_grid = tk.Frame(kart, bg=kart_bg)
        siklar_grid.pack(fill="x")
        siklar_grid.columnconfigure(0, weight=1)
        siklar_grid.columnconfigure(1, weight=1)

        def _dogru_sec(secilen_harf: str) -> None:
            dogru_var.set(secilen_harf)
            for h in HARFLER:
                secili = h == secilen_harf
                sik_kutulari[h].configure(
                    bg=dogru_sik_bg if secili else ic_kutu_bg,
                    highlightbackground=RENK_DOGRU if secili else ic_kenar,
                    highlightthickness=2 if secili else 1,
                )
                sik_entries[h].configure(
                    bg=dogru_sik_bg if secili else ic_kutu_bg,
                )
                onay_butonlari[h].configure(
                    text="✓" if secili else "",
                    bg=RENK_DOGRU if secili else ic_kart_bg,
                    activebackground=RENK_DOGRU_HOVER if secili else ic_hover_bg,
                    fg=RENK_DOGRU_BUTON_METIN if secili else RENK_METIN,
                    activeforeground=RENK_DOGRU_BUTON_METIN if secili else RENK_METIN,
                    highlightbackground=RENK_DOGRU if secili else ic_kenar,
                )

        sik_ipuclari = self.t("opt_hints")
        for s_idx, harf in enumerate(HARFLER):
            satir_no = s_idx // 2
            sutun_no = s_idx % 2
            secili = dogru_var.get() == harf

            kutu = RoundedCard(
                siklar_grid,
                bg=dogru_sik_bg if secili else ic_kutu_bg,
                highlightbackground=RENK_DOGRU if secili else ic_kenar,
                highlightthickness=2 if secili else 1,
                radius=10,
                padx=12,
                pady=8,
            )
            kutu.grid(
                row=satir_no,
                column=sutun_no,
                sticky="ew",
                padx=(0 if sutun_no == 0 else 6, 6 if sutun_no == 0 else 0),
                pady=4,
            )
            sik_kutulari[harf] = kutu

            tk.Label(
                kutu,
                text=harf,
                font=(FONT_ANA, 10, "bold"),
                fg=RENK_YANLIS_METIN if (devre_disi and not secili) else RENK_METIN,
                bg=ic_kart_bg,
                width=3,
                pady=3,
            ).pack(side="left", padx=(0, 6))

            entry = HintEntry(
                kutu,
                hint=sik_ipuclari[s_idx],
                hint_fg=ipucu_rengi,
                font=(FONT_ANA, 10),
                bg=dogru_sik_bg if secili else ic_kutu_bg,
                insertbackground=RENK_METIN,
                relief="flat",
                highlightthickness=0,
            )
            entry.set_value(soru.get("siklar", {}).get(harf, ""))
            entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
            sik_entries[harf] = entry

            onay_btn = RoundedButton(
                kutu,
                text="✓" if secili else "",
                font=(FONT_ANA, 10, "bold"),
                fg=RENK_DOGRU_BUTON_METIN if secili else RENK_METIN,
                bg=RENK_DOGRU if secili else ic_kart_bg,
                activebackground=RENK_DOGRU_HOVER if secili else ic_hover_bg,
                activeforeground=RENK_DOGRU_BUTON_METIN if secili else RENK_METIN,
                padx=2,
                pady=2,
                width=3,
                radius=8,
                cursor="hand2",
                highlightbackground=RENK_DOGRU if secili else ic_kenar,
                highlightthickness=1,
                command=lambda h=harf: _dogru_sec(h),
            )
            onay_btn.pack(side="right")
            onay_butonlari[harf] = onay_btn

        # İsteğe Bağlı Çift Dil Çeviri Bölümü
        ham_cev = soru.get("ceviriler", {})
        ceviri_deposu: dict[str, dict] = {}
        for dil_kodu in ("en", "tr"):
            blok = ham_cev.get(dil_kodu, {}) if isinstance(ham_cev, dict) else {}
            blok_siklar = blok.get("siklar", {}) if isinstance(blok, dict) else {}
            ceviri_deposu[dil_kodu] = {
                "soru": str(blok.get("soru", "")) if isinstance(blok, dict) else "",
                "siklar": {
                    h: str(blok_siklar.get(h, "")) if isinstance(blok_siklar, dict) else ""
                    for h in HARFLER
                },
            }

        ceviri_acik = [bool(soru.get("_ceviri_acik", False))]
        secili_cev_dil = [str(soru.get("_ceviri_dil", "en"))]
        if secili_cev_dil[0] not in ("en", "tr"):
            secili_cev_dil[0] = "en"

        ceviri_ust = tk.Frame(kart, bg=kart_bg)
        ceviri_ust.pack(fill="x", pady=(10, 0))

        ceviri_paneli = RoundedCard(
            kart,
            bg=ic_kutu_bg,
            highlightbackground=ic_kenar,
            highlightthickness=1,
            radius=12,
            padx=14,
            pady=12,
        )

        tr_q_kutu = RoundedCard(
            ceviri_paneli,
            bg=ic_kart_bg,
            highlightbackground=ic_kenar,
            highlightthickness=1,
            radius=10,
            padx=10,
            pady=6,
        )
        tr_q_kutu.pack(fill="x", pady=(0, 8))

        tr_q_entry = HintEntry(
            tr_q_kutu,
            hint=self.t("tr_q_hint"),
            hint_fg=ipucu_rengi,
            font=(FONT_ANA, 10),
            bg=ic_kart_bg,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=0,
        )
        tr_q_entry.pack(fill="x")

        tr_sik_grid = tk.Frame(ceviri_paneli, bg=ic_kutu_bg)
        tr_sik_grid.pack(fill="x")
        tr_sik_grid.columnconfigure(0, weight=1)
        tr_sik_grid.columnconfigure(1, weight=1)

        tr_sik_entries: dict[str, HintEntry] = {}
        tr_opt_hints = self.t("tr_opt_hints")
        for s_idx, harf in enumerate(HARFLER):
            satir_no = s_idx // 2
            sutun_no = s_idx % 2
            kutu = RoundedCard(
                tr_sik_grid,
                bg=ic_kart_bg,
                highlightbackground=ic_kenar,
                highlightthickness=1,
                radius=10,
                padx=10,
                pady=6,
            )
            kutu.grid(
                row=satir_no,
                column=sutun_no,
                sticky="ew",
                padx=(0 if sutun_no == 0 else 6, 6 if sutun_no == 0 else 0),
                pady=3,
            )
            tk.Label(
                kutu,
                text=harf,
                font=(FONT_ANA, 9, "bold"),
                fg=ikincil_metin,
                bg=ic_kart_bg,
                width=2,
            ).pack(side="left", padx=(0, 4))

            te = HintEntry(
                kutu,
                hint=tr_opt_hints[s_idx],
                hint_fg=ipucu_rengi,
                font=(FONT_ANA, 9),
                bg=ic_kart_bg,
                insertbackground=RENK_METIN,
                relief="flat",
                highlightthickness=0,
            )
            te.pack(side="left", fill="x", expand=True)
            tr_sik_entries[harf] = te

        def _ceviri_alani_senkronla() -> None:
            aktif_d = secili_cev_dil[0]
            ceviri_deposu[aktif_d] = {
                "soru": tr_q_entry.get_value(),
                "siklar": {h: tr_sik_entries[h].get_value() for h in HARFLER},
            }

        def _ceviri_alani_yukle(dil_kodu: str) -> None:
            veri = ceviri_deposu[dil_kodu]
            tr_q_entry.set_value(veri["soru"])
            for h in HARFLER:
                tr_sik_entries[h].set_value(veri["siklar"][h])

        _ceviri_alani_yukle(secili_cev_dil[0])

        dil_secim_cerceve = tk.Frame(ceviri_ust, bg=kart_bg)
        tk.Label(
            dil_secim_cerceve,
            text=self.t("tr_lang_label"),
            font=(FONT_ANA, 9),
            fg=ikincil_metin,
            bg=kart_bg,
        ).pack(side="left", padx=(0, 6))

        dil_sekme_butonlari: dict[str, RoundedButton] = {}

        def _ceviri_dili_sec(hedef_dil: str) -> None:
            _ceviri_alani_senkronla()
            secili_cev_dil[0] = hedef_dil
            _ceviri_alani_yukle(hedef_dil)
            for kod, b in dil_sekme_butonlari.items():
                aktif = kod == hedef_dil
                b.configure(
                    bg=RENK_VURGU if aktif else ic_kutu_bg,
                    activebackground=RENK_VURGU_HOVER if aktif else ic_hover_bg,
                    fg=RENK_BUTON_METIN if aktif else ikincil_metin,
                )

        for kod, etiket in (("en", "ENGLISH"), ("tr", "TÜRKÇE")):
            aktif = secili_cev_dil[0] == kod
            btn = RoundedButton(
                dil_secim_cerceve,
                text=etiket,
                font=(FONT_ANA, 8, "bold"),
                bg=RENK_VURGU if aktif else ic_kutu_bg,
                activebackground=RENK_VURGU_HOVER if aktif else ic_hover_bg,
                fg=RENK_BUTON_METIN if aktif else ikincil_metin,
                padx=10,
                pady=4,
                radius=8,
                cursor="hand2",
                command=lambda k=kod: _ceviri_dili_sec(k),
            )
            btn.pack(side="left", padx=(0, 4))
            dil_sekme_butonlari[kod] = btn

        kayitli_ceviri_var_mi = cevirileri_temizle(ceviri_deposu) is not None
        ceviri_toggle_btn = RoundedButton(
            ceviri_ust,
            text=self.t("tr_toggle_hide") if ceviri_acik[0] else self.t("tr_toggle_show"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_DOGRU if (kayitli_ceviri_var_mi and not ceviri_acik[0]) else ikincil_metin,
            bg=ic_kutu_bg,
            activebackground=ic_hover_bg,
            activeforeground=RENK_VURGU,
            padx=10,
            pady=4,
            radius=8,
            cursor="hand2",
            highlightbackground=ic_kenar,
            highlightthickness=1,
        )

        def _ceviri_ac_kapat() -> None:
            ceviri_acik[0] = not ceviri_acik[0]
            if ceviri_acik[0]:
                ceviri_toggle_btn.configure(text=self.t("tr_toggle_hide"), fg=RENK_VURGU)
                dil_secim_cerceve.pack(side="right")
                ceviri_paneli.pack(fill="x", pady=(8, 0))
            else:
                _ceviri_alani_senkronla()
                dolu = cevirileri_temizle(ceviri_deposu) is not None
                ceviri_toggle_btn.configure(
                    text=self.t("tr_toggle_show"),
                    fg=RENK_DOGRU if dolu else ikincil_metin,
                )
                dil_secim_cerceve.pack_forget()
                ceviri_paneli.pack_forget()

        ceviri_toggle_btn.configure(command=_ceviri_ac_kapat)
        ceviri_toggle_btn.pack(side="left")

        if ceviri_acik[0]:
            ceviri_toggle_btn.configure(fg=RENK_VURGU)
            dil_secim_cerceve.pack(side="right")
            ceviri_paneli.pack(fill="x", pady=(8, 0))

        self.editor_satirlari.append(
            {
                "soru_entry": soru_entry,
                "puan_var": puan_var,
                "sure_var": sure_var,
                "dogru_var": dogru_var,
                "sik_entries": sik_entries,
                "ceviri_deposu": ceviri_deposu,
                "ceviri_senkronla": _ceviri_alani_senkronla,
                "ceviri_acik_getter": lambda: ceviri_acik[0],
                "ceviri_dil_getter": lambda: secili_cev_dil[0],
                "devre_disi": devre_disi,
            }
        )

    def _editor_devre_disi_degistir(self, index: int) -> None:
        if self.aktif_json_yolu is None:
            return
        kaydirma = self.editor_canvas.yview()[0] if self.editor_canvas is not None else 0.0
        mevcut = self._editor_verilerini_topla(gecici_durumu_koru=True)
        if not (0 <= index < len(mevcut)):
            return

        yeni_durum = not bool(mevcut[index].get("_devre_disi", False))
        mevcut[index]["_devre_disi"] = yeni_durum

        # Kayıtlı soruların devre dışı durumunu doğrudan ayar dosyasına da işle
        if self.tum_sorular:
            tum_anahtarlar = soru_anahtarlari_uret(self.tum_sorular)
            havuz_adi = self.aktif_json_yolu.name
            kume = set(self.devre_disi_haritasi.get(havuz_adi, set()))
            for i, kayit in enumerate(mevcut):
                if i < len(self.tum_sorular) and soru_temel_imzasi(kayit) == soru_temel_imzasi(
                    self.tum_sorular[i]
                ):
                    if kayit.get("_devre_disi"):
                        kume.add(tum_anahtarlar[i])
                    else:
                        kume.discard(tum_anahtarlar[i])
            if kume:
                self.devre_disi_haritasi[havuz_adi] = kume
            else:
                self.devre_disi_haritasi.pop(havuz_adi, None)
            self._ayarlari_kaydet()

        self.editor_ekrani_ciz(mevcut)
        if self.editor_canvas is not None:
            self.root.after(20, lambda: self.editor_canvas and self.editor_canvas.yview_moveto(kaydirma))

    def _editor_soru_ekle(self) -> None:
        if self.aktif_json_yolu is None:
            return
        mevcut = self._editor_verilerini_topla(gecici_durumu_koru=True)
        mevcut.append(
            {
                "soru": "",
                "siklar": {h: "" for h in HARFLER},
                "dogru": "A",
                "puan": 10,
                "sure": 0,  # Varsayılan süre 0 (sonsuz)
                "_devre_disi": False,
            }
        )
        self.editor_ekrani_ciz(mevcut)
        if self.editor_canvas is not None:
            self.root.after(50, lambda: self.editor_canvas and self.editor_canvas.yview_moveto(1.0))

    def _editor_sil(self, index: int) -> None:
        mevcut = self._editor_verilerini_topla(gecici_durumu_koru=True)
        if 0 <= index < len(mevcut):
            mevcut.pop(index)
            self.editor_ekrani_ciz(mevcut)

    def _editor_tasi(self, index: int, yon: int) -> None:
        mevcut = self._editor_verilerini_topla(gecici_durumu_koru=True)
        hedef = index + yon
        if 0 <= index < len(mevcut) and 0 <= hedef < len(mevcut):
            mevcut[index], mevcut[hedef] = mevcut[hedef], mevcut[index]
            self.editor_ekrani_ciz(mevcut)

    def _editor_kaydet(self) -> None:
        if self.aktif_json_yolu is None:
            return
        durumlu = self._editor_verilerini_topla(gecici_durumu_koru=True)
        temiz_veriler: list[dict] = []
        for idx, item in enumerate(durumlu, start=1):
            if not item["soru"].strip():
                self._bilgi_modali(
                    self.t("saved_title"),
                    self.t("empty_q_warn").format(idx),
                    RENK_YANLIS,
                )
                return
            kayit = {
                "soru": item["soru"].strip(),
                "siklar": dict(item["siklar"]),
                "dogru": item["dogru"],
                "puan": item["puan"],
                "sure": item["sure"],
            }
            if item.get("ceviriler"):
                kayit["ceviriler"] = item["ceviriler"]
            temiz_veriler.append(kayit)

        if self.sorulari_kaydet_json(temiz_veriler):
            # Devre dışı sorular JSON'a değil, ayar dosyasına (anstion_ayar.cfg) kaydedilir
            anahtarlar = soru_anahtarlari_uret(temiz_veriler)
            devre_disi_kume = {
                anahtarlar[i]
                for i, item in enumerate(durumlu)
                if item.get("_devre_disi")
            }
            havuz_adi = self.aktif_json_yolu.name
            if devre_disi_kume:
                self.devre_disi_haritasi[havuz_adi] = devre_disi_kume
            else:
                self.devre_disi_haritasi.pop(havuz_adi, None)
            self._ayarlari_kaydet()

            self.editor_ekrani_ciz(durumlu)
            self._bilgi_modali(
                self.t("saved_title"),
                self.t("saved_msg").format(len(temiz_veriler), self.aktif_json_yolu.name),
                RENK_DOGRU,
            )

    def _json_yenile_ve_guncelle(self) -> None:
        self.havuzlari_tara()
        if self.aktif_json_yolu is None:
            self.tum_sorular = []
            self.yuklenen_ham_icerik = ""
            self.havuz_guncel = False
            self.baslangic_ekrani_ciz()
            self._bilgi_modali(
                self.t("no_questions"),
                self.t("refresh_empty_msg").format(self.base_dir),
                RENK_VURGU,
            )
            return
        if self.sorulari_yukle(sessiz=False):
            self.baslangic_ekrani_ciz()
            self._bilgi_modali(
                self.t("refreshed_title"),
                self.t("refreshed_msg").format(self.aktif_json_yolu.name, len(self.tum_sorular)),
                RENK_DOGRU,
            )

    # ======================== OYUN EKRANLARI ========================

    def _sorulari_oyuna_hazirla(self, ham_sorular: list[dict]) -> None:
        self.aktif_sorular = []
        for s in ham_sorular:
            kopya = {
                "soru": s["soru"],
                "siklar": dict(s["siklar"]),
                "dogru": s["dogru"],
                "puan": s["puan"],
                "sure": s.get("sure", 0),
            }
            if isinstance(s.get("ceviriler"), dict):
                kopya["ceviriler"] = {
                    dk: {
                        "soru": dv.get("soru", ""),
                        "siklar": dict(dv.get("siklar", {})),
                    }
                    for dk, dv in s["ceviriler"].items()
                }
            self.aktif_sorular.append(kopya)

        if self.karistir_var.get():
            random.shuffle(self.aktif_sorular)
            for soru in self.aktif_sorular:
                perm = list(HARFLER)
                random.shuffle(perm)
                eski_dogru = soru["dogru"]
                soru["siklar"] = {HARFLER[i]: soru["siklar"][perm[i]] for i in range(4)}
                soru["dogru"] = HARFLER[perm.index(eski_dogru)]

                if "ceviriler" in soru:
                    for dv in soru["ceviriler"].values():
                        eski_siklar = dv["siklar"]
                        dv["siklar"] = {
                            HARFLER[i]: eski_siklar.get(perm[i], "") for i in range(4)
                        }

        self.soru_indeksi = 0
        self.puan = 0
        self.dogru_sayisi = 0
        self.seri = 0
        self.en_yuksek_seri = 0
        self.cevaplandi = False
        self.secilen_sik = None
        self.sure_doldu_durumu = False
        self.sayac_duraklatildi = False
        self.oyun_duraklatildi = False
        self.yanlis_sorular = []
        self.soru_gecmisi = []
        self._son_ilerleme_orani = 0.0
        self.soru_ekrani_ciz()

    def _karma_oyunu_baslat(self, havuz_yollari: list[Path]) -> None:
        birlesik: list[dict] = []
        gorulen_imzalar: set[tuple] = set()
        for yol in havuz_yollari:
            if not yol.exists():
                continue
            try:
                tum, _ = self._dosyadan_sorulari_oku(yol)
                aktif = self._havuzun_aktif_sorulari(yol, tum)
            except Exception:
                continue
            for soru in aktif:
                imza = (
                    soru["soru"].strip(),
                    tuple(soru["siklar"][h] for h in HARFLER),
                    soru["dogru"],
                )
                if imza not in gorulen_imzalar:
                    gorulen_imzalar.add(imza)
                    birlesik.append(soru)

        if not birlesik:
            self.baslangic_ekrani_ciz()
            self._bilgi_modali(
                self.t("no_questions"),
                self.t("pool_questions_inactive"),
                RENK_YANLIS,
            )
            return

        self.son_oyun_modu = "karma"
        self.son_karma_havuzlari = list(havuz_yollari)
        self._sorulari_oyuna_hazirla(birlesik)

    def _yanlis_sorularla_oyna(self, yanlis_liste: list[dict]) -> None:
        if not yanlis_liste:
            return
        self.son_oyun_modu = "yanlis"
        self.son_yanlis_kaynak = list(yanlis_liste)
        self._sorulari_oyuna_hazirla(yanlis_liste)

    def _tekrar_oyna(self) -> None:
        if self.son_oyun_modu == "karma" and self.son_karma_havuzlari:
            self._karma_oyunu_baslat(self.son_karma_havuzlari)
        elif self.son_oyun_modu == "yanlis" and self.son_yanlis_kaynak:
            self._yanlis_sorularla_oyna(self.son_yanlis_kaynak)
        else:
            self.oyunu_baslat(uyari_atla=True)

    def oyunu_baslat(self, uyari_atla: bool = False) -> None:
        self.havuzlari_tara()
        if self.aktif_json_yolu is None:
            self.baslangic_ekrani_ciz()
            self._bilgi_modali(
                self.t("no_questions"),
                self.t("refresh_empty_msg").format(self.base_dir),
                RENK_VURGU,
            )
            return
        if not self.sorulari_yukle(sessiz=False):
            return
        if len(self.tum_sorular) == 0:
            self._bilgi_modali(self.t("no_questions"), self.aktif_json_yolu.name, RENK_VURGU)
            return

        aktif_havuz = self._aktif_sorulari_getir()
        devre_disi_sayisi = len(self.tum_sorular) - len(aktif_havuz)

        if len(aktif_havuz) == 0:
            self.baslangic_ekrani_ciz()
            self._bilgi_modali(
                self.t("no_questions"),
                self.t("pool_questions_inactive"),
                RENK_YANLIS,
            )
            return

        if devre_disi_sayisi > 0 and not uyari_atla:
            self._onay_modali(
                self.t("inactive_warn_title"),
                self.t("inactive_warn_msg").format(devre_disi_sayisi, len(aktif_havuz)),
                self.t("inactive_warn_yes"),
                lambda: self.oyunu_baslat(uyari_atla=True),
                tehlikeli=False,
            )
            return

        self.son_oyun_modu = "tekli"
        self._sorulari_oyuna_hazirla(aktif_havuz)

    def soru_ekrani_ciz(self, sureyi_koru: bool = False) -> None:
        self.ekrani_temizle()
        self.aktif_ekran = "oyun"

        soru_verisi = self.aktif_sorular[self.soru_indeksi]
        toplam = len(self.aktif_sorular)
        yerel_soru, yerel_siklar = self._soru_yerellestir(soru_verisi)

        if not sureyi_koru:
            self.cevaplandi = False
            self.secilen_sik = None
            self.sure_doldu_durumu = False
            self.oyun_duraklatildi = False
            self.kalan_sure = int(soru_verisi.get("sure", 0))

        # Üst HUD
        hud = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        hud.pack(fill="x", pady=(0, 14))

        tk.Label(
            hud,
            text=self.t("q_counter").format(self.soru_indeksi + 1, toplam),
            font=(FONT_ANA, 12, "bold"),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(side="left")

        sag_hud = tk.Frame(hud, bg=RENK_ARKA_PLAN)
        sag_hud.pack(side="right")

        sure_toplam = int(soru_verisi.get("sure", 0))
        sure_metni = (
            self.t("time_left").format(self.kalan_sure)
            if sure_toplam > 0
            else self.t("time_unlimited")
        )
        self.sure_cerceve = RoundedCard(
            sag_hud,
            bg=RENK_SIK,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=8,
            padx=10,
            pady=4,
        )
        self.sure_cerceve.pack(side="left", padx=(0, 10))
        self.sure_etiketi = tk.Label(
            self.sure_cerceve,
            text=sure_metni,
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_YANLIS_METIN if (sure_toplam > 0 and self.kalan_sure <= 3) else RENK_METIN,
            bg=RENK_SIK,
        )
        self.sure_etiketi.pack()

        tk.Label(
            sag_hud,
            text=self.t("streak").format(self.seri),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
            padx=8,
        ).pack(side="left")

        tk.Label(
            sag_hud,
            text=self.t("score").format(self.puan),
            font=(FONT_ANA, 13, "bold"),
            fg=RENK_VURGU,
            bg=RENK_ARKA_PLAN,
            padx=8,
        ).pack(side="left")

        RoundedButton(
            sag_hud,
            text=self.t("finish_game"),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_YANLIS_METIN,
            bg=RENK_YANLIS_ARKA,
            activebackground=RENK_YANLIS_HOVER_ARKA,
            activeforeground=RENK_YANLIS_METIN,
            padx=12,
            pady=5,
            radius=10,
            highlightbackground=RENK_YANLIS_HALO,
            highlightthickness=1,
            cursor="hand2",
            command=self._oyunu_bitir_onayla,
        ).pack(side="left", padx=(8, 6))

        # Durdur / Devam Et tuşu: sadece oyun sırasında ve sağ üstteki tema/dil butonlarının hemen solunda
        self.duraklat_buton = RoundedButton(
            sag_hud,
            text=f"▶ {self.t('resume_game')}" if self.oyun_duraklatildi else f"⏸ {self.t('pause_game')}",
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_BUTON_METIN if self.oyun_duraklatildi else RENK_METIN,
            bg=RENK_VURGU if self.oyun_duraklatildi else RENK_KART,
            activebackground=RENK_VURGU_HOVER if self.oyun_duraklatildi else RENK_SIK_HOVER,
            activeforeground=RENK_BUTON_METIN if self.oyun_duraklatildi else RENK_METIN,
            padx=12,
            pady=5,
            radius=10,
            cursor="hand2",
            highlightbackground=RENK_VURGU if self.oyun_duraklatildi else RENK_KART_KENAR,
            highlightthickness=1,
            command=self._oyunu_duraklat_degistir,
        )
        self.duraklat_buton.pack(side="left", padx=(0, 6))

        self.tema_buton = ThemeToggleButton(
            sag_hud,
            tema=self.tema,
            width=34,
            height=30,
            radius=10,
            parent_bg=RENK_ARKA_PLAN,
            command=self._temayi_degistir,
        )
        self.tema_buton.pack(side="left", padx=(0, 6))

        # Oyun sırasında da sağ üstte yatay yuvarlak hatlı aktif dil butonu (konumu sabit)
        self.dil_buton = RoundedButton(
            sag_hud,
            text=f"{self.t('lang_button')}  ▾",
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            padx=12,
            pady=5,
            radius=10,
            cursor="hand2",
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            command=self._dil_menusu_ac,
        )
        self.dil_buton.pack(side="left")

        # Duraklatıldığında bulanıklaşıp gizlenecek oyun içerik alanı
        icerik_alani = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        icerik_alani.pack(fill="both", expand=True)
        self.oyun_icerik_alani = icerik_alani

        # İnce İlerleme Çubuğu (akıcı dolum animasyonlu)
        ilerleme_arka = tk.Frame(icerik_alani, bg=RENK_KART_KENAR, height=4)
        ilerleme_arka.pack(fill="x", pady=(0, 18))
        ilerleme_arka.pack_propagate(False)

        hedef_oran = (self.soru_indeksi + 1) / max(1, toplam)
        bas_oran = self._son_ilerleme_orani
        self._son_ilerleme_orani = hedef_oran
        ilerleme_dolu = tk.Frame(ilerleme_arka, bg=RENK_VURGU, height=4)
        ilerleme_dolu.place(relx=0, rely=0, relwidth=bas_oran, relheight=1)

        if abs(hedef_oran - bas_oran) > 0.001 and not sureyi_koru:
            il_bas = time.monotonic()
            il_sure = 0.28

            def _ilerleme_adim() -> None:
                if not ilerleme_dolu.winfo_exists():
                    return
                p = min(1.0, (time.monotonic() - il_bas) / il_sure)
                e = _ease_out_cubic(p)
                cur = bas_oran + (hedef_oran - bas_oran) * e
                ilerleme_dolu.place_configure(relwidth=cur)
                if p < 1.0:
                    aid = self.root.after(16, _ilerleme_adim)
                    self._ekran_anim_after_ids.append(aid)

            _ilerleme_adim()
        else:
            ilerleme_dolu.place_configure(relwidth=hedef_oran)

        # Soru Kartı
        soru_kart = RoundedCard(
            icerik_alani,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=14,
            padx=26,
            pady=24,
        )
        soru_kart.pack(fill="x", pady=(0, 16))

        tk.Label(
            soru_kart,
            text=self.t("q_value").format(soru_verisi["puan"]),
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
        ).pack(anchor="w", pady=(0, 6))

        soru_baslik_lbl = tk.Label(
            soru_kart,
            text=yerel_soru,
            font=(FONT_ANA, 17, "bold"),
            fg=RENK_KART if not sureyi_koru else RENK_METIN,
            bg=RENK_KART,
            wraplength=800,
            justify="left",
        )
        soru_baslik_lbl.pack(anchor="w")

        if not sureyi_koru:
            sb_bas = time.monotonic()
            sb_sure = 0.17

            def _soru_yazi_fade() -> None:
                if not soru_baslik_lbl.winfo_exists():
                    return
                p = min(1.0, (time.monotonic() - sb_bas) / sb_sure)
                soru_baslik_lbl.configure(
                    fg=_renk_karistir(RENK_KART, RENK_METIN, _ease_out_cubic(p))
                )
                if p < 1.0:
                    aid = self.root.after(16, _soru_yazi_fade)
                    self._ekran_anim_after_ids.append(aid)

            _soru_yazi_fade()

        # Şıklar (A, B, C, D)
        siklar_alani = tk.Frame(icerik_alani, bg=RENK_ARKA_PLAN)
        siklar_alani.pack(fill="both", expand=True)

        for idx_sik, harf in enumerate(HARFLER):
            btn = RoundedButton(
                siklar_alani,
                text=f"  {harf})   {yerel_siklar[harf]}",
                font=(FONT_ANA, 12, "bold"),
                fg=RENK_KART if not sureyi_koru else RENK_METIN,
                bg=RENK_KART,
                activebackground=RENK_SIK_HOVER,
                activeforeground=RENK_METIN,
                anchor="w",
                padx=18,
                pady=13,
                radius=12,
                highlightbackground=RENK_KART_KENAR,
                highlightthickness=1,
                cursor="hand2",
                command=lambda h=harf: self.sik_secildi(h),
            )
            btn.pack(fill="x", pady=5)

            self.sik_butonlari[harf] = btn
            self.sik_cerceveleri[harf] = btn

            if not sureyi_koru:
                def _sik_fade_baslat(b=btn) -> None:
                    if not b.winfo_exists() or self.cevaplandi:
                        return
                    b.animate_colors(fg=RENK_METIN, activeforeground=RENK_METIN, duration_ms=160)

                aid = self.root.after(idx_sik * 38, _sik_fade_baslat)
                self._ekran_anim_after_ids.append(aid)

        # Alt Geri Bildirim & İleri Butonu Alanı
        alt_alan = tk.Frame(icerik_alani, bg=RENK_ARKA_PLAN)
        alt_alan.pack(fill="x", pady=(14, 0))

        self.geri_bildirim_etiket = tk.Label(
            alt_alan,
            text=self.t("choose_prompt"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_ARKA_PLAN,
        )
        self.geri_bildirim_etiket.pack(side="left")

        self.sonraki_buton = RoundedButton(
            alt_alan,
            text=self.t("next_q") if self.soru_indeksi + 1 < toplam else self.t("see_results"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=20,
            pady=9,
            radius=12,
            cursor="hand2",
            command=self.sonraki_soru,
        )

        if self.cevaplandi:
            self._cevap_durumunu_gorsellestir(animasyonlu=False)
        elif sure_toplam > 0 and not self.oyun_duraklatildi:
            if not sureyi_koru and 1 <= self.kalan_sure <= 3:
                ses_cal("tik")
                self._acil_sure_nabzi()
            self.sayac_after_id = self.root.after(1000, self._sayac_tik)

        if self.oyun_duraklatildi:
            self._duraklatma_overlay_goster()

    def _acil_sure_nabzi(self) -> None:
        if (
            self.sure_cerceve is None
            or not self.sure_cerceve.winfo_exists()
            or self.cevaplandi
            or self.oyun_duraklatildi
        ):
            return
        bas = time.monotonic()
        sure = 0.45

        def _adim() -> None:
            if (
                self.sure_cerceve is None
                or not self.sure_cerceve.winfo_exists()
                or self.cevaplandi
            ):
                return
            p = min(1.0, (time.monotonic() - bas) / sure)
            nabiz = math.sin(p * math.pi)
            self.sure_cerceve.configure(
                highlightbackground=_renk_karistir(RENK_YANLIS, RENK_YANLIS_HALO, 1.0 - nabiz * 0.65),
                highlightthickness=2 if nabiz > 0.25 else 1,
            )
            if p < 1.0:
                aid = self.root.after(16, _adim)
                self._ekran_anim_after_ids.append(aid)

        _adim()

    def _oyunu_duraklat_degistir(self) -> None:
        if self.aktif_ekran != "oyun" or self.aktif_modal is not None:
            return
        self.oyun_duraklatildi = not self.oyun_duraklatildi

        if self.duraklat_buton is not None and self.duraklat_buton.winfo_exists():
            self.duraklat_buton.configure(
                text=f"▶ {self.t('resume_game')}" if self.oyun_duraklatildi else f"⏸ {self.t('pause_game')}",
                fg=RENK_BUTON_METIN if self.oyun_duraklatildi else RENK_METIN,
                bg=RENK_VURGU if self.oyun_duraklatildi else RENK_KART,
                activebackground=RENK_VURGU_HOVER if self.oyun_duraklatildi else RENK_SIK_HOVER,
                activeforeground=RENK_BUTON_METIN if self.oyun_duraklatildi else RENK_METIN,
                highlightbackground=RENK_VURGU if self.oyun_duraklatildi else RENK_KART_KENAR,
            )

        if self.oyun_duraklatildi:
            if self.sayac_after_id is not None:
                try:
                    self.root.after_cancel(self.sayac_after_id)
                except Exception:
                    pass
                self.sayac_after_id = None
            self._duraklatma_overlay_goster()
        else:
            if self.duraklat_overlay is not None and self.duraklat_overlay.winfo_exists():
                self.duraklat_overlay.destroy()
            self.duraklat_overlay = None

            if not self.cevaplandi and self.aktif_sorular:
                sure_toplam = int(self.aktif_sorular[self.soru_indeksi].get("sure", 0))
                if sure_toplam > 0 and self.kalan_sure > 0:
                    self.sayac_after_id = self.root.after(1000, self._sayac_tik)

    def _duraklatma_overlay_goster(self) -> None:
        if self.oyun_icerik_alani is None or not self.oyun_icerik_alani.winfo_exists():
            return
        if self.duraklat_overlay is not None and self.duraklat_overlay.winfo_exists():
            self.duraklat_overlay.destroy()

        overlay = tk.Frame(self.oyun_icerik_alani, bg=RENK_BLUR_ARKA)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.duraklat_overlay = overlay

        # Bulanıklaştırılmış buzlu arka plan efekti
        blur_canvas = tk.Canvas(overlay, bg=RENK_BLUR_ARKA, highlightthickness=0)
        blur_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

        def _siluet_ciz(event=None) -> None:
            w = blur_canvas.winfo_width()
            h = blur_canvas.winfo_height()
            if w < 40 or h < 40:
                return
            blur_canvas.delete("all")
            blur_canvas.create_rectangle(
                18, 22, w - 18, min(160, int(h * 0.28)), fill=RENK_BLUR_KART, outline=RENK_BLUR_KENAR, width=1
            )
            blur_canvas.create_rectangle(42, 48, min(int(w * 0.72), w - 60), 66, fill=RENK_BLUR_SATIR, outline="")
            blur_canvas.create_rectangle(42, 82, min(int(w * 0.52), w - 80), 98, fill=RENK_BLUR_ARKA, outline="")
            y_start = min(182, int(h * 0.32))
            row_h = max(46, int((h - y_start - 40) / 4.5))
            for i in range(4):
                y0 = y_start + i * (row_h + 10)
                if y0 + row_h < h - 16:
                    blur_canvas.create_rectangle(
                        18, y0, w - 18, y0 + row_h, fill=RENK_BLUR_KART, outline=RENK_BLUR_KENAR, width=1
                    )
                    blur_canvas.create_rectangle(
                        44, y0 + row_h // 2 - 6, min(int(w * 0.45), w - 60), y0 + row_h // 2 + 6,
                        fill=RENK_BLUR_SATIR, outline=""
                    )
            blur_canvas.create_rectangle(
                0, 0, w, h, fill=RENK_ARKA_PLAN, stipple="gray50", outline=""
            )

        blur_canvas.bind("<Configure>", _siluet_ciz)

        merkez_kart = RoundedCard(
            overlay,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=46,
            pady=34,
        )
        self._kart_yukari_kaydir(merkez_kart, bas_rely=0.54, bit_rely=0.50, sure_ms=200)

        # Kocaman Minimalist Pause Simgesi (yumuşak nefes alma animasyonlu)
        ikon_canvas = tk.Canvas(
            merkez_kart,
            width=116,
            height=116,
            bg=RENK_KART,
            highlightthickness=0,
        )
        ikon_canvas.pack(pady=(0, 16))

        nabiz_bas = time.monotonic()

        def _ikon_nabiz() -> None:
            if not ikon_canvas.winfo_exists():
                return
            t = time.monotonic() - nabiz_bas
            r = 50.0 + math.sin(t * 2.8) * 2.8
            cx, cy = 58.0, 58.0
            ikon_canvas.delete("all")
            ikon_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=RENK_VURGU, outline=RENK_VURGU, width=2)
            ikon_canvas.create_rectangle(38, 34, 50, 82, fill=RENK_BUTON_METIN, outline="")
            ikon_canvas.create_rectangle(66, 34, 78, 82, fill=RENK_BUTON_METIN, outline="")
            aid = self.root.after(30, _ikon_nabiz)
            self._ekran_anim_after_ids.append(aid)

        _ikon_nabiz()

        tk.Label(
            merkez_kart,
            text=self.t("paused_title"),
            font=(FONT_ANA, 19, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
        ).pack()

        tk.Label(
            merkez_kart,
            text=self.t("paused_subtitle"),
            font=(FONT_ANA, 10),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
        ).pack(pady=(6, 20))

        RoundedButton(
            merkez_kart,
            text=f"▶  {self.t('resume_game')}",
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=26,
            pady=10,
            radius=12,
            cursor="hand2",
            command=self._oyunu_duraklat_degistir,
        ).pack()

    def _cevap_durumunu_gorsellestir(self, animasyonlu: bool = True) -> None:
        soru_verisi = self.aktif_sorular[self.soru_indeksi]
        dogru_sik = soru_verisi["dogru"]
        soru_puani = soru_verisi["puan"]

        for harf, btn in self.sik_butonlari.items():
            btn.configure(cursor="arrow")
            if harf == dogru_sik:
                hedef = dict(
                    bg=RENK_DOGRU_ARKA,
                    activebackground=RENK_DOGRU_ARKA,
                    fg=RENK_METIN,
                    activeforeground=RENK_METIN,
                    highlightbackground=RENK_DOGRU,
                    highlightthickness=2,
                )
            elif self.secilen_sik == harf and self.secilen_sik != dogru_sik:
                hedef = dict(
                    bg=RENK_YANLIS_ARKA,
                    activebackground=RENK_YANLIS_ARKA,
                    fg=RENK_YANLIS_SECILI_METIN,
                    activeforeground=RENK_YANLIS_SECILI_METIN,
                    highlightbackground=RENK_YANLIS,
                    highlightthickness=2,
                )
            else:
                hedef = dict(
                    bg=RENK_ARKA_PLAN,
                    activebackground=RENK_ARKA_PLAN,
                    fg=RENK_HINT,
                    activeforeground=RENK_HINT,
                    highlightbackground=RENK_KART_KENAR,
                    highlightthickness=1,
                )

            if animasyonlu:
                btn.animate_colors(**hedef, duration_ms=190)
                if self.secilen_sik == harf and self.secilen_sik != dogru_sik:
                    btn.shake(amplitude=8.0, duration_ms=260)
            else:
                btn.configure(**hedef)

        if self.sure_doldu_durumu:
            self.geri_bildirim_etiket.configure(
                text=self.t("timeout_fb").format(dogru_sik),
                fg=RENK_YANLIS_METIN,
            )
            if animasyonlu and dogru_sik in self.sik_butonlari:
                self.sik_butonlari[dogru_sik].shake(amplitude=4.0, duration_ms=220)
        elif self.secilen_sik == dogru_sik:
            self.geri_bildirim_etiket.configure(
                text=self.t("correct_fb").format(soru_puani),
                fg=RENK_DOGRU,
            )
        else:
            self.geri_bildirim_etiket.configure(
                text=self.t("wrong_fb").format(dogru_sik),
                fg=RENK_YANLIS_METIN,
            )

        self.sonraki_buton.pack(side="right")

    def _sayac_tik(self) -> None:
        if self.aktif_ekran != "oyun" or self.cevaplandi or self.oyun_duraklatildi:
            return
        if self.sayac_duraklatildi:
            self.sayac_after_id = self.root.after(250, self._sayac_tik)
            return

        self.kalan_sure = max(0, self.kalan_sure - 1)
        if self.sure_etiketi is not None and self.sure_etiketi.winfo_exists():
            self.sure_etiketi.configure(
                text=self.t("time_left").format(self.kalan_sure),
                fg=RENK_YANLIS_METIN if self.kalan_sure <= 3 else RENK_METIN,
            )

        if self.kalan_sure <= 0:
            self._sure_bitti()
        else:
            if 1 <= self.kalan_sure <= 3:
                ses_cal("tik")
                self._acil_sure_nabzi()
            self.sayac_after_id = self.root.after(1000, self._sayac_tik)

    def _sure_bitti(self) -> None:
        if self.cevaplandi:
            return
        self.cevaplandi = True
        self.secilen_sik = None
        self.sure_doldu_durumu = True
        self.seri = 0
        soru_verisi = self.aktif_sorular[self.soru_indeksi]
        self.yanlis_sorular.append(soru_verisi)
        self.soru_gecmisi.append({"soru": soru_verisi, "dogru_mu": False})

        self._cevap_durumunu_gorsellestir(animasyonlu=True)
        ses_cal("yanlis")

    def _oyunu_bitir_onayla(self) -> None:
        def _bitir() -> None:
            # Kalan sorular otomatik olarak yanlış sayılır (puan eklenmez)
            self._zamanlayicilari_iptal_et()
            baslangic_idx = self.soru_indeksi + 1 if self.cevaplandi else self.soru_indeksi
            for idx in range(baslangic_idx, len(self.aktif_sorular)):
                soru_v = self.aktif_sorular[idx]
                self.yanlis_sorular.append(soru_v)
                self.soru_gecmisi.append({"soru": soru_v, "dogru_mu": False})
            ses_cal("bitis")
            self.bitis_ekrani_ciz()

        self._onay_modali(
            self.t("finish_confirm_title"),
            self.t("finish_confirm_msg"),
            self.t("finish_confirm_yes"),
            _bitir,
            tehlikeli=True,
        )

    def sik_secildi(self, secilen: str) -> None:
        if self.cevaplandi:
            return
        self.cevaplandi = True
        self.secilen_sik = secilen
        self.sure_doldu_durumu = False
        self._zamanlayicilari_iptal_et()

        soru_verisi = self.aktif_sorular[self.soru_indeksi]
        dogru_sik = soru_verisi["dogru"]
        soru_puani = soru_verisi["puan"]
        dogru_mu = secilen == dogru_sik
        self.soru_gecmisi.append({"soru": soru_verisi, "dogru_mu": dogru_mu})

        if dogru_mu:
            self.puan += soru_puani
            self.dogru_sayisi += 1
            self.seri += 1
            self.en_yuksek_seri = max(self.en_yuksek_seri, self.seri)
            ses_cal("dogru")
        else:
            self.seri = 0
            self.yanlis_sorular.append(soru_verisi)
            ses_cal("yanlis")

        self._cevap_durumunu_gorsellestir(animasyonlu=True)

    def sonraki_soru(self) -> None:
        if not self.cevaplandi:
            return
        self.soru_indeksi += 1
        if self.soru_indeksi < len(self.aktif_sorular):
            self.soru_ekrani_ciz()
        else:
            ses_cal("bitis")
            self.bitis_ekrani_ciz()

    def bitis_ekrani_ciz(self) -> None:
        self.ekrani_temizle()
        self.oyun_duraklatildi = False
        self.aktif_ekran = "bitis"
        toplam_soru = len(self.aktif_sorular)
        maks_puan = sum(s["puan"] for s in self.aktif_sorular)
        basari_orani = round((self.dogru_sayisi / max(1, toplam_soru)) * 100)

        ust_satir = tk.Frame(self.ana_cerceve, bg=RENK_ARKA_PLAN)
        ust_satir.pack(fill="x", pady=(0, 12))

        marka_kutu = tk.Frame(ust_satir, bg=RENK_ARKA_PLAN)
        marka_kutu.pack(side="left")
        self._logo_rozet_ekle(marka_kutu, boyut=26, bg=RENK_ARKA_PLAN).pack(
            side="left", padx=(0, 8)
        )
        tk.Label(
            marka_kutu,
            text="Anstion",
            font=(FONT_BASLIK, 16, "bold"),
            fg=RENK_METIN,
            bg=RENK_ARKA_PLAN,
        ).pack(side="left")

        self.dil_buton = RoundedButton(
            ust_satir,
            text=f"{self.t('lang_button')}  ▾",
            font=(FONT_ANA, 9, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_VURGU,
            padx=16,
            pady=6,
            radius=10,
            cursor="hand2",
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            command=self._dil_menusu_ac,
        )
        self.dil_buton.pack(side="right")

        self.tema_buton = ThemeToggleButton(
            ust_satir,
            tema=self.tema,
            width=34,
            height=30,
            radius=10,
            parent_bg=RENK_ARKA_PLAN,
            command=self._temayi_degistir,
        )
        self.tema_buton.pack(side="right", padx=(0, 6))

        kart = RoundedCard(
            self.ana_cerceve,
            bg=RENK_KART,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            radius=16,
            padx=32,
            pady=24,
        )
        kart.pack(fill="both", expand=True)

        tk.Label(
            kart,
            text=self.t("game_over"),
            font=(FONT_ANA, 22, "bold"),
            fg=RENK_METIN,
            bg=RENK_KART,
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            kart,
            text=self.t("summary_line").format(self.dogru_sayisi, toplam_soru),
            font=(FONT_ANA, 11),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
        ).pack(anchor="w", pady=(0, 18))

        istatistik_cerceve = tk.Frame(kart, bg=RENK_KART)
        istatistik_cerceve.pack(fill="x", pady=(0, 20))

        metrikler = [
            (self.t("stat_score"), self.puan, lambda v: f"{v} / {maks_puan}", RENK_VURGU),
            (self.t("stat_correct"), self.dogru_sayisi, lambda v: f"{v} / {toplam_soru}", RENK_DOGRU),
            (self.t("stat_accuracy"), basari_orani, lambda v: f"%{v}", RENK_METIN),
            (self.t("stat_streak"), self.en_yuksek_seri, lambda v: f"{v}", RENK_METIN),
        ]

        sayac_etiketleri: list[tuple[tk.Label, int, object]] = []
        for idx, (baslik, hedef_deger, bicimle, renk) in enumerate(metrikler):
            kutu = RoundedCard(
                istatistik_cerceve,
                bg=RENK_KART,
                highlightbackground=RENK_KART_KENAR,
                highlightthickness=1,
                radius=12,
                padx=14,
                pady=12,
            )
            kutu.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            istatistik_cerceve.columnconfigure(idx, weight=1)

            tk.Label(
                kutu,
                text=baslik,
                font=(FONT_ANA, 10),
                fg=RENK_METIN_IKINCIL,
                bg=RENK_KART,
            ).pack(anchor="w")

            deger_lbl = tk.Label(
                kutu,
                text=bicimle(0 if hedef_deger > 0 else hedef_deger),
                font=(FONT_ANA, 17, "bold"),
                fg=renk,
                bg=RENK_KART,
            )
            deger_lbl.pack(anchor="w", pady=(3, 0))
            sayac_etiketleri.append((deger_lbl, int(hedef_deger), bicimle))

        if any(h > 0 for _l, h, _b in sayac_etiketleri):
            say_bas = time.monotonic()
            say_sure = 0.45

            def _sayac_anim() -> None:
                p = min(1.0, (time.monotonic() - say_bas) / say_sure)
                e = _ease_out_cubic(p)
                canli = False
                for lbl, hedef_d, bicimle in sayac_etiketleri:
                    if lbl.winfo_exists():
                        canli = True
                        lbl.configure(text=bicimle(round(hedef_d * e)))
                if canli and p < 1.0:
                    aid = self.root.after(16, _sayac_anim)
                    self._ekran_anim_after_ids.append(aid)

            _sayac_anim()

        butonlar = tk.Frame(kart, bg=RENK_KART)
        butonlar.pack(anchor="w")

        RoundedButton(
            butonlar,
            text=self.t("play_again"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_BUTON_METIN,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_HOVER,
            activeforeground=RENK_BUTON_METIN,
            padx=20,
            pady=10,
            radius=12,
            cursor="hand2",
            command=self._tekrar_oyna,
        ).pack(side="left", padx=(0, 10))

        yanlis_var = len(self.yanlis_sorular) > 0
        RoundedButton(
            butonlar,
            text=self.t("replay_wrong"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_METIN if yanlis_var else RENK_HINT,
            bg=RENK_KART if yanlis_var else RENK_ARKA_PLAN,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            highlightbackground=RENK_VURGU if yanlis_var else RENK_KART_KENAR,
            highlightthickness=1,
            padx=18,
            pady=9,
            radius=12,
            cursor="hand2" if yanlis_var else "arrow",
            state="normal" if yanlis_var else "disabled",
            command=lambda: self._yanlis_sorularla_oyna(list(self.yanlis_sorular)),
        ).pack(side="left", padx=(0, 10))

        RoundedButton(
            butonlar,
            text=self.t("back_home"),
            font=(FONT_ANA, 11, "bold"),
            fg=RENK_METIN_IKINCIL,
            bg=RENK_KART,
            activebackground=RENK_SIK_HOVER,
            activeforeground=RENK_METIN,
            highlightbackground=RENK_KART_KENAR,
            highlightthickness=1,
            padx=18,
            pady=9,
            radius=12,
            cursor="hand2",
            command=self.baslangic_ekrani_ciz,
        ).pack(side="left")

        if self.soru_gecmisi:
            tk.Label(
                kart,
                text=self.t("view_questions"),
                font=(FONT_ANA, 12, "bold"),
                fg=RENK_METIN,
                bg=RENK_KART,
            ).pack(anchor="w", pady=(18, 8))

            liste_dis = tk.Frame(kart, bg=RENK_KART)
            liste_dis.pack(fill="both", expand=True)

            rev_canvas = tk.Canvas(
                liste_dis,
                bg=RENK_KART,
                bd=0,
                highlightthickness=0,
            )
            rev_scroll = tk.Scrollbar(
                liste_dis, orient="vertical", command=rev_canvas.yview
            )
            rev_ic = tk.Frame(rev_canvas, bg=RENK_KART)
            rev_pencere = rev_canvas.create_window((0, 0), window=rev_ic, anchor="nw")
            rev_canvas.configure(yscrollcommand=rev_scroll.set)

            rev_ic.bind(
                "<Configure>",
                lambda _e: rev_canvas.configure(scrollregion=rev_canvas.bbox("all")),
            )
            rev_canvas.bind(
                "<Configure>",
                lambda e: rev_canvas.itemconfigure(rev_pencere, width=e.width),
            )

            rev_canvas.pack(side="left", fill="both", expand=True)
            rev_scroll.pack(side="right", fill="y", padx=(6, 0))

            _rev_tekerlek = self._akici_kaydirma_bagla(rev_canvas, sadece_modalsiz=True)
            self.root.bind_all("<MouseWheel>", _rev_tekerlek)
            self.root.bind_all("<Button-4>", _rev_tekerlek)
            self.root.bind_all("<Button-5>", _rev_tekerlek)

            for idx, kayit in enumerate(self.soru_gecmisi, start=1):
                soru_ver = kayit["soru"]
                dogru_mu = bool(kayit["dogru_mu"])
                yerel_soru, yerel_siklar = self._soru_yerellestir(soru_ver)
                dogru_sik = soru_ver["dogru"]
                dogru_metin = yerel_siklar.get(dogru_sik, "")

                kenar_renk = RENK_DOGRU if dogru_mu else RENK_YANLIS
                cevap_metin_renk = RENK_DOGRU if dogru_mu else RENK_YANLIS_METIN
                kart_arka = RENK_INCELEME_DOGRU_ARKA if dogru_mu else RENK_INCELEME_YANLIS_ARKA

                satir_kart = RoundedCard(
                    rev_ic,
                    bg=kart_arka,
                    highlightbackground=kenar_renk,
                    highlightthickness=2,
                    radius=14,
                    padx=16,
                    pady=11,
                    parent_bg=RENK_KART,
                )
                satir_kart.pack(fill="x", pady=(0, 8))

                q_lbl = tk.Label(
                    satir_kart,
                    text=f"{idx}. {yerel_soru}",
                    font=(FONT_ANA, 10, "bold"),
                    fg=RENK_METIN,
                    bg=kart_arka,
                    wraplength=740,
                    justify="left",
                    anchor="w",
                )
                q_lbl.pack(fill="x", anchor="w")

                a_lbl = tk.Label(
                    satir_kart,
                    text=f"{self.t('correct_answer_short')}: {dogru_metin}",
                    font=(FONT_ANA, 10, "bold"),
                    fg=cevap_metin_renk,
                    bg=kart_arka,
                    wraplength=740,
                    justify="left",
                    anchor="w",
                )
                a_lbl.pack(fill="x", anchor="w", pady=(4, 0))

    def _klavye_dinle(self, event: tk.Event) -> None:
        if self.aktif_modal is not None:
            return
        if self.aktif_ekran != "oyun" or not self.sik_butonlari:
            return
        tus = event.keysym.lower()
        if tus == "p" or (self.oyun_duraklatildi and tus == "escape"):
            self._oyunu_duraklat_degistir()
            return
        if self.oyun_duraklatildi:
            return
        harf_eslesme = {
            "a": "A",
            "1": "A",
            "b": "B",
            "2": "B",
            "c": "C",
            "3": "C",
            "d": "D",
            "4": "D",
        }
        if tus in harf_eslesme and not self.cevaplandi:
            self.sik_secildi(harf_eslesme[tus])
        elif tus in ("return", "space") and self.cevaplandi:
            self.sonraki_soru()


def main() -> None:
    if os.name == "nt" and ctypes is not None:
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Anstion.QuizApp")
        except Exception:
            pass
    root = tk.Tk()
    AnstionOyunu(root)
    root.mainloop()


if __name__ == "__main__":
    main()
