import streamlit as st
import pandas as pd
import os
import shutil
from datetime import datetime
import matplotlib.pyplot as plt

# -----------------------------------------------------------
# AYARLAR VE SABİTLER
# -----------------------------------------------------------
DOSYA_ADI = "personel_takip.xlsx"
YEDEK_KLASORU = "backup"
ADMIN_USER = "admin"
ADMIN_PASS = "1234"

st.set_page_config(page_title="Personel Yönetim Sistemi", page_icon="👥", layout="wide")

# -----------------------------------------------------------
# VERİ YÖNETİMİ
# -----------------------------------------------------------
class DataManager:
    def __init__(self):
        self.check_db()

    def check_db(self):
        if not os.path.exists(DOSYA_ADI):
            df = pd.DataFrame(columns=["ID", "TC", "Ad", "Soyad", "Telefon", "Birimi", "Branşı", "Görevlendirme", "Tarih", "Durum"])
            df.to_excel(DOSYA_ADI, index=False)

    def load_data(self):
        try:
            return pd.read_excel(DOSYA_ADI)
        except:
            return pd.DataFrame()

    def add_personnel(self, data_dict):
        df = self.load_data()
        new_id = 1
        if not df.empty:
            new_id = df["ID"].max() + 1
        data_dict["ID"] = new_id
        new_row = pd.DataFrame([data_dict])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_excel(DOSYA_ADI, index=False)

    def delete_personnel(self, p_id):
        df = self.load_data()
        if not df.empty:
            df = df[df["ID"] != p_id]
            df.to_excel(DOSYA_ADI, index=False)

db = DataManager()

# -----------------------------------------------------------
# GİRİŞ EKRANI
# -----------------------------------------------------------
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

def login():
    st.title("🔐 Güvenli Giriş")
    user = st.text_input("Kullanıcı Adı")
    passe = st.text_input("Şifre", type="password")
    if st.button("Giriş Yap"):
        if user == ADMIN_USER and passe == ADMIN_PASS:
            st.session_state['logged_in'] = True
            st.rerun()
        else:
            st.error("Hatalı Giriş")

def main_app():
    st.title("📱 Personel Sistemi")
    if st.button("Çıkış Yap"):
        st.session_state['logged_in'] = False
        st.rerun()
        
    tab1, tab2 = st.tabs(["📊 Özet", "👥 İşlemler"])
    df = db.load_data()

    with tab1:
        if not df.empty:
            st.metric("Toplam Personel", len(df))
            st.bar_chart(df["Birimi"].value_counts())
        else:
            st.info("Veri yok.")

    with tab2:
        with st.form("ekle", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                tc = st.text_input("TC"); ad = st.text_input("Ad"); soyad = st.text_input("Soyad"); tel = st.text_input("Telefon")
            with c2:
                birim = st.text_input("Birim"); brans = st.text_input("Branş"); gorev = st.text_input("Görev"); durum = st.selectbox("Durum", ["Aktif", "Pasif"])
            
            if st.form_submit_button("Kaydet"):
                db.add_personnel({"TC": tc, "Ad": ad, "Soyad": soyad, "Telefon": tel, "Birimi": birim, "Branşı": brans, "Görevlendirme": gorev, "Tarih": datetime.now().strftime("%Y-%m-%d"), "Durum": durum})
                st.success("Eklendi")
                st.rerun()
        
        st.dataframe(df, use_container_width=True)
        
        # Silme
        if not df.empty:
            sil_id = st.number_input("Silinecek ID", min_value=1, step=1)
            if st.button("Sil"):
                db.delete_personnel(sil_id)
                st.warning("Silindi")
                st.rerun()

if not st.session_state['logged_in']:
    login()
else:
    main_app()