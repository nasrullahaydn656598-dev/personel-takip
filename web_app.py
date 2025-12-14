import streamlit as st
import pandas as pd
import os
from datetime import datetime

# -----------------------------------------------------------
# AYARLAR VE ŞİFRELER
# -----------------------------------------------------------
DOSYA_ADI = "izin_takip.xlsx"

# YÖNETİCİ BİLGİLERİ (Senin Belirlediğin)
ADMIN_USER = "van112"
ADMIN_PASS = "van1126565"

st.set_page_config(page_title="İzin & Rapor Sistemi", page_icon="📝", layout="wide")

# -----------------------------------------------------------
# VERİTABANI YÖNETİMİ (EXCEL)
# -----------------------------------------------------------
class DataManager:
    def __init__(self):
        self.check_db()

    def check_db(self):
        """Excel dosyası yoksa oluşturur"""
        if not os.path.exists(DOSYA_ADI):
            df = pd.DataFrame(columns=[
                "ID", "Ad Soyad", "Talep Türü", "Başlangıç Tarihi", 
                "Bitiş Tarihi", "Açıklama", "Talep Tarihi", "Durum"
            ])
            df.to_excel(DOSYA_ADI, index=False)

    def load_data(self):
        """Verileri çeker"""
        try:
            return pd.read_excel(DOSYA_ADI)
        except:
            return pd.DataFrame()

    def save_data(self, df):
        """Verileri kaydeder"""
        df.to_excel(DOSYA_ADI, index=False)

    def add_request(self, ad_soyad, tur, baslangic, bitis, aciklama):
        """Yeni talep ekler"""
        df = self.load_data()
        new_id = 1
        if not df.empty:
            new_id = df["ID"].max() + 1
            
        new_data = {
            "ID": new_id,
            "Ad Soyad": ad_soyad,
            "Talep Türü": tur,
            "Başlangıç Tarihi": baslangic.strftime("%d.%m.%Y"),
            "Bitiş Tarihi": bitis.strftime("%d.%m.%Y"),
            "Açıklama": aciklama,
            "Talep Tarihi": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "Durum": "Beklemede ⏳" # İlk kayıt her zaman beklemede olur
        }
        
        new_row = pd.DataFrame([new_data])
        df = pd.concat([df, new_row], ignore_index=True)
        self.save_data(df)

db = DataManager()

# -----------------------------------------------------------
# ARAYÜZ SEÇİMİ (GİRİŞ EKRANI)
# -----------------------------------------------------------
st.title("📝 Personel İzin ve Rapor Sistemi")

# Sekmelerle Giriş Yöntemi Seçimi
giris_tabi, personel_tabi = st.tabs(["🔐 Yönetici Girişi", "👤 Personel Girişi"])

# --- 1. YÖNETİCİ EKRANI (SENİN KISMIN) ---
with giris_tabi:
    st.header("Yönetici Paneli")
    
    # Session State kontrolü (Giriş yapıldı mı?)
    if 'admin_logged_in' not in st.session_state:
        st.session_state['admin_logged_in'] = False

    if not st.session_state['admin_logged_in']:
        kadi = st.text_input("Kullanıcı Adı", key="admin_user")
        sifre = st.text_input("Şifre", type="password", key="admin_pass")
        
        if st.button("Yönetici Girişi Yap"):
            if kadi == ADMIN_USER and sifre == ADMIN_PASS:
                st.session_state['admin_logged_in'] = True
                st.success("Giriş Başarılı!")
                st.rerun()
            else:
                st.error("Hatalı kullanıcı adı veya şifre!")
    else:
        # Yönetici Giriş Yapmışsa Burası Çalışır
        st.success(f"Hoşgeldin Yönetici: {ADMIN_USER}")
        if st.button("Çıkış Yap"):
            st.session_state['admin_logged_in'] = False
            st.rerun()
            
        st.divider()
        st.subheader("📋 Gelen Talepleri Onayla/Reddet")
        st.info("💡 Tablodaki 'Durum' sütununa tıklayarak 'Onaylandı' veya 'Reddedildi' seçebilirsiniz.")

        df = db.load_data()
        
        if not df.empty:
            # Önce Bekleyenleri Göster (Sıralama)
            df = df.sort_values(by="Durum", ascending=True) 

            # DÜZENLENEBİLİR TABLO
            edited_df = st.data_editor(
                df,
                use_container_width=True,
                disabled=["ID", "Ad Soyad", "Talep Türü", "Tarih"], # Bu alanları yönetici değiştirmesin
                column_config={
                    "Durum": st.column_config.SelectboxColumn(
                        "Onay Durumu",
                        help="Talebi onaylayın veya reddedin",
                        width="medium",
                        options=["Beklemede ⏳", "Onaylandı ✅", "Reddedildi ❌"],
                        required=True,
                    )
                }
            )
            
            # Kaydet Butonu
            if st.button("💾 Değişiklikleri Kaydet", type="primary"):
                db.save_data(edited_df)
                st.success("İşlemler kaydedildi ve Excel güncellendi!")
                st.rerun()
        else:
            st.info("Henüz hiç talep yok.")

# --- 2. PERSONEL EKRANI (TALEP GİRİŞİ) ---
with personel_tabi:
    st.header("Personel Talep Formu")
    st.write("Lütfen izin veya rapor talebinizi aşağıya giriniz.")
    
    with st.form("talep_formu", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            p_ad = st.text_input("Adınız Soyadınız")
            p_tur = st.selectbox("Talep Türü", ["Yıllık İzin", "Rapor", "Mazeret İzni", "Diğer"])
        with col2:
            d_bas = st.date_input("Başlangıç Tarihi")
            d_bit = st.date_input("Bitiş Tarihi")
            
        p_aciklama = st.text_area("Açıklama (Neden?)")
        
        submit = st.form_submit_button("Talebi Gönder 🚀")
        
        if submit:
            if p_ad and p_aciklama:
                db.add_request(p_ad, p_tur, d_bas, d_bit, p_aciklama)
                st.success(f"Sayın {p_ad}, talebiniz yönetici onayına gönderildi!")
            else:
                st.warning("Lütfen Ad-Soyad ve Açıklama alanlarını doldurunuz.")

    st.divider()
    st.subheader("🔍 Son Eklenen Taleplerin Durumu")
    # Personel sadece durumu görsün, değiştiremesin diye normal tablo kullanıyoruz
    df_view = db.load_data()
    if not df_view.empty:
        st.dataframe(df_view[["Ad Soyad", "Talep Türü", "Durum", "Talep Tarihi"]].tail(5), use_container_width=True)