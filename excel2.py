import pandas as pd
import plotly.express as px
import streamlit as st

# ==============================================================================
# 1. KONFIGURASI HALAMAN DASHBOARD
# ==============================================================================
st.set_page_config(
    page_title="Dashboard AwareBot - Polda Sultra",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# 2. MEMBACA DATA DARI FILE EXCEL HARIAN
# ==============================================================================
FILE_EXCEL = "Data_Polda_Sultra_Siap_Dashboard.xlsx"


@st.cache_data
def load_data():
    # Menggunakan st.cache_data agar loading dashboard cepat saat filter diubah
    data = pd.read_excel(FILE_EXCEL)
    # Memastikan kolom Tanggal terbaca sebagai format waktu (Datetime)
    data["Tanggal"] = pd.to_datetime(data["Tanggal"])
    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        f"❌ File '{FILE_EXCEL}' tidak ditemukan! Pastikan Anda sudah menjalankan skrip generator data terlebih dahulu."
    )
    st.stop()

# ==============================================================================
# 3. KEPALA DASHBOARD (HEADER)
# ==============================================================================
st.title("🛡️ Dashboard Analisis Kejahatan Siber - Polda Sultra")
st.markdown(
    "Aplikasi visualisasi data taktis untuk memantau tren penipuan online di wilayah hukum Sulawesi Tenggara."
)
st.write("---")

# ==============================================================================
# 4. SISTEM NAVIGASI & FILTER (SIDEBAR)
# ==============================================================================
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/3/3a/Logo_Polri.png",
    width=100,
)
st.sidebar.title("Navigasi & Filter")
st.sidebar.markdown("Sesuaikan tampilan grafik Anda di bawah ini:")

# Filter Berdasarkan Tahun
list_tahun = sorted(df["Tahun"].unique())
pilihan_tahun = st.sidebar.multiselect(
    "Pilih Tahun Analisis:", options=list_tahun, default=list_tahun
)

# Filter Berdasarkan Modus Kejahatan
list_modus = df["Modus Kejahatan"].unique()
pilihan_modus = st.sidebar.multiselect(
    "Pilih Modus Kejahatan:", options=list_modus, default=list_modus
)

# Menerapkan logika filter ke DataFrame utama
df_filtered = df[
    (df["Tahun"].isin(pilihan_tahun)) & (df["Modus Kejahatan"].isin(pilihan_modus))
]

# Guard Clause: Jika filter kosong
if df_filtered.empty:
    st.warning(
        "⚠️ Tidak ada data yang cocok dengan kombinasi filter yang Anda pilih."
    )
    st.stop()

# ==============================================================================
# 5. KOTAK INFORMASI UTAMA (KPI METRICS)
# ==============================================================================
total_kasus = df_filtered["Jumlah Kasus"].sum()
total_hari = df_filtered["Tanggal"].nunique()
rata_rata_harian = total_kasus / total_hari if total_hari > 0 else 0

m1, m2, m3 = st.columns(3)
with m1:
    st.metric(
        label="Total Akumulasi Kasus (Filter)", value=f"{total_kasus:,} Kasus"
    )
with m2:
    st.metric(
        label="Modus Terbanyak (Filter)",
        value=(
            df_filtered.groupby("Modus Kejahatan")["Jumlah Kasus"]
            .sum()
            .idxmax()
            if not df_filtered.empty
            else "-"
        ),
    )
with m3:
    st.metric(label="Rata-rata Kasus per Hari", value=f"{rata_rata_harian:.2f}")

st.write("---")

# ==============================================================================
# 6. GRAFIK UTAMA: TREN FLUKTUASI HARIAN (LINE CHART)
# ==============================================================================
st.subheader("📈 Tren Fluktuasi Kasus Siber Kontekstual")
st.markdown(
    "*Grafik ini menampilkan pergerakan naik-turun laporan harian yang dipengaruhi oleh faktor sosiologis (Ramadhan, libur akhir tahun, dan siklus gajian).*"
)

# Agregasi data per tanggal untuk grafik garis
df_line = df_filtered.groupby("Tanggal")["Jumlah Kasus"].sum().reset_index()

