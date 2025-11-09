import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PIL import Image
import warnings
import os 

warnings.filterwarnings("ignore")

# Layout wide 
st.set_page_config(
    page_title="SQILow: Sistem Rekomendasi Pelatihan Jatim", 
    layout="wide",
)

# Inisialisasi variabel 
pelatihan_df = None
koordinat_df = None
sektor_df = None
image = None
data_loaded_successfully = False

# --- LOAD DATA ---
try:
    data_files = ['data/pelatihan_data.csv', 'data/koordinat_jatim.csv', 'data/sektor_unggulan_jatim.csv']
    image_file = 'assets/banner.png'

    for file in data_files:
        if not os.path.exists(file):
            raise FileNotFoundError(f"File data tidak ditemukan: {file}")
    if not os.path.exists(image_file):
        st.warning(f"File gambar tidak dimuat: {image_file}. Aplikasi akan berjalan tanpa banner.")
        image = None
    else:
        image = Image.open(image_file)

    pelatihan_df = pd.read_csv('data/pelatihan_data.csv') 
    koordinat_df = pd.read_csv('data/koordinat_jatim.csv')
    sektor_df = pd.read_csv('data/sektor_unggulan_jatim.csv')
    
    if pelatihan_df.empty or koordinat_df.empty or sektor_df.empty:
        raise ValueError("Salah satu file data yang dimuat kosong.")

    data_loaded_successfully = True

except FileNotFoundError as e:
    st.error(f"Kesalahan pemuatan data: {e}. Pastikan struktur folder Anda adalah: /data (berisi CSV) dan /assets/banner.png.")
    st.stop()
except ValueError as e:
    st.error(f"Kesalahan data: {e}. Pastikan file CSV Anda memiliki konten.")
    st.stop()
except Exception as e:
    st.error(f"Terjadi kesalahan tak terduga saat memuat data: {e}")
    st.stop()

if not data_loaded_successfully:
    st.stop()

pelatihan_df['konten'] = pelatihan_df['judul'] + " " + pelatihan_df['sektor']


# Fungsi rekomendasi
@st.cache_data
def get_rekomendasi(sektor_text, df):
    tfidf = TfidfVectorizer()
    
    if df.shape[0] == 0:
        return pd.DataFrame() 

    tfidf_matrix = tfidf.fit_transform([sektor_text] + df['konten'].tolist())
    cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    
    df_rekom = df.copy()
    df_rekom['score'] = cosine_sim
    
    return df_rekom.sort_values(by='score', ascending=False).head(6)

# ===== CSS =====
st.markdown("""
<style>
/* 1. Sembunyikan Elemen UI Bawaan Streamlit */
[data-testid="stSidebar"] { display: none !important; }
.css-1kyxreq { display: none !important; } 
footer { visibility: hidden; } 
header { visibility: hidden; } 

/* 2. Latar Belakang & Font Utama */
.stApp {
    /* BACKGROUND PUTIH POLOS */
    background: #FFFFFF !important; 
    color: #0f172a; 
    font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
}
.main {
    /* Menghilangkan background di .main agar .stApp terlihat */
    background: transparent; 
    padding-top: 0rem; 
    margin-top: 60px; 
}


/* 2.5 Header */
.custom-header {
    height: 60px; 
    background: #ffffff; 
    display: flex;
    align-items: center;
    padding: 0 18px;
    border-bottom: 1px solid #f8bbd0; /* Soft Pink Border */
    
    position: fixed; 
    top: 0;
    left: 0;
    width: 100%; 
    z-index: 999; 
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.header-title {
    font-weight: 800; 
    font-size: 20px; 
    color: #880E4F; /* PINK TUA/MAROON */
}
.header-tagline {
    font-weight: 600; 
    font-size: 14px; 
    color: #E91E63; /* BRIGHT PINK */
    margin-left: 15px;
}

/* CSS untuk pemusatan vertikal TEKS (col1) */
.vertical-center-container {
    height: 100%; 
    display: flex;
    flex-direction: column; 
    justify-content: center; /* PUSAT VERTIKAL */
    padding: 10px 0; 
}

/* CSS BARU untuk pemusatan vertikal GAMBAR (col2) */
.image-vertical-center {
    height: 100%; /* Memastikan div mengambil tinggi penuh kolom */
    display: flex;
    align-items: center; /* PUSAT VERTIKAL UNTUK GAMBAR */
    justify-content: center; 
}


h1 { 
    color: #E91E63; /* BRIGHT PINK/FUCHSIA */
    font-size: 2.2em; 
    font-weight: 800; 
    margin-bottom: 0.8em; 
} 
.sqilow-blue {
    color: #880E4F; /* PINK TUA/MAROON */
    display: inline;
}

h2 { color: #880E4F; font-size: 1.8em; margin-top: 0.5em; margin-bottom: 0.5em; } /* PINK TUA */
h3 { color: #E91E63; font-size: 1.4em; margin-top: 1.2em; margin-bottom: 0.5em; } /* BRIGHT PINK */

.card-rekomendasi { 
    background-color: #FBF0F4; /* Latar Card: Softest Pink */
    padding: 18px; 
    border-radius: 10px; 
    box-shadow: 0 4px 10px rgba(0,0,0,0.05); 
    border-left: 4px solid #880E4F; /* BORDER CARD: PINK TUA */
    height: 100%; 
    display: flex; 
    flex-direction: column; 
    justify-content: space-between; 
    min-height: 200px; 
}
/* Mengubah warna st.success (Sektor Unggulan) dan st.info (Pesan Informasi) ke tema pink */
.stSuccess > div { 
    background-color: #fce4ec !important; 
    color: #880E4F !important; 
    font-weight: 600; 
    border: 1px solid #f8bbd0; 
    padding: 10px 15px; 
    border-radius: 6px; 
}
/* Menerapkan !important agar Streamlit tidak meng-override warna info/warning */
.stInfo > div { 
    background-color: #fbe6ec !important; 
    color: #E91E63 !important; 
    border: 1px solid #f8bbd0; 
    padding: 10px 15px; 
    border-radius: 6px; 
}

/* ----------------------------------------------- */
[data-testid="stMetricDelta"] svg { /* Panah Ikon */
    fill: #880E4F !important; /* PINK TUA */
}
[data-testid="stMetricDelta"] { /* Teks Delta */
    color: #880E4F !important; /* PINK TUA */
    font-weight: 600; 
}
/* ----------------------------------------------- */


/* Mengganti warna icon map*/
.stButton>button {
    background-color: #E91E63; 
    color: white;
}
.stButton>button:hover {
    background-color: #880E4F; 
}

</style>
""", unsafe_allow_html=True)


