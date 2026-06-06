import streamlit as st
import pandas as pd
import plotly.express as px

# 1. KONFIGURASI HALAMAN UTAMA STREAMLIT
st.set_page_config(
    page_title="AWARE BOT - Dashboard Tren Kejahatan Siber",
    page_icon="📊",
    layout="wide"
)

# Header Aplikasi
st.title("📊 Multi-Source Dashboard Analisis Tren Kejahatan Siber")
st.subheader("Kota Kendari - Polda Sultra")
st.markdown("---")

# Definisikan nama file Excel verbatim sesuai file tugas
FILE_EXCEL = "Data_Polda_Sultra_AwareBot.xlsx"

# Fungsi cache untuk membaca data Excel agar loading aplikasi cepat
@st.cache_data
def load_data(file_path, sheet_name):
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        return df
    except Exception as e:
        st.error(f"Gagal membaca sheet '{sheet_name}': {e}")
        return None


# =======================================================================
# SECTION 1: TREN KASUS PER TAHUN (LINE CHART - FULL WIDTH)
# =======================================================================
st.header("📈 Tren Kasus Per Tahun")
df_tren = load_data(FILE_EXCEL, "Tren_Kasus")

if df_tren is not None:
    fig_tren = px.line(
        df_tren, 
        x="Tahun", 
        y="Jumlah_Kasus", 
        markers=True,
        title="Perkembangan Jumlah Kasus Kejahatan Siber di Kendari",
        labels={"Jumlah_Kasus": "Jumlah Kasus", "Tahun": "Tahun"},
        template="plotly_white"
    )
    # Memaksa sumbu X membaca tahun sebagai kategori (bukan angka pecahan)
    fig_tren.update_layout(xaxis_type='category')
    st.plotly_chart(fig_tren, use_container_width=True)

st.markdown("---")


# =======================================================================
# SECTION 2: KARAKTERISTIK KASUS DAN MEDIA (2 KOLOM)
# =======================================================================
col1, col2 = st.columns(2)

with col1:
    st.header("🛍️ Jenis Penipuan Tertinggi")
    df_jenis = load_data(FILE_EXCEL, "Jenis_Penipuan")
    
    if df_jenis is not None:
        # Diurutkan dari persentase terbesar ke terkecil
        df_jenis = df_jenis.sort_values(by="Persentase", ascending=True)
        fig_jenis = px.bar(
            df_jenis,
            x="Persentase",
            y="Jenis",
            orientation='h',
            title="Persentase Jenis Penipuan Online",
            text="Persentase",
            color="Persentase",
            color_continuous_scale="viridis"
        )
        fig_jenis.update_traces(texttemplate='%{text}%', textposition='outside')
        st.plotly_chart(fig_jenis, use_container_width=True)

with col2:
    st.header("📱 Media Utama Pelaku")
    df_media = load_data(FILE_EXCEL, "Media_Pelaku")
    
    if df_media is not None:
        df_media = df_media.sort_values(by="Persentase", ascending=True)
        fig_media = px.bar(
            df_media,
            x="Persentase",
            y="Media",
            orientation='h',
            title="Media Sosmed/Platform Paling Sering Digunakan Pelaku",
            text="Persentase",
            color="Persentase",
            color_continuous_scale="cividis"
        )
        fig_media.update_traces(texttemplate='%{text}%', textposition='outside')
        st.plotly_chart(fig_media, use_container_width=True)

st.markdown("---")


# =======================================================================
# SECTION 3: DEMOGRAFI KORBAN (3 KOLOM UNTUK DETAIL LEBIH LENGKAP)
# =======================================================================
col3, col4, col5 = st.columns(3)

with col3:
    st.header("👥 Rentang Usia Korban")
    df_usia = load_data(FILE_EXCEL, "Usia_Korban")
    
    if df_usia is not None:
        fig_usia = px.bar(
            df_usia,
            x="Usia",
            y="Douglas" if "Douglas" in df_usia.columns else "Jumlah", # Antisipasi otomatis nama kolom jumlah
            title="Distribusi Rentang Usia Korban",
            labels={"Jumlah": "Jumlah Korban"},
            color="Usia",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_usia, use_container_width=True)

with col4:
    st.header("💼 Profesi / Pekerjaan")
    df_pekerjaan = load_data(FILE_EXCEL, "Pekerjaan")
    
    if df_pekerjaan is not None:
        df_pekerjaan = df_pekerjaan.sort_values(by="Jumlah", ascending=False)
        fig_pekerjaan = px.bar(
            df_pekerjaan,
            x="Pekerjaan",
            y="Jumlah",
            title="Jumlah Korban Berdasarkan Profesi",
            color="Jumlah",
            color_continuous_scale="Reds"
        )
        st.plotly_chart(fig_pekerjaan, use_container_width=True)

with col5:
    st.header("🪪 Jenis Kelamin Korban")
    df_jk = load_data(FILE_EXCEL, "Jenis_Kelamin")
    
    if df_jk is not None:
        # Menggunakan Donut/Pie Chart agar visualisasi variatif tidak bosan batang terus
        fig_jk = px.pie(
            df_jk,
            names="Jenis_Kelamin",
            values="Persentase",
            title="Persentase Korban Berdasarkan Gender",
            hole=0.4,
            color_discrete_sequence=["#1f77b4", "#ff7f0e"]
        )
        st.plotly_chart(fig_jk, use_container_width=True)