fig_line = px.line(
    df_line,
    x="Tanggal",
    y="Jumlah Kasus",
    labels={"Tanggal": "Tanggal Kejadian", "Jumlah Kasus": "Jumlah Laporan"},
    template="plotly_white",
    color_discrete_sequence=["#1f77b4"],
)

# Mengatur agar grafik responsif dan interaktif
fig_line.update_layout(
    hovermode="x unified",
    xaxis=dict(rangeselector=dict(buttons=list([
        dict(count=1, label="1m", step="month", stepmode="backward"),
        dict(count=6, label="6m", step="month", stepmode="backward"),
        dict(count=1, label="1y", step="year", stepmode="backward"),
        dict(step="all"),
    ])), type="date"),
)

st.plotly_chart(fig_line, use_container_width=True)
st.write("---")

# ==============================================================================
# 7. GRAFIK ANALISIS: BULANAN VS HARIAN (BAR CHARTS - SIDE BY SIDE)
# ==============================================================================
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Karakteristik Tren Bulanan")
    st.markdown("*Mendeteksi efek musiman (Seasonal Effect) seperti jelang Lebaran.*")

    df_bulan = (
        df_filtered.groupby("Bulan")["Jumlah Kasus"].sum().reset_index()
    )

    # Mengunci urutan bulan kalender agar tidak acak secara alfabet
    urutan_bulan = [
        "Januari",
        "Februari",
        "Maret",
        "April",
        "Mei",
        "Juni",
        "Juli",
        "Agustus",
        "September",
        "Oktober",
        "November",
        "Desember",
    ]

    fig_bar_bulan = px.bar(
        df_bulan,
        x="Bulan",
        y="Jumlah Kasus",
        category_orders={"Bulan": urutan_bulan},
        labels={"Jumlah Kasus": "Total Kasus"},
        color="Jumlah Kasus",
        color_continuous_scale="Blues",
    )
    fig_bar_bulan.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_bar_bulan, use_container_width=True)

with col2:
    st.subheader("📅 Analisis Hari Rawan Kejahatan")
    st.markdown(
        "*Melihat pola perilaku masyarakat saat mengakses media sosial.*"
    )

    df_hari = df_filtered.groupby("Hari")["Jumlah Kasus"].sum().reset_index()

    # Mengunci urutan nama hari
    urutan_hari = [
        "Senin",
        "Selasa",
        "Rabu",
        "Kamis",
        "Jumat",
        "Sabtu",
        "Minggu",
    ]

    fig_bar_hari = px.bar(
        df_hari,
        x="Hari",
        y="Jumlah Kasus",
        category_orders={"Hari": urutan_hari},
        labels={"Jumlah Kasus": "Total Kasus"},
        color="Jumlah Kasus",
        color_continuous_scale="Oranges",
    )
    fig_bar_hari.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_bar_hari, use_container_width=True)

st.write("---")

# ==============================================================================
# 8. GRAFIK PROPORSI: MODUS PENIPUAN (PIE CHART) & TABEL DATA MENTAH
# ==============================================================================
col_pie, col_table = st.columns([2, 3])

with col_pie:
    st.subheader("🍕 Komposisi Modus")
    df_pie = (
        df_filtered.groupby("Modus Kejahatan")["Jumlah Kasus"]
        .sum()
        .reset_index()
    )

    fig_pie = px.pie(
        df_pie,
        values="Jumlah Kasus",
        names="Modus Kejahatan",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig_pie.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

with col_table:
    st.subheader("📋 Sampel Data Transaksional")
    st.markdown("*Data mentah dari file Excel yang lolos penyaringan.*")

    # Menampilkan tabel data yang bisa di-scroll dan di-sort
    df_tabel_tampil = df_filtered.copy()
    df_tabel_tampil["Tanggal"] = df_tabel_tampil["Tanggal"].dt.strftime(
        "%Y-%m-%d"
    )
    st.dataframe(df_tabel_tampil, use_container_width=True, height=280)

# Footer info aplikasi
st.caption(
    "AwareBot Dashboard v2.0 - Memproses data terintegrasi secara dinamis."
)