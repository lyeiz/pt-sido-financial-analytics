"""
Dashboard Interaktif Demo Presentasi:
Analisis Kinerja Keuangan Perusahaan (Default: SIDO 2023-2025)
Mendukung Upload CSV Baru (Ganti Dataset atau Gabung/Append Kuartal Baru)

Jalankan dengan perintah:
    streamlit run dashboard_sido.py
"""

from io import BytesIO, StringIO
from pathlib import Path
import re
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="Dashboard Analisis Keuangan SIDO",
    layout="wide",
)

SIDO_GREEN = "#0E5A4B"
SIDO_DARK = "#083D32"
SIDO_GOLD = "#C4A052"
SIDO_TEAL = "#2A8C7A"

# CSS: warna teks & latar eksplisit pada kartu metric agar selalu jelas di Dark Mode maupun Light Mode
st.markdown(
    f"""
    <style>
    .main-header {{
        background: linear-gradient(135deg, {SIDO_DARK} 0%, {SIDO_GREEN} 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1.25rem;
        border-left: 6px solid {SIDO_GOLD};
    }}
    .main-header h1 {{
        margin: 0;
        font-size: 1.8rem;
        color: #FFFFFF !important;
    }}
    .main-header p {{
        margin: 0.35rem 0 0 0;
        color: #E0ECE8 !important;
        font-size: 0.95rem;
    }}
    div[data-testid="stMetric"] {{
        background-color: #FFFFFF !important;
        border: 1px solid #D8E2DF !important;
        border-top: 4px solid {SIDO_GREEN} !important;
        padding: 1rem 1.1rem !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08) !important;
    }}
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] div,
    div[data-testid="stMetricLabel"] label {{
        color: #334155 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        opacity: 1 !important;
    }}
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {{
        color: {SIDO_DARK} !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = BASE_DIR / "SIDO_data_keuangan_2023-2025_Q1-Q4.csv"

REQUIRED_NUMERIC_COLS = [
    "net_sales",
    "operating_profit",
    "net_income",
    "total_assets",
    "total_liabilities",
    "total_equity",
    "operating_cash_flow",
]

COLUMN_ALIASES = {
    "tahun": "year",
    "kuartal": "quarter",
    "triwulan": "quarter",
    "q": "quarter",
    "penjualan": "net_sales",
    "penjualan_bersih": "net_sales",
    "sales": "net_sales",
    "revenue": "net_sales",
    "cogs": "cost_of_goods_sold",
    "hpp": "cost_of_goods_sold",
    "beban_pokok_penjualan": "cost_of_goods_sold",
    "laba_kotor": "gross_profit",
    "laba_operasi": "operating_profit",
    "laba_operasional": "operating_profit",
    "ebit": "operating_profit",
    "laba_bersih": "net_income",
    "net_profit": "net_income",
    "total_aset": "total_assets",
    "aset": "total_assets",
    "total_liabilitas": "total_liabilities",
    "liabilitas": "total_liabilities",
    "utang": "total_liabilities",
    "total_ekuitas": "total_equity",
    "ekuitas": "total_equity",
    "modal": "total_equity",
    "ocf": "operating_cash_flow",
    "arus_kas_operasi": "operating_cash_flow",
    "cash_flow_operating": "operating_cash_flow",
    "perusahaan": "company",
    "nama_perusahaan": "company",
    "kode_saham": "ticker",
    "satuan": "unit",
}


def parse_number(val):
    if pd.isna(val):
        return np.nan
    if isinstance(val, (int, float, np.number)):
        return float(val)
    s = str(val).strip()
    if s == "" or s.lower() in {"nan", "none", "-", "n/a"}:
        return np.nan
    # Format akuntansi negatif dalam tanda kurung, misal (424109) -> -424109
    is_neg = s.startswith("(") and s.endswith(")")
    if is_neg:
        s = s[1:-1].strip()
    s = re.sub(r"(?i)rp\.?|idr|\s", "", s)
    # Tangani pemisah ribuan koma atau titik
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        # Jika format ribuan seperti 1,053,423
        parts = s.split(",")
        if all(len(p) == 3 for p in parts[1:]):
            s = "".join(parts)
        else:
            s = s.replace(",", ".")
    elif "." in s:
        parts = s.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0].lstrip("-")) >= 1):
            s = "".join(parts)
    num = float(s)
    return -abs(num) if is_neg else num


def normalize_quarter(val) -> str:
    s = str(val).strip().upper()
    m = re.search(r"([1-4])", s)
    if m:
        return f"Q{m.group(1)}"
    return s


def read_csv_flexible(file_obj) -> pd.DataFrame:
    if isinstance(file_obj, (str, Path)):
        raw_bytes = Path(file_obj).read_bytes()
    else:
        raw_bytes = file_obj.getvalue()

    text = None
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            text = raw_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise ValueError("Encoding file CSV tidak dapat dibaca. Simpan file dalam format UTF-8.")

    # Auto-detect delimiter (koma atau titik koma dari Excel Indonesia)
    df = pd.read_csv(StringIO(text), sep=None, engine="python")
    return df


def load_and_validate_csv(file_obj) -> tuple[pd.DataFrame, list[str]]:
    df = read_csv_flexible(file_obj)
    notes: list[str] = []

    # Normalisasi nama kolom
    renamed = {}
    for col in df.columns:
        clean = re.sub(r"[\s\-]+", "_", str(col).strip().lower())
        renamed[col] = COLUMN_ALIASES.get(clean, clean)
    df = df.rename(columns=renamed)

    # Hapus baris kosong total
    df = df.dropna(how="all").copy()

    # Cek kolom minimal
    missing_core = [c for c in ["year", "quarter"] + REQUIRED_NUMERIC_COLS if c not in df.columns]
    if "gross_profit" not in df.columns and "cost_of_goods_sold" not in df.columns:
        missing_core.append("gross_profit / cost_of_goods_sold")

    if missing_core:
        raise ValueError(
            "Kolom wajib berikut belum ditemukan pada CSV yang diupload: "
            + ", ".join(missing_core)
            + ".\nGunakan tombol 'Download Template CSV' di sidebar sebagai acuan format kolom."
        )

    # Normalisasi year & quarter
    df["year"] = df["year"].apply(parse_number).astype(int)
    df["quarter"] = df["quarter"].apply(normalize_quarter)
    invalid_q = df[~df["quarter"].isin(["Q1", "Q2", "Q3", "Q4"])]["quarter"].unique().tolist()
    if invalid_q:
        raise ValueError(f"Format kolom 'quarter' tidak valid: {invalid_q}. Gunakan Q1, Q2, Q3, atau Q4.")

    # Bersihkan semua kolom numerik yang ada
    numeric_cols = REQUIRED_NUMERIC_COLS + [c for c in ["cost_of_goods_sold", "gross_profit"] if c in df.columns]
    for col in numeric_cols:
        df[col] = df[col].apply(parse_number)

    # Hitung otomatis jika salah satu dari COGS / gross_profit tidak ada
    if "gross_profit" not in df.columns:
        cogs_abs = df["cost_of_goods_sold"].abs()
        df["gross_profit"] = df["net_sales"] - cogs_abs
        notes.append("Kolom `gross_profit` dihitung otomatis dari `net_sales - |cost_of_goods_sold|`.")
    if "cost_of_goods_sold" not in df.columns:
        df["cost_of_goods_sold"] = -(df["net_sales"] - df["gross_profit"])
        notes.append("Kolom `cost_of_goods_sold` dihitung otomatis dari `-(net_sales - gross_profit)`.")

    # Kolom identitas opsional
    if "ticker" not in df.columns:
        df["ticker"] = "CUSTOM"
    if "company" not in df.columns:
        df["company"] = "Perusahaan (CSV Upload)"
    if "unit" not in df.columns:
        df["unit"] = "IDR million"
    if "source_document" not in df.columns:
        df["source_document"] = "Uploaded CSV"
    if "source_page_note" not in df.columns:
        df["source_page_note"] = "-"

    return df, notes


def process_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    q_order = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}
    df["_q_num"] = df["quarter"].map(q_order)
    df = df.sort_values(["year", "_q_num"]).reset_index(drop=True)
    df["periode"] = df["year"].astype(str) + "-" + df["quarter"]

    # Validasi (mendukung COGS negatif seperti SIDO maupun COGS positif)
    df["cek_gross_profit"] = df["net_sales"] - df["cost_of_goods_sold"].abs()
    df["selisih_gross_profit"] = df["gross_profit"] - df["cek_gross_profit"]
    df["cek_neraca"] = df["total_liabilities"] + df["total_equity"]
    df["selisih_neraca"] = df["total_assets"] - df["cek_neraca"]

    # Rasio Profitabilitas (%)
    df["GPM"] = np.where(df["net_sales"] != 0, (df["gross_profit"] / df["net_sales"]) * 100, np.nan)
    df["OPM"] = np.where(df["net_sales"] != 0, (df["operating_profit"] / df["net_sales"]) * 100, np.nan)
    df["NPM"] = np.where(df["net_sales"] != 0, (df["net_income"] / df["net_sales"]) * 100, np.nan)

    # Rasio Solvabilitas (%)
    df["DAR"] = np.where(df["total_assets"] != 0, (df["total_liabilities"] / df["total_assets"]) * 100, np.nan)
    df["DER"] = np.where(df["total_equity"] != 0, (df["total_liabilities"] / df["total_equity"]) * 100, np.nan)

    # ROA & ROE (tidak disetahunkan, rata-rata saldo awal & akhir)
    df["average_assets"] = (df["total_assets"] + df["total_assets"].shift(1)) / 2
    df["average_equity"] = (df["total_equity"] + df["total_equity"].shift(1)) / 2
    df["ROA"] = np.where(df["average_assets"] != 0, (df["net_income"] / df["average_assets"]) * 100, np.nan)
    df["ROE"] = np.where(df["average_equity"] != 0, (df["net_income"] / df["average_equity"]) * 100, np.nan)

    # Ringkasan tahunan (saldo neraca menggunakan kuartal terakhir yang tersedia pada tiap tahun)
    tahunan = df.groupby("year").agg(
        jumlah_kuartal=("quarter", "count"),
        kuartal_terakhir=("quarter", "last"),
        penjualan=("net_sales", "sum"),
        laba_bersih=("net_income", "sum"),
        arus_kas_operasi=("operating_cash_flow", "sum"),
        total_aset=("total_assets", "last"),
        total_liabilitas=("total_liabilities", "last"),
        total_ekuitas=("total_equity", "last"),
    )
    tahunan["NPM"] = np.where(tahunan["penjualan"] != 0, (tahunan["laba_bersih"] / tahunan["penjualan"]) * 100, np.nan)
    tahunan["DAR"] = np.where(tahunan["total_aset"] != 0, (tahunan["total_liabilitas"] / tahunan["total_aset"]) * 100, np.nan)
    tahunan["DER"] = np.where(tahunan["total_ekuitas"] != 0, (tahunan["total_liabilitas"] / tahunan["total_ekuitas"]) * 100, np.nan)
    tahunan["pertumbuhan_penjualan"] = tahunan["penjualan"].pct_change() * 100
    tahunan["pertumbuhan_laba"] = tahunan["laba_bersih"].pct_change() * 100
    return df.drop(columns=["_q_num"]), tahunan


def make_template_csv_bytes() -> bytes:
    sample = pd.read_csv(DEFAULT_CSV).head(4)
    buf = BytesIO()
    sample.to_csv(buf, index=False)
    return buf.getvalue()


# ==================== SIDEBAR ====================
with st.sidebar:
    st.header("Sumber Data & Upload CSV")
    upload_mode = st.radio(
        "Mode Data",
        [
            "Dataset Bawaan (SIDO 2023–2025)",
            "Upload CSV Baru (Ganti Dataset)",
            "Upload CSV Tambahan (Gabung ke SIDO)",
        ],
        index=0,
    )

    uploaded = None
    if upload_mode != "Dataset Bawaan (SIDO 2023–2025)":
        uploaded = st.file_uploader(
            "Pilih file CSV keuangan (.csv)",
            type=["csv"],
            help="Mendukung pemisah koma (,) atau titik koma (;). Bisa untuk update kuartal baru atau perusahaan lain.",
        )

    st.download_button(
        label="Download Template CSV",
        data=make_template_csv_bytes(),
        file_name="template_keuangan_kuartalan.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.divider()

# Load data sesuai pilihan user
base_df, _ = load_and_validate_csv(DEFAULT_CSV)
upload_notes: list[str] = []
data_status_msg = "Dataset bawaan SIDO 2023–2025 (12 kuartal)."
data_status_kind = "info"

if upload_mode == "Upload CSV Baru (Ganti Dataset)":
    if uploaded is not None:
        try:
            raw_df, upload_notes = load_and_validate_csv(uploaded)
            data_status_msg = f"Berhasil memuat CSV baru: **{uploaded.name}** ({len(raw_df)} baris)."
            data_status_kind = "success"
        except Exception as exc:
            st.error(f"Gagal memproses file CSV: {exc}")
            st.stop()
    else:
        raw_df = base_df
        data_status_msg = "Menunggu upload CSV baru (sementara menampilkan dataset bawaan SIDO)."
        data_status_kind = "warning"
elif upload_mode == "Upload CSV Tambahan (Gabung ke SIDO)":
    if uploaded is not None:
        try:
            extra_df, upload_notes = load_and_validate_csv(uploaded)
            combined = pd.concat([base_df, extra_df], ignore_index=True)
            before_dedup = len(combined)
            raw_df = combined.drop_duplicates(subset=["year", "quarter"], keep="last").reset_index(drop=True)
            replaced = before_dedup - len(raw_df)
            data_status_msg = (
                f"Berhasil menggabungkan **{uploaded.name}** (+{len(extra_df)} baris"
                + (f", {replaced} periode diperbarui" if replaced else "")
                + f") → Total **{len(raw_df)} kuartal**."
            )
            data_status_kind = "success"
        except Exception as exc:
            st.error(f"Gagal menggabungkan file CSV: {exc}")
            st.stop()
    else:
        raw_df = base_df
        data_status_msg = "Upload CSV berisi kuartal tambahan (misal `contoh_tambah_kuartal_2026Q1.csv`) untuk menggabungkan data."
        data_status_kind = "warning"
else:
    raw_df = base_df

df, tahunan = process_dataframe(raw_df)

# Filter tahun di sidebar
with st.sidebar:
    st.subheader("Filter Periode")
    available_years = sorted(df["year"].unique().tolist())
    selected_years = st.multiselect("Pilih Tahun", available_years, default=available_years)
    if not selected_years:
        selected_years = available_years

    # Export hasil olahan lengkap
    st.download_button(
        label="Download Hasil Rasio (CSV)",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="hasil_analisis_rasio_keuangan.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.divider()
    st.caption("Anggota Kelompok — Universitas Mercu Buana:")
    st.caption("• Bayu Samudra B (41525010020)")
    st.caption("• Arjuna Putra Raspati P (41525010139)")

df_f = df[df["year"].isin(selected_years)].copy()
tahunan_f = tahunan[tahunan.index.isin(selected_years)].copy()

# Info perusahaan & rentang tahun dinamis dari CSV
ticker_name = str(df_f["ticker"].dropna().iloc[0]) if not df_f["ticker"].dropna().empty else "DATA"
company_name = str(df_f["company"].dropna().iloc[0]) if not df_f["company"].dropna().empty else "Perusahaan"
unit_label = str(df_f["unit"].dropna().iloc[0]) if not df_f["unit"].dropna().empty else "IDR million"
year_span = f"{min(selected_years)}–{max(selected_years)}" if len(selected_years) > 1 else str(selected_years[0])

# Header
st.markdown(
    f"""
    <div class="main-header">
        <h1>Analisis Kinerja Keuangan {ticker_name} ({year_span})</h1>
        <p>{company_name} — Financial Data Analytics | Satuan: {unit_label}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Status banner upload
if data_status_kind == "success":
    st.success(data_status_msg)
elif data_status_kind == "warning":
    st.warning(data_status_msg)
else:
    st.info(data_status_msg)

for note in upload_notes:
    st.caption(f"• {note}")

# KPI Cards (bandingkan tahun pertama vs tahun terakhir yang dipilih)
y_first, y_last = tahunan_f.index.min(), tahunan_f.index.max()
q_last_count = int(tahunan_f.loc[y_last, "jumlah_kuartal"])
y_last_label = f"{y_last}" if q_last_count == 4 else f"{y_last} ({q_last_count}Q YTD)"

c1, c2, c3, c4 = st.columns(4)

sales_last = tahunan_f.loc[y_last, "penjualan"]
sales_base = tahunan_f.loc[y_first, "penjualan"]
sales_delta = ((sales_last / sales_base) - 1) * 100 if (y_last != y_first and sales_base != 0) else None
c1.metric(
    f"Penjualan Bersih ({y_last_label})",
    f"Rp{sales_last / 1e6:.2f} T" if abs(sales_last) >= 1e6 else f"Rp{sales_last:,.0f} jt",
    f"{sales_delta:+.2f}% vs {y_first}" if sales_delta is not None else "1 Periode",
)

ni_last = tahunan_f.loc[y_last, "laba_bersih"]
ni_base = tahunan_f.loc[y_first, "laba_bersih"]
ni_delta = ((ni_last / ni_base) - 1) * 100 if (y_last != y_first and ni_base != 0) else None
c2.metric(
    f"Laba Bersih ({y_last_label})",
    f"Rp{ni_last:,.0f} jt",
    f"{ni_delta:+.2f}% vs {y_first}" if ni_delta is not None else "1 Periode",
)

npm_last = tahunan_f.loc[y_last, "NPM"]
npm_diff = npm_last - tahunan_f.loc[y_first, "NPM"] if y_last != y_first else None
c3.metric(
    f"Net Profit Margin ({y_last_label})",
    f"{npm_last:.2f}%",
    f"{npm_diff:+.2f} pp vs {y_first}" if npm_diff is not None else "1 Periode",
)

ocf_last = tahunan_f.loc[y_last, "arus_kas_operasi"]
ocf_base = tahunan_f.loc[y_first, "arus_kas_operasi"]
ocf_delta = ((ocf_last / ocf_base) - 1) * 100 if (y_last != y_first and ocf_base != 0) else None
c4.metric(
    f"Arus Kas Operasi ({y_last_label})",
    f"Rp{ocf_last:,.0f} jt",
    f"{ocf_delta:+.2f}% vs {y_first}" if ocf_delta is not None else "1 Periode",
)

# Tabs sesuai alur presentasi
tab1, tab2, tab3, tab4 = st.tabs([
    "Dashboard & Tren",
    "Rasio Profitabilitas & Return",
    "Solvabilitas & Arus Kas",
    "Validasi & Tabel Data",
])

with tab1:
    col_l, col_r = st.columns(2)
    with col_l:
        plot_sales = tahunan_f.reset_index()
        plot_sales["label_tahun"] = plot_sales.apply(
            lambda r: f"{int(r['year'])}" if r["jumlah_kuartal"] == 4 else f"{int(r['year'])} ({int(r['jumlah_kuartal'])}Q)",
            axis=1,
        )
        fig_sales = px.bar(
            plot_sales,
            x="label_tahun",
            y=plot_sales["penjualan"] / 1e6,
            text=plot_sales["penjualan"].apply(lambda v: f"Rp{v/1e6:.2f} T"),
            title="Tren Penjualan Bersih Tahunan (IDR Triliun)",
            color_discrete_sequence=[SIDO_GREEN],
        )
        fig_sales.update_traces(textposition="outside")
        fig_sales.update_layout(xaxis_type="category", yaxis_title="IDR Triliun", xaxis_title="Tahun")
        st.plotly_chart(fig_sales, use_container_width=True)

    with col_r:
        full_years_growth = tahunan_f[tahunan_f["jumlah_kuartal"] == 4][["pertumbuhan_penjualan", "pertumbuhan_laba"]].dropna().reset_index()
        if not full_years_growth.empty:
            growth_melt = full_years_growth.melt(
                id_vars="year",
                value_vars=["pertumbuhan_penjualan", "pertumbuhan_laba"],
                var_name="Indikator",
                value_name="Pertumbuhan (%)",
            )
            growth_melt["Indikator"] = growth_melt["Indikator"].replace({
                "pertumbuhan_penjualan": "Penjualan",
                "pertumbuhan_laba": "Laba Bersih",
            })
            fig_g = px.bar(
                growth_melt,
                x="year",
                y="Pertumbuhan (%)",
                color="Indikator",
                barmode="group",
                text=growth_melt["Pertumbuhan (%)"].apply(lambda v: f"{v:.2f}%"),
                title="Pertumbuhan Tahunan Full-Year (YoY %)",
                color_discrete_map={"Penjualan": SIDO_GREEN, "Laba Bersih": SIDO_GOLD},
            )
            fig_g.update_traces(textposition="outside")
            fig_g.update_layout(xaxis_type="category", xaxis_title="Tahun")
            st.plotly_chart(fig_g, use_container_width=True)
        else:
            st.info("Minimal 2 tahun penuh (4 kuartal) diperlukan untuk grafik pertumbuhan tahunan (YoY).")

    fig_q = go.Figure()
    fig_q.add_trace(go.Scatter(x=df_f["periode"], y=df_f["net_sales"], mode="lines+markers", name="Penjualan Bersih", line=dict(color=SIDO_GREEN, width=3)))
    fig_q.add_trace(go.Scatter(x=df_f["periode"], y=df_f["net_income"], mode="lines+markers", name="Laba Bersih", line=dict(color=SIDO_TEAL, width=3)))
    fig_q.add_trace(go.Scatter(x=df_f["periode"], y=df_f["operating_cash_flow"], mode="lines+markers", name="Arus Kas Operasi", line=dict(color=SIDO_GOLD, width=3)))
    fig_q.update_layout(
        title=f"Tren Kuartalan Penjualan, Laba Bersih, dan Arus Kas Operasi ({unit_label})",
        xaxis_title="Periode",
        yaxis_title=unit_label,
        hovermode="x unified",
    )
    st.plotly_chart(fig_q, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        fig_m = go.Figure()
        fig_m.add_trace(go.Scatter(x=df_f["periode"], y=df_f["GPM"], mode="lines+markers", name="GPM (%)", line=dict(color=SIDO_DARK, width=2.5)))
        fig_m.add_trace(go.Scatter(x=df_f["periode"], y=df_f["OPM"], mode="lines+markers", name="OPM (%)", line=dict(color=SIDO_GREEN, width=2.5)))
        fig_m.add_trace(go.Scatter(x=df_f["periode"], y=df_f["NPM"], mode="lines+markers", name="NPM (%)", line=dict(color=SIDO_GOLD, width=2.5)))
        fig_m.update_layout(title="Margin Profitabilitas Kuartalan (%)", xaxis_title="Periode", yaxis_title="Persentase (%)", hovermode="x unified")
        st.plotly_chart(fig_m, use_container_width=True)

    with col2:
        fig_r = go.Figure()
        fig_r.add_trace(go.Scatter(x=df_f["periode"], y=df_f["ROA"], mode="lines+markers", name="ROA (%)", line=dict(color=SIDO_GREEN, width=2.5)))
        fig_r.add_trace(go.Scatter(x=df_f["periode"], y=df_f["ROE"], mode="lines+markers", name="ROE (%)", line=dict(color=SIDO_GOLD, width=2.5)))
        fig_r.update_layout(title="Return on Assets (ROA) & Return on Equity (ROE) Kuartalan (%)", xaxis_title="Periode", yaxis_title="Persentase (%)", hovermode="x unified")
        st.plotly_chart(fig_r, use_container_width=True)

    st.caption("Catatan: ROA dan ROE kuartalan tidak disetahunkan, dihitung menggunakan rata-rata saldo awal & akhir periode. Kuartal pertama pada dataset bernilai kosong (NaN) karena saldo awal periode sebelumnya tidak tersedia.")
    st.dataframe(
        df_f[["periode", "GPM", "OPM", "NPM", "ROA", "ROE"]].round(2),
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        fig_s = go.Figure()
        fig_s.add_trace(go.Bar(x=df_f["periode"], y=df_f["DAR"], name="DAR (%)", marker_color=SIDO_GREEN))
        fig_s.add_trace(go.Bar(x=df_f["periode"], y=df_f["DER"], name="DER (%)", marker_color=SIDO_GOLD))
        fig_s.update_layout(title="Rasio Solvabilitas Kuartalan: DAR vs DER (%)", barmode="group", xaxis_title="Periode", yaxis_title="Persentase (%)")
        st.plotly_chart(fig_s, use_container_width=True)

    with col2:
        fig_cf = go.Figure()
        x_years = [
            f"{yr}" if int(tahunan_f.loc[yr, "jumlah_kuartal"]) == 4 else f"{yr} ({int(tahunan_f.loc[yr, 'jumlah_kuartal'])}Q)"
            for yr in tahunan_f.index
        ]
        fig_cf.add_trace(go.Scatter(
            x=x_years,
            y=tahunan_f["laba_bersih"] / 1e6,
            mode="lines+markers+text",
            text=tahunan_f["laba_bersih"].apply(lambda v: f"Rp{v/1e6:.2f} T"),
            textposition="top center",
            name="Laba Bersih",
            line=dict(color=SIDO_GREEN, width=3),
        ))
        fig_cf.add_trace(go.Scatter(
            x=x_years,
            y=tahunan_f["arus_kas_operasi"] / 1e6,
            mode="lines+markers+text",
            text=tahunan_f["arus_kas_operasi"].apply(lambda v: f"Rp{v/1e6:.2f} T"),
            textposition="bottom center",
            name="Arus Kas Operasi",
            line=dict(color=SIDO_GOLD, width=3),
        ))
        fig_cf.update_layout(title="Perbandingan Laba Bersih vs Arus Kas Operasi Tahunan (Rp Triliun)", xaxis_type="category", yaxis_title="IDR Triliun")
        st.plotly_chart(fig_cf, use_container_width=True)

with tab4:
    st.subheader("Pemeriksaan Kualitas & Validasi Akuntansi")
    max_gpm_diff = float(df_f["selisih_gross_profit"].abs().max())
    max_bal_diff = float(df_f["selisih_neraca"].abs().max())
    raw_missing = int(raw_df.isnull().sum().sum())

    v1, v2, v3, v4 = st.columns(4)
    v1.metric("Jumlah Observasi", f"{len(df_f)} kuartal")
    v2.metric("Missing Values", f"{raw_missing}")
    v3.metric("Selisih Laba Kotor", f"{max_gpm_diff:,.0f} ({'Valid' if max_gpm_diff == 0 else 'Cek!'})")
    v4.metric("Selisih Persamaan Neraca", f"{max_bal_diff:,.0f} ({'Valid' if max_bal_diff == 0 else 'Cek!'})")

    st.subheader("Ringkasan Kinerja Tahunan")
    st.dataframe(tahunan_f.round(2), use_container_width=True)

    st.subheader("Dataset Kuartalan Lengkap & Hasil Rasio")
    st.dataframe(df_f.round(2), use_container_width=True, hide_index=True)
