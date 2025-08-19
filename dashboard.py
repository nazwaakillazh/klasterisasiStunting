import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import geopandas as gpd
from shapely import wkt
import folium
from folium import GeoJsonTooltip
from streamlit_folium import st_folium
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler

# ==== SETUP ====
st.set_page_config(page_title="Dashboard Klasterisasi Stunting", layout="centered")

# ==== LOGO FILES ====
logo_files = [
    "logoKemdiktisaintek.png",
    "logoDiktisaintek.png",
    "logoBelmawa.png",
    "logoTelkom.png",
    "logoGemastik.png",
    "logoGunadarma.jpg"
]

# ==== HEADER ====
def show_header():
    st.markdown(
        "<h1 style='margin-bottom:4px; text-align:center;'>Dashboard Klasterisasi Kabupaten/Kota Berisiko Stunting</h1>",
        unsafe_allow_html=True)
    cols_logo = st.columns(6)
    for idx, file in enumerate(logo_files):
        with cols_logo[idx]:
            st.image(file, width=80 if idx != 5 else 80)

# ==== LOAD DATA ====
@st.cache_data
def load_df():
    return pd.read_csv("hasilKlasterisasi.csv")

@st.cache_data
def load_geomap():
    df = pd.read_csv("hasilGeomap.csv")
    df['geometry'] = df['geometry'].apply(wkt.loads)
    return gpd.GeoDataFrame(df, geometry='geometry', crs="EPSG:4326")

df = load_df()
df_geomap = load_geomap()

# ==== CONSTANTS ====
COLOR_TINGGI = "#ff6961"
COLOR_SEDANG = "#FFD700"
COLOR_RENDAH = "#008000"
warna_klaster = {
    "Klaster Stunting Tinggi": COLOR_TINGGI,
    "Klaster Stunting Sedang": COLOR_SEDANG,
    "Klaster Stunting Rendah": COLOR_RENDAH
}

# ==== SIDEBAR ====
st.sidebar.title("📚 Navigasi Menu")
page = st.sidebar.radio(
    "Pilih Halaman",
    ["Sebaran Wilayah", "Analisis Klasterisasi", "Tentang Dashboard"]
)
st.sidebar.markdown("---")
st.sidebar.header("🎯 Filter Data")
search_kab = st.sidebar.text_input("Cari Kabupaten/Kota")
provinsi_list = ['Semua'] + sorted(df['NAMA_PROVINSI'].unique())
prov_filter = st.sidebar.selectbox("Provinsi", provinsi_list)
min_stunt = float(df['Stunting_Ratio'].min())
max_stunt = float(df['Stunting_Ratio'].max())
rasio_range = st.sidebar.slider(
    'Rasio Stunting (%)', min_value=0.0, max_value=float(max_stunt),
    value=(0.0, float(max_stunt)), step=0.1
)

# ==== INFORMASI ====
st.sidebar.markdown("---")
st.sidebar.header("ℹ️ Informasi")
with st.sidebar.expander("Informasi"):
    st.markdown("""
- **Klaster Stunting Tinggi/Sedang/Rendah**: Hasil pengelompokan wilayah berbasis risiko stunting.
- **Rasio Stunting (%)**: Persebaran stunting di tiap kabupaten/kota.
- **Skor Tata Kelola Stunting**: Penilaian tata kelola kabupaten terkait program penurunan stunting.
- **Sumber Dataset**: Kementerian Desa, Pembangunan Daerah Tertinggal, dan Transmigrasi (2023).
    """)

# ==== FILTER DATA FUNCTION ====
def filter_data(df, prov_filter, rasio_range, search_kab):
    filtered = df.copy()
    if prov_filter != 'Semua':
        filtered = filtered[filtered['NAMA_PROVINSI'] == prov_filter]
    filtered = filtered[
        (filtered['Stunting_Ratio'] >= rasio_range[0]) &
        (filtered['Stunting_Ratio'] <= rasio_range[1])
    ]
    if search_kab:
        filtered = filtered[filtered['NAMA_KABUPATEN'].str.contains(search_kab, case=False, na=False)]
    return filtered

df_filtered = filter_data(df, prov_filter, rasio_range, search_kab)
geomap_filtered = filter_data(df_geomap, prov_filter, rasio_range, search_kab)

# ==== FOOTER ====
def show_footer():
    st.markdown("""
    <hr style="margin-top:32px;margin-bottom:0px;">
    <div style='text-align:center; font-size:13px; color:gray; margin-top:8px;'>
        Dikembangkan oleh tim <b>insyaAllah menang</b> untuk Kompetisi Gemastik ke-18.<br>
        <span style="font-size:12px;">© 2025</span>
    </div>
    """, unsafe_allow_html=True)