# ===== HEADER KUSTOM UNTUK KONTEN UTAMA =====
st.markdown("""
<div class="custom-header">
    <div class="header-title">SQILow</div>
    <div class="header-tagline">| Unlock Your Skill, Unlock Your Future</div>
</div>
""", unsafe_allow_html=True)
# ===============================================================

# ===== session_state =====
if 'show_rekomendasi' not in st.session_state:
    st.session_state.show_rekomendasi = False

# --- FUNGSI HALAMAN ---

def halaman_awal():
    col1, col2 = st.columns([3, 2], gap="large") 
    
    with col1:
        st.markdown("""
            <div class="vertical-center-container">
                <h1>
                    <span class="sqilow-blue">SQILow</span>: Sistem Rekomendasi Pelatihan Kerja Jawa Timur
                </h1>
                <p>
                    <b>SQILow</b> adalah platform yang dirancang untuk mengatasi tantangan pengangguran di Kabupaten/Kota se-Jawa Timur. Kami menghubungkan Anda dengan <b>pelatihan kerja</b> yang sesuai dengan <b>sektor-sektor unggulan</b> yang sedang berkembang di daerah Anda.
                </p>
        """, unsafe_allow_html=True) 
        
        # Komponen Streamlit (Tombol) di sini
        if st.button("MULAI SEKARANG", key="start_now_main"):
            st.session_state.show_rekomendasi = True

        st.markdown("""
                </div> </div> """, unsafe_allow_html=True)

    with col2:
        if image:
            st.markdown("""
                <div class="image-vertical-center">
            """, unsafe_allow_html=True)
            st.image(image, caption="Meningkatkan Kompetensi Kerja Jatim", use_container_width=True)
            st.markdown("""
                </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Gambar banner tidak dimuat.")
    
    st.markdown("<div style='margin-top: 1.5rem; margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True) 


def halaman_rekomendasi():
    global pelatihan_df
    
    st.title("Rekomendasi Pelatihan Kerja")
    st.markdown("""
        <p>
            Pilih lokasi Anda untuk mendapatkan informasi Sektor Unggulan dan Pelatihan yang paling relevan.
        </p>
    """, unsafe_allow_html=True)

    # Menyesuaikan kolom untuk navigasi dan seleksi
    col_select, col_button, _ = st.columns([2.5, 1.5, 6.0])
    
    selected_kab_input = None
    
    with col_select:
        kabupaten_list = sorted(sektor_df['Kabupaten/Kota'].unique())
        
        default_index = None
        if 'selected_kab' in st.session_state and st.session_state.selected_kab in kabupaten_list:
            default_index = kabupaten_list.index(st.session_state.selected_kab)
        
        # Selectbox (Pemilihan Kabupaten/Kota)
        selected_kab_input = st.selectbox("Pilih Kabupaten/Kota", kabupaten_list, key="select_kab_input", index=default_index, placeholder="Pilih daerah Anda...") 
    
    
    with col_button:
        # Menambahkan spacer agar tombol sejajar dengan selectbox
        st.markdown('<div style="height: 29px;"></div>', unsafe_allow_html=True) 
        
        # Tombol TAMPILKAN REKOMENDASI
        if st.button("Rekomendasi", key="get_rekom", disabled=selected_kab_input is None, use_container_width=True):
            # Logika untuk menjalankan rekomendasi
            if selected_kab_input is not None:
                st.session_state.show_rekomendasi = True
                st.session_state.selected_kab = selected_kab_input 

    
    # --- TAMPILAN REKOMENDASI DIMULAI DI SINI ---
    
    # Hanya tampilkan rekomendasi jika Kabupaten/Kota sudah dipilih
    if 'selected_kab' in st.session_state and st.session_state.selected_kab is not None:
        selected_kab = st.session_state.selected_kab
        
        st.markdown("<div style='margin-top: 2rem; margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)


        try:
            sektor = sektor_df[sektor_df['Kabupaten/Kota'] == selected_kab].iloc[0]
            koordinat = koordinat_df[koordinat_df['Kabupaten/Kota'] == selected_kab].iloc[0]
        except IndexError:
            st.error(f"Data sektor atau koordinat tidak ditemukan untuk **{selected_kab}**.")
            return

        col_info, col_map = st.columns([1, 2], gap="large")

        with col_info:
            st.subheader("Informasi Wilayah")
    
            st.metric(label="Kabupaten/Kota Terpilih", value=selected_kab, delta="Jawa Timur") 



            st.markdown("<h3>Sektor Unggulan Daerah</h3>", unsafe_allow_html=True)
            sektor_ung = sektor['Sektor Unggulan']
            sektor_bersih = sektor_ung.replace('<b>', '').replace('</b>', '').strip()
            
            # Sektor Unggulan 
            st.markdown(f"""
            <div class="stSuccess">
                <div><b>{sektor_bersih}</b></div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"<small style='color:#777;'>Sektor ini memiliki potensi pertumbuhan tertinggi di {selected_kab}.</small>", unsafe_allow_html=True)

        with col_map:
            st.subheader("Lokasi Kabupaten/Kota")
            lat, lon = koordinat['Latitude'], koordinat['Longitude']
            
            m = folium.Map(location=[lat, lon], zoom_start=10)
            folium.Marker([lat, lon], popup=selected_kab, icon=folium.Icon(color='blue')).add_to(m)
            
            st_folium(m, width=500, height=350)
            
        st.markdown("<div style='margin-top: 1.5rem; margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)

        st.subheader(f"Rekomendasi Pelatihan Terbaik untuk Sektor: {sektor_bersih}")
        
        rekomendasi = get_rekomendasi(sektor_bersih, pelatihan_df)

        if rekomendasi.empty:
            st.markdown("""
            <div class="stInfo">
                <div>Tidak ditemukan pelatihan yang relevan dalam data yang tersedia.</div>
            </div>
            """, unsafe_allow_html=True)
            
        cols = st.columns(3)
        for idx, (_, row) in enumerate(rekomendasi.iterrows()):
            with cols[idx % 3]:
                score_match = int(row['score']*100) if 'score' in row else 0
                st.markdown(f"""
                <div class="card-rekomendasi">
                    <div>
                        <h4 class="card-title">{(idx + 1)}. {row['judul'].title()}</h4>
                        <p style='font-size:0.95em; color:#555;'>Sektor: <b>{row['sektor'].title()}</b></p>
                    </div>
                    <div class="card-link" style="margin-top: 10px;">
                        <a href="{row['link_pelatihan']}" target="_blank">Akses Pelatihan ({score_match}% Match)</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)


        st.markdown("<div style='margin-top: 2rem; margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)
        
        # Tombol Kembali Beranda
        col_back_btn, _ = st.columns([2, 8])
        with col_back_btn:
            if st.button("Kembali ke Beranda", key="back_home_rekomendasi_bottom", use_container_width=True):
                 st.session_state.show_rekomendasi = False
                 return # Keluar dari fungsi setelah tombol diklik
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True) 


    else:
        st.markdown("""
        <div class="stInfo">
            <div>Silakan pilih Kabupaten/Kota Anda di kolom di atas dan klik 'Rekomendasi'.</div>
        </div>
        """, unsafe_allow_html=True)

# ===== Logika halaman utama =====
if not st.session_state.show_rekomendasi:
    halaman_awal()
else:
    halaman_rekomendasi()