# ==== PAGE: SEBARAN WILAYAH ====
if page == "Sebaran Wilayah":
    show_header()
    st.write("")

    total_kab = len(df_filtered)
    klaster_tinggi = (df_filtered['cluster_stunting_desc'] == "Klaster Stunting Tinggi").sum()
    klaster_sedang = (df_filtered['cluster_stunting_desc'] == "Klaster Stunting Sedang").sum()
    klaster_rendah = (df_filtered['cluster_stunting_desc'] == "Klaster Stunting Rendah").sum()

    cols = st.columns(4)
    with cols[0]:
        st.markdown(f"""
        <div style='text-align:center'>
            <span style="font-size:34px; font-weight:bold; color:#1a237e;">{total_kab}</span><br>
            <span style="font-size:16px;">Total Kabupaten/Kota</span>
        </div>""", unsafe_allow_html=True)
    with cols[1]:
        st.markdown(f"""
        <div style='text-align:center'>
            <span style="font-size:34px; font-weight:bold; color:#ff6961;">{klaster_tinggi}</span><br>
            <span style="font-size:16px;">Klaster Stunting Tinggi</span>
        </div>""", unsafe_allow_html=True)
    with cols[2]:
        st.markdown(f"""
        <div style='text-align:center'>
            <span style="font-size:34px; font-weight:bold; color:#FFD700;">{klaster_sedang}</span><br>
            <span style="font-size:16px;">Klaster Stunting Sedang</span>
        </div>""", unsafe_allow_html=True)
    with cols[3]:
        st.markdown(f"""
        <div style='text-align:center'>
            <span style="font-size:34px; font-weight:bold; color:#008000;">{klaster_rendah}</span><br>
            <span style="font-size:16px;">Klaster Stunting Rendah</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("### Sebaran Klaster Stunting")

    if not geomap_filtered.empty:
        geomap_filtered = geomap_filtered.copy()
        geomap_filtered["Provinsi"] = geomap_filtered["NAMA_PROVINSI"].str.title()
        geomap_filtered["Kabupaten"] = geomap_filtered["NAMA_KABUPATEN"].str.title()
        geomap_filtered["Stunting"] = geomap_filtered["Stunting_Ratio"].apply(lambda x: f"{x:.2f}%")

        def buat_peta_folium(gdf, cluster_column, warna_klaster):
            m = folium.Map(location=[-2.5, 117], zoom_start=5)
            folium.GeoJson(
                gdf,
                style_function=lambda feature: {
                    "fillColor": warna_klaster.get(feature["properties"][cluster_column], "lightgrey"),
                    "color": "black",
                    "weight": 0.3,
                    "fillOpacity": 0.6,
                },
                tooltip=GeoJsonTooltip(
                    fields=["Provinsi", "Kabupaten", cluster_column, "Stunting"],
                    aliases=["Provinsi:", "Kabupaten/Kota:", "Klaster:", "Rasio Stunting:"],
                    sticky=True
                )
            ).add_to(m)
            folium.LayerControl().add_to(m)
            return m

        m = buat_peta_folium(geomap_filtered, "cluster_stunting_desc", warna_klaster)
        st_folium(m, width=950, height=500)
    else:
        st.warning("Tidak ada data yang cocok dengan filter yang dipilih.")

    # === HIGHLIGHT INSIGHT (Tinggi, Sedang, Rendah) ===
    st.markdown("### Highlight Insight")
    def top_prov_by_cluster(df_in: pd.DataFrame, cluster_label: str):
        sub = df_in[df_in['cluster_stunting_desc'] == cluster_label]
        if sub.empty:
            return None, 0
        counts = (
            sub.groupby('NAMA_PROVINSI')['NAMA_KABUPATEN']
            .nunique()
            .sort_values(ascending=False)
        )
        top_val = int(counts.iloc[0])
        leaders = counts[counts == top_val].index.tolist()
        leaders_title = ", ".join([p.title() for p in leaders])
        return leaders_title, top_val

    def render_line(df_in, label_code: str, label_text: str):
        prov, n = top_prov_by_cluster(df_in, label_code)
        if prov and n > 0:
            st.markdown(
                f"Provinsi dengan jumlah klaster **{label_text}** terbanyak: "
                f"**{prov}** (**{n} Kabupaten/Kota**)."
            )
        else:
            st.markdown(
                f"Provinsi dengan jumlah klaster **{label_text}** terbanyak: "
            )

    render_line(df_filtered, "Klaster Stunting Tinggi", "tinggi")
    render_line(df_filtered, "Klaster Stunting Sedang", "sedang")
    render_line(df_filtered, "Klaster Stunting Rendah", "rendah")

    st.markdown("### Distribusi Klaster Stunting per Provinsi")
    distribusi = df_filtered.groupby(['NAMA_PROVINSI', 'cluster_stunting_desc']).size().unstack(fill_value=0)
    distribusi.index = distribusi.index.str.title()
    if not distribusi.empty:
        fig_distribusi = px.bar(
            distribusi,
            barmode="group",
            color_discrete_map=warna_klaster,
            height=400
        )
        for trace in fig_distribusi.data:
            klaster = trace.name
            trace.hovertemplate = (
                f"<b>Klaster:</b> {klaster}<br>"
                "<b>Provinsi:</b> %{x}<br>"
                "<b>Jumlah:</b> %{y} Kabupaten/Kota <extra></extra>"
            )
        fig_distribusi.update_layout(
            xaxis_title="Provinsi",
            yaxis_title="Jumlah Kabupaten/Kota",
            legend_title="Klaster Stunting",
            xaxis_tickangle=45
        )
        st.plotly_chart(fig_distribusi, use_container_width=True)

    else:
        st.info("Tidak ada data distribusi untuk filter saat ini.")

    st.markdown("### Top 10 Kabupaten/Kota dengan Rasio Stunting Tertinggi & Terendah")
    top10 = df_filtered.sort_values(by='Stunting_Ratio', ascending=False).head(10).copy()
    bottom10 = df_filtered.sort_values(by='Stunting_Ratio', ascending=True).head(10).copy()
    top10["Kabupaten"] = top10["NAMA_KABUPATEN"].str.title()
    bottom10["Kabupaten"] = bottom10["NAMA_KABUPATEN"].str.title()
    top10["Stunting"] = top10["Stunting_Ratio"].apply(lambda x: f"{x:.2f}%")
    bottom10["Stunting"] = bottom10["Stunting_Ratio"].apply(lambda x: f"{x:.2f}%")

    cols_top = st.columns(2)
    with cols_top[0]:
        fig_top10 = px.bar(
            top10, x='Kabupaten', y='Stunting_Ratio', text_auto='.1f',
            color_discrete_sequence=[COLOR_TINGGI]
        )
        fig_top10.update_traces(
            textfont_size=12,
            hovertemplate="<b>Kabupaten:</b> %{x}<br><b>Rasio Stunting:</b> %{customdata[0]}",
            customdata=top10[["Stunting"]].values
        )
        fig_top10.update_xaxes(tickangle=-20, tickfont=dict(size=12, family="Arial"))
        fig_top10.update_layout(
            xaxis_title="", yaxis_title="Rasio Stunting", height=380
        )
        st.plotly_chart(fig_top10, use_container_width=True)
    with cols_top[1]:
        fig_bottom10 = px.bar(
            bottom10, x='Kabupaten', y='Stunting_Ratio', text_auto='.1f',
            color_discrete_sequence=[COLOR_RENDAH]
        )
        fig_bottom10.update_traces(
            textfont_size=12,
            hovertemplate="<b>Kabupaten:</b> %{x}<br><b>Rasio Stunting:</b> %{customdata[0]}",
            customdata=bottom10[["Stunting"]].values
        )
        fig_bottom10.update_xaxes(tickangle=-20, tickfont=dict(size=12, family="Arial"))
        fig_bottom10.update_layout(
            xaxis_title="", yaxis_title="Rasio Stunting", height=380
        )
        st.plotly_chart(fig_bottom10, use_container_width=True)

    st.markdown("### Daftar Kabupaten/Kota per Klaster")
    clusters = ['Klaster Stunting Tinggi', 'Klaster Stunting Sedang', 'Klaster Stunting Rendah']
    selected_cluster = st.selectbox("Pilih Klaster", clusters, key="list_klaster")
    df_klaster = df_filtered[df_filtered['cluster_stunting_desc'] == selected_cluster]
    show_cols = ['NAMA_PROVINSI', 'NAMA_KABUPATEN', 'Stunting_Ratio']
    st.dataframe(
        df_klaster[show_cols].rename(columns={
            'NAMA_PROVINSI': 'Provinsi',
            'NAMA_KABUPATEN': 'Kabupaten/Kota',
            'Stunting_Ratio': 'Rasio Stunting (%)'
        }), use_container_width=True, hide_index=True
    )
    show_footer()

# ==== PAGE: ANALISIS KLASTERISASI ====
elif page == "Analisis Klasterisasi":
    show_header()
    st.write("")
    st.markdown("### Karakteristik & Rekomendasi Kebijakan per Klaster")

    profil_cols = [
        'Stunting_Ratio','indeks_risiko_stunting_gabungan','persen_ibu_kek','persen_remaja_anemia',
        'persen_imunisasi_lengkap_anak','persen_air_bersih','persen_jamban_sehat','skor_tata_kelola_stunting_kabupaten'
    ]
    cluster_names = ['Klaster Stunting Tinggi', 'Klaster Stunting Sedang', 'Klaster Stunting Rendah']
    cluster_rec = {
        "Klaster Stunting Tinggi": [
            "Perbaikan gizi dan infrastruktur dasar.",
            "Tingkatkan cakupan imunisasi, air bersih, dan jamban sehat.",
            "Pendampingan keluarga risiko tinggi dan ibu KEK."
        ],
        "Klaster Stunting Sedang": [
            "Penguatan edukasi gizi dan layanan konvergensi.",
            "Pendampingan khusus keluarga berisiko.",
            "Optimalisasi pemantauan tumbuh kembang anak."
        ],
        "Klaster Stunting Rendah": [
            "Pertahankan capaian dan dokumentasi praktik baik.",
            "Pemantauan berkala dan inovasi program pencegahan.",
            "Replikasi kebijakan efektif di daerah lain."
        ]
    }

    cluster_summary_kmeans = df_filtered.groupby('cluster_stunting_desc')[profil_cols].mean()

    available_clusters = [k for k in cluster_names if k in cluster_summary_kmeans.index]
    selected_clu = st.selectbox("Pilih Klaster", available_clusters, key="clu_rekom")

    if selected_clu in cluster_summary_kmeans.index:
        profile = cluster_summary_kmeans.loc[selected_clu]
        st.markdown("**Karakteristik:**")
        st.markdown(f"""
<ul>
    <li><b>Rata-rata Stunting:</b> {profile['Stunting_Ratio']:.2f}%</li>
    <li><b>Indeks Risiko Gabungan:</b> {profile['indeks_risiko_stunting_gabungan']:.2f}</li>
    <li><b>Ibu KEK:</b> {profile['persen_ibu_kek']:.2f}%</li>
    <li><b>Remaja Anemia:</b> {profile['persen_remaja_anemia']:.2f}%</li>
    <li><b>Imunisasi Lengkap Anak:</b> {profile['persen_imunisasi_lengkap_anak']:.2f}%</li>
    <li><b>Akses Air Bersih:</b> {profile['persen_air_bersih']:.2f}%</li>
    <li><b>Jamban Sehat:</b> {profile['persen_jamban_sehat']:.2f}%</li>
    <li><b>Skor Tata Kelola Stunting:</b> {profile['skor_tata_kelola_stunting_kabupaten']:.2f}</li>
</ul>
        """, unsafe_allow_html=True)

        st.markdown("**Rekomendasi:**")
        rekom_list = "".join([f"<li>{r}</li>" for r in cluster_rec[selected_clu]])
        st.markdown(f"<ul>{rekom_list}</ul>", unsafe_allow_html=True)
    else:
        st.info("Data klaster tidak tersedia.")


    st.markdown("### Perbandingan Profil per Klaster")
    radar_features_default = [
        'Stunting_Ratio', 'indeks_risiko_stunting_gabungan', 'persen_remaja_anemia',
        'persen_ibu_kek', 'persen_gizi_kurang_anak', 'persen_gizi_buruk_anak',
        'persen_imunisasi_lengkap_anak', 'persen_air_bersih', 'persen_jamban_sehat',
        'persen_layanan_konvergensi_diterima', 'skor_tata_kelola_stunting_kabupaten'
    ]
    radar_features = [f for f in radar_features_default if f in df_filtered.columns]
    selected_features = st.multiselect(
        "Pilih Indikator", radar_features,
        default=radar_features, help="Pilih indikator perbandingan profil antar klaster"
    )
    if not selected_features:
        st.info("Untuk visualisasi 3D, silahkan pilih minimal 3 indikator.")
    else:
        df_chart = df_filtered.copy()
        scaler = StandardScaler()
        df_chart[selected_features] = scaler.fit_transform(df_chart[selected_features])
        cluster_order = ['Klaster Stunting Tinggi', 'Klaster Stunting Sedang', 'Klaster Stunting Rendah']
        cluster_profiles = df_chart.groupby('cluster_stunting_desc')[selected_features].mean()
        cluster_profiles = cluster_profiles.reindex(cluster_order)
        labels = [f.replace('_', ' ').replace('persen ', '').title() for f in selected_features]
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        angles += angles[:1]
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
        plt.style.use('seaborn-v0_8-whitegrid')
        cluster_styles = {
            'Klaster Stunting Tinggi': dict(color="#ff6961", ls='solid', lw=2, fill_alpha=0.25, zorder=3),
            'Klaster Stunting Sedang': dict(color="#FFD700", ls='dashed', lw=2, fill_alpha=0.25, zorder=2),
            'Klaster Stunting Rendah': dict(color="#008000", ls='dotted', lw=2, fill_alpha=0.25, zorder=1)
        }
        for klaster in cluster_order:
            if klaster in cluster_profiles.index and klaster in cluster_styles:
                v = cluster_profiles.loc[klaster].values
                v = np.concatenate([v, [v[0]]])
                s = cluster_styles[klaster]
                ax.plot(angles, v, color=s['color'], linewidth=s['lw'], linestyle=s['ls'], label=klaster, zorder=s['zorder'])
                ax.fill(angles, v, s['color'], alpha=s['fill_alpha'], zorder=s['zorder'])
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, size=11)
        ax.set_yticklabels([])
        ax.legend(loc='upper right', bbox_to_anchor=(1.18, 1.08))
        st.pyplot(fig)

    # ==== DEFINISI FITUR & PETA REKOMENDASI ====
    fitur_pilihan_rekomendasi = [
        'persen_remaja_gizi_normal',
        'persen_remaja_anemia',
        'persen_remaja_ttd_diterima',
        'persen_ibu_hamil_normal',
        'persen_ibu_kek',
        'persen_ibu_mendapat_tambahan_gizi',
        'persen_ibu_mengonsumsi_ttd',
        'persen_gizi_normal_anak',
        'persen_gizi_kurang_anak',
        'persen_gizi_buruk_anak',
        'persen_intervensi_gizi_anak',
        'persen_imunisasi_lengkap_anak',
        'persen_anak_terpantau_tumbuh_kembang',
        'persen_keluarga_rentan',
        'persen_air_bersih',
        'persen_jamban_sehat',
        'persen_jaminan_kesehatan',
        'persen_pendampingan_tpk',
        'persen_program_pangan',
        'persen_akses_sanitasi_layak',
        'persen_layanan_konvergensi_diterima'
    ]

    recommendation_map_pilihan = {
        'persen_remaja_gizi_normal': {
            'recommendation': 'Perkuat UKS/Posyandu Remaja dan edukasi gizi seimbang, perluas akses protein hewani.',
            'type': '+'
        },
        'persen_remaja_anemia': {
            'recommendation': 'Skrining Hb rutin dan pemberian TTD mingguan, edukasi pencegahan anemia.',
            'type': '-'
        },
        'persen_remaja_ttd_diterima': {
            'recommendation': 'Perluas distribusi TTD di sekolah/ponpes dan monitoring kepatuhan konsumsi.',
            'type': '+'
        },
        'persen_ibu_hamil_normal': {
            'recommendation': 'Penguatan K1–K4, konseling gizi ibu hamil, dan pemantauan kenaikan BB.',
            'type': '+'
        },
        'persen_ibu_kek': {
            'recommendation': 'Temukan dan tata laksana KEK, berikan PMT bumil KEK dan rujukan bila perlu.',
            'type': '-'
        },
        'persen_ibu_mendapat_tambahan_gizi': {
            'recommendation': 'Perluas cakupan PMT untuk ibu hamil/menyusui dan optimalkan distribusi.',
            'type': '+'
        },
        'persen_ibu_mengonsumsi_ttd': {
            'recommendation': 'Pastikan konsumsi ≥90 tablet TTD, pengawasan kader dan pencatatan by-name.',
            'type': '+'
        },
        'persen_gizi_normal_anak': {
            'recommendation': 'Promosi ASI eksklusif & MP-ASI sesuai umur, pemantauan rutin pertumbuhan.',
            'type': '+'
        },
        'persen_gizi_kurang_anak': {
            'recommendation': 'Temukan kasus gizi kurang, berikan PMT pemulihan dan pendampingan keluarga.',
            'type': '-'
        },
        'persen_gizi_buruk_anak': {
            'recommendation': 'Tatalaksana gizi buruk sesuai standar, rujuk bila komplikasi, penguatan satgas gizi.',
            'type': '-'
        },
        'persen_intervensi_gizi_anak': {
            'recommendation': 'Pastikan intervensi gizi spesifik 1000 HPK tepat sasaran.',
            'type': '+'
        },
        'persen_imunisasi_lengkap_anak': {
            'recommendation': 'Kejar imunisasi dasar lengkap, sweeping by-name by-address dan layanan jemput bola.',
            'type': '+'
        },
        'persen_anak_terpantau_tumbuh_kembang': {
            'recommendation': 'Aktifkan penimbangan & stimulasi tumbuh kembang bulanan, gunakan KMS/ePPGBM.',
            'type': '+'
        },
        'persen_keluarga_rentan': {
            'recommendation': 'Pemetaan keluarga berisiko, koneksikan ke PKH/BPNT dan pendampingan intensif.',
            'type': '-'
        },
        'persen_air_bersih': {
            'recommendation': 'Perluas akses air minum layak (SPAM desa, sambungan rumah, sumber air aman).',
            'type': '+'
        },
        'persen_jamban_sehat': {
            'recommendation': 'Program jamban sehat & penghentian BABS, dukung pembiayaan mikro.',
            'type': '+'
        },
        'persen_jaminan_kesehatan': {
            'recommendation': 'Dorong kepesertaan JKN (terutama PBI), sinkronisasi data Dukcapil/DTKS.',
            'type': '+'
        },
        'persen_pendampingan_tpk': {
            'recommendation': 'Perkuat TPK (kunjungan rumah, case management, dan koordinasi lintas sektor).',
            'type': '+'
        },
        'persen_program_pangan': {
            'recommendation': 'Penguatan ketahanan pangan rumah tangga (kebun gizi, diversifikasi, fortifikasi).',
            'type': '+'
        },
        'persen_akses_sanitasi_layak': {
            'recommendation': 'Perluas akses sanitasi layak (PAMSIMAS/SANIMAS) dan capai status ODF.',
            'type': '+'
        },
        'persen_layanan_konvergensi_diterima': {
            'recommendation': 'Pastikan semua sasaran menerima paket layanan konvergensi lengkap & tepat waktu.',
            'type': '+'
        }
    }

    _missing = set(fitur_pilihan_rekomendasi) - set(recommendation_map_pilihan.keys())
    if _missing:
        st.warning(f"Fitur belum punya mapping rekomendasi: {_missing}")

    st.markdown("### Rekomendasi Kebijakan per Kabupaten/Kota")
    def _resolve_df_all():
        for name in ["df_all", "df", "df_master", "data", "df_raw"]:
            if name in globals() and isinstance(globals()[name], pd.DataFrame):
                return globals()[name]
            if name in locals() and isinstance(locals()[name], pd.DataFrame):
                return locals()[name]
        st.warning(
            "Dataframe lengkap tidak ditemukan. Benchmark dihitung dari data yang sedang difilter. "
            "Pertimbangkan untuk menyediakan variabel dataframe lengkap (mis. df_all/df)."
        )
        return df_filtered

    df_all = _resolve_df_all()

    required_cols = {"NAMA_KABUPATEN", "NAMA_PROVINSI", "cluster_stunting_desc"}
    missing_cols = [c for c in required_cols if c not in df_all.columns]
    if missing_cols:
        st.error(f"Kolom wajib tidak ada di dataframe lengkap: {missing_cols}")
    else:
        all_kabupaten = sorted(df_filtered['NAMA_KABUPATEN'].dropna().unique().tolist())

        if all_kabupaten:
            selected_kabupaten = st.selectbox("Pilih Kabupaten/Kota", all_kabupaten)
            st.markdown("---")

            def get_top_features_for_kabupaten(
                kab_name: str,
                df_view_all: pd.DataFrame,
                rec_map: dict,
                cluster_col: str = 'cluster_stunting_desc',
                top_n: int = 5
            ):
                kab_mask = df_view_all['NAMA_KABUPATEN'] == kab_name
                if not kab_mask.any():
                    return [], None, None, None

                kab_row = df_view_all.loc[kab_mask].iloc[0]
                cluster_name = kab_row[cluster_col]

                fitur_kandidat = [f for f in rec_map.keys() if f in df_view_all.columns]
                if len(fitur_kandidat) == 0:
                    return [], None, None, cluster_name

                bench_df = df_view_all[df_view_all[cluster_col] == cluster_name]
                benchmark = bench_df[fitur_kandidat].mean(numeric_only=True)

                kab_values = kab_row[fitur_kandidat].astype(float)

                valid_feats = [
                    f for f in fitur_kandidat
                    if pd.notna(kab_values.get(f)) and pd.notna(benchmark.get(f))
                ]
                if len(valid_feats) == 0:
                    return [], kab_values, benchmark, cluster_name

                priority = {}
                for f in valid_feats:
                    tipe = rec_map[f].get('type', '+')
                    actual = float(kab_values[f])
                    target = float(benchmark[f])
                    if tipe == '+':
                        priority[f] = target - actual
                    else:
                        priority[f] = actual - target

                positive_items = [(f, s) for f, s in priority.items() if pd.notna(s) and s > 0]
                if len(positive_items) == 0:
                    ranked = sorted(priority.items(), key=lambda x: abs(x[1]), reverse=True)[:top_n]
                else:
                    ranked = sorted(positive_items, key=lambda x: x[1], reverse=True)[:top_n]

                top_features = [f for f, _ in ranked]
                return top_features, kab_values, benchmark, cluster_name

            if 'recommendation_map_pilihan' not in globals():
                st.error("Variabel 'recommendation_map_pilihan' belum terdefinisi.")
            else:
                top_feats, kab_series, bench_series, cluster_kab = get_top_features_for_kabupaten(
                    selected_kabupaten, df_all, recommendation_map_pilihan,
                    cluster_col='cluster_stunting_desc', top_n=5
                )

                if not top_feats:
                    st.info(
                        "Tidak ada indikator prioritas (semua memenuhi/lebih baik dari benchmark) "
                        "atau seluruh kandidat NaN."
                    )
                else:
                    fitur_list = [f.replace('persen_', '').replace('_', ' ').title() for f in top_feats]
                    kondisi = [float(kab_series[f]) if pd.notna(kab_series[f]) else np.nan for f in top_feats]
                    target = [float(bench_series[f]) if pd.notna(bench_series[f]) else np.nan for f in top_feats]

                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        y=fitur_list, x=kondisi, name='Kondisi Saat Ini', orientation='h',
                        marker_color='#c62828',
                        text=[f"{v:.2f}%" if pd.notna(v) else "-" for v in kondisi],
                        textposition='auto',
                        hovertemplate="<b>Variabel</b>: %{y}<br><b>Nilai</b>: %{text}<br><b>Kriteria</b>: Kondisi Saat Ini<extra></extra>",
                    ))
                    fig.add_trace(go.Bar(
                        y=fitur_list, x=target, name='Target Capaian', orientation='h',
                        marker_color='#4caf50',
                        text=[f"{v:.2f}%" if pd.notna(v) else "-" for v in target],
                        textposition='auto',
                        hovertemplate="<b>Variabel</b>: %{y}<br><b>Nilai</b>: %{text}<br><b>Kriteria</b>: Target Capaian<extra></extra>",
                    ))
                    fig.update_layout(
                        barmode='group', height=420, xaxis_title="Nilai (%)", yaxis_title="",
                        legend_title="Kriteria", margin=dict(l=60, r=20, t=30, b=30),
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    kab_row_filtered = df_filtered[df_filtered['NAMA_KABUPATEN'] == selected_kabupaten].iloc[0]
                    st.markdown(f"### Rekomendasi Kebijakan Untuk Kabupaten/Kota {selected_kabupaten.title()}")
                    st.markdown(
                        f"""<b>Provinsi:</b> {kab_row_filtered['NAMA_PROVINSI'].title()}<br>
    <b>Klaster:</b> {cluster_kab}""",
                        unsafe_allow_html=True
                    )

                    st.markdown("**Rekomendasi:**")
                    for i, f in enumerate(top_feats, 1):
                        rec_text = recommendation_map_pilihan[f]['recommendation']
                        cur = kab_series[f]; tgt = bench_series[f]
                        cur_txt = f"{cur:.2f}%" if pd.notna(cur) else "-"
                        tgt_txt = f"{tgt:.2f}%" if pd.notna(tgt) else "-"
                        judul = f.replace('persen_', '').replace('_', ' ').title()
                        st.markdown(
                            f"{i}. <b>{judul}:</b> {rec_text}<br>"
                            f"Kondisi Saat Ini: {cur_txt} | Target Capaian: {tgt_txt}",
                            unsafe_allow_html=True
                        )
    show_footer()

# ==== PAGE: TENTANG APLIKASI ====
else:
    st.markdown("""
    <h2 style='margin-bottom:4px;'>Tentang Dashboard</h2>
    <div style='font-size:16px; color:#555; margin-bottom:20px;'>
        Dashboard ini bertujuan untuk mendukung upaya percepatan penurunan stunting nasional dengan menyajikan data pemetaan risiko dan rekomendasi intervensi prioritas secara visual dan interaktif.
    </div>
    """, unsafe_allow_html=True)

    # Latar Belakang
    st.markdown("""
    <b>Latar Belakang</b><br>
    Stunting adalah kondisi gagal tumbuh pada anak akibat kekurangan gizi kronis sejak masa kehamilan hingga usia lima tahun. Dampaknya meliputi postur tubuh lebih pendek dari kondisi normal, hambatan perkembangan otak, penurunan daya tahan tubuh, serta berkurangnya kemampuan belajar, yang pada akhirnya mengancam kualitas sumber daya manusia Indonesia. Berdasarkan Survei Kesehatan Indonesia (2023), prevalensi stunting nasional mencapai <b>21,5%</b>, melampaui ambang batas aman WHO sebesar 20%. Pemerintah menargetkan penurunan menjadi 14,2% pada 2029, namun pencapaiannya terkendala kompleksitas faktor penyebab yang saling berkaitan, seperti gizi tidak memadai, sanitasi buruk, keterbatasan air bersih, serta rendahnya pendidikan dan pengetahuan gizi ibu.
    Setiap daerah di Indonesia menghadapi tantangan berbeda, terdapat wilayah yang memerlukan perbaikan gizi, peningkatan sanitasi dan akses air bersih, atau penguatan layanan kesehatan dan edukasi gizi. Penerapan kebijakan seragam kerap kurang efektif karena tidak sesuai dengan kebutuhan spesifik wilayah. Oleh karena itu, diperlukan pemetaan yang dapat menggambarkan profil risiko stunting secara detail untuk mengelompokkan wilayah berdasarkan tingkat risiko stuntingnya. Pendekatan ini memungkinkan intervensi yang lebih tepat sasaran, efisien, dan berkelanjutan, sehingga memberikan manfaat langsung bagi peningkatan kualitas hidup dan masa depan anak-anak Indonesia.
    """, unsafe_allow_html=True)

    # Tujuan
    st.markdown("""
    <b>Tujuan</b><br>
    Dashboard ini dikembangkan untuk:<br>
    - Mengelompokkan kabupaten/kota di Indonesia dalam tiga tingkat risiko stunting: tinggi, sedang, dan rendah.<br>
    - Menyediakan gambaran visual interaktif distribusi risiko stunting di seluruh wilayah.<br>
    - Memberikan rekomendasi kebijakan spesifik berbasis hasil pemetaan.<br>
    - Mendukung pengambilan keputusan berbasis data bagi pemerintah dan pemangku kepentingan.<br>
    """, unsafe_allow_html=True)

    # Manfaat
    st.markdown("""
    <b>Manfaat</b><br>
    - Bagi pemerintah: Menentukan prioritas intervensi dan alokasi sumber daya secara efektif.<br>
    - Bagi masyarakat: Memberikan informasi transparan mengenai kondisi wilayah dan mendorong partisipasi pencegahan stunting.<br>
    - Bagi peneliti & media: Menyediakan data olahan dalam visual interaktif yang mudah diakses.<br>
    """, unsafe_allow_html=True)

    # Batasan
    st.markdown("""
    <b>Batasan</b><br>
    1. Analisis berbasis data agregat kabupaten/kota, bukan individu/keluarga.<br>
    2. Data bersifat korelasional, tidak membuktikan hubungan sebab-akibat antarvariabel.<br>
    3. Fokus pada perancangan model klasterisasi dan rekomendasi kebijakan, belum mencakup evaluasi implementasi lapangan.<br>
    4. Variabel hanya berdasarkan indikator yang tersedia di dataset, faktor eksternal tidak dianalisis.<br>
    """, unsafe_allow_html=True)

    # Data & Metodologi
    st.markdown("""
    <b>Data & Metodologi</b><br>
    - Sumber Data: Kementerian Desa, Pembangunan Daerah Tertinggal, dan Transmigrasi (2023).<br>
    - Cakupan: 434 kabupaten/kota, 75.265 desa, 67 indikator (kesehatan, gizi, sanitasi, air bersih, sosial ekonomi).<br>
    - Metode: Klasterisasi menggunakan K-Means, DBSCAN, dan Fuzzy C-Means.<br>
    - Evaluasi: Silhouette Score 0,53 dan Davies-Bouldin Index 1,11 (K-Means terbukti paling optimal).<br>
    """, unsafe_allow_html=True)

    # Hasil Klasterisasi
    st.markdown("""
    <b>Hasil Klasterisasi</b><br>
    - 9 kabupaten/kota → Kelompok Risiko Tinggi: Diperlukan percepatan perbaikan gizi, sanitasi, dan layanan kesehatan.<br>
    - 45 kabupaten/kota → Kelompok Risiko Sedang: Berfokus pada edukasi gizi dan penguatan layanan masyarakat.<br>
    - 376 kabupaten/kota → Kelompok Risiko Rendah: Sebagai contoh praktik baik yang dapat direplikasi.<br>
    """, unsafe_allow_html=True)

    # Tim Pengembang
    st.markdown("""
    <b>Tim Pengembang & Kontak</b><br>
    Tim insyaAllah menang – Universitas Gunadarma.<br>
    Anggota: Nazwa Akilla Zahra, Yazid Hilmi Allamsyah, Abiyyu Rasyiq Muhadzzib.<br>
    📧 Kontak: <a href='mailto:nazwazakilla@student.gunadarma.ac.id'>nazwazakilla@student.gunadarma.ac.id</a><br>
    """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style='text-align:center; margin-top:32px;'>
        Dikembangkan oleh tim <b>insyaAllah menang</b> untuk Kompetisi Gemastik ke-18.<br>
        <span style="font-size:12px;">© 2025</span>
    </div>
    """, unsafe_allow_html=True)