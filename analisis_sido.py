"""
Analisis Kinerja Keuangan PT Industri Jamu dan Farmasi Sido Muncul Tbk (SIDO)
Periode: 2023 - 2025 (Data Kuartalan Q1-Q4)
Mata Kuliah: Analitik Data - Universitas Mercu Buana
"""

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Palet warna sesuai slide presentasi SIDO
SIDO_GREEN = "#0E5A4B"
SIDO_DARK = "#083D32"
SIDO_GOLD = "#C4A052"
SIDO_TEAL = "#2A8C7A"
SIDO_BG = "#F8FAF9"

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "SIDO_data_keuangan_2023-2025_Q1-Q4.csv"
OUTPUT_DIR = BASE_DIR / "output_charts"


def load_data(csv_path: Path = CSV_PATH) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(
            f"File dataset tidak ditemukan di: {csv_path}\n"
            "Pastikan file 'SIDO_data_keuangan_2023-2025_Q1-Q4.csv' berada di folder yang sama."
        )
    df = pd.read_csv(csv_path)
    df["periode"] = df["year"].astype(str) + "-" + df["quarter"]
    return df


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # 1. Konsistensi laba kotor
    df["cek_gross_profit"] = df["net_sales"] + df["cost_of_goods_sold"]
    df["selisih_gross_profit"] = df["gross_profit"] - df["cek_gross_profit"]

    # 2. Persamaan neraca (Aset = Liabilitas + Ekuitas)
    df["cek_neraca"] = df["total_liabilities"] + df["total_equity"]
    df["selisih_neraca"] = df["total_assets"] - df["cek_neraca"]

    # 3. Hubungan laba kotor -> operasional -> bersih
    df["selisih_laba_operasional"] = df["gross_profit"] - df["operating_profit"]
    df["selisih_laba_bersih"] = df["operating_profit"] - df["net_income"]
    return df


def compute_ratios(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Rasio Profitabilitas (%)
    df["gross_profit_margin"] = (df["gross_profit"] / df["net_sales"]) * 100
    df["operating_profit_margin"] = (df["operating_profit"] / df["net_sales"]) * 100
    df["net_profit_margin"] = (df["net_income"] / df["net_sales"]) * 100

    # Rasio Solvabilitas (%)
    df["debt_to_asset_ratio"] = (df["total_liabilities"] / df["total_assets"]) * 100
    df["debt_to_equity_ratio"] = (df["total_liabilities"] / df["total_equity"]) * 100

    # Rasio Return (ROA & ROE) berbasis rata-rata saldo awal & akhir (tidak disetahunkan)
    df["average_assets"] = (df["total_assets"] + df["total_assets"].shift(1)) / 2
    df["average_equity"] = (df["total_equity"] + df["total_equity"].shift(1)) / 2
    df["ROA"] = (df["net_income"] / df["average_assets"]) * 100
    df["ROE"] = (df["net_income"] / df["average_equity"]) * 100
    return df


def build_annual_summary(df: pd.DataFrame) -> pd.DataFrame:
    tahunan = df.groupby("year").agg(
        penjualan=("net_sales", "sum"),
        laba_bersih=("net_income", "sum"),
        arus_kas_operasi=("operating_cash_flow", "sum"),
    )
    tahunan["NPM"] = (tahunan["laba_bersih"] / tahunan["penjualan"]) * 100

    q4 = df[df["quarter"] == "Q4"].set_index("year")
    tahunan["total_aset"] = q4["total_assets"]
    tahunan["total_liabilitas"] = q4["total_liabilities"]
    tahunan["total_ekuitas"] = q4["total_equity"]
    tahunan["DAR"] = (tahunan["total_liabilitas"] / tahunan["total_aset"]) * 100
    tahunan["DER"] = (tahunan["total_liabilitas"] / tahunan["total_ekuitas"]) * 100

    tahunan["pertumbuhan_penjualan"] = tahunan["penjualan"].pct_change() * 100
    tahunan["pertumbuhan_laba"] = tahunan["laba_bersih"].pct_change() * 100
    return tahunan


def generate_charts(df: pd.DataFrame, tahunan: pd.DataFrame, output_dir: Path = OUTPUT_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["axes.edgecolor"] = "#D0D7D5"
    plt.rcParams["axes.linewidth"] = 0.8
    saved_files: list[Path] = []

    # 1. Tren Kuartalan (Penjualan, Laba Bersih, Arus Kas Operasi)
    fig, axes = plt.subplots(3, 1, figsize=(12, 11), sharex=True)
    series_cfg = [
        ("net_sales", "Tren Penjualan Bersih Kuartalan (IDR Juta)", SIDO_GREEN),
        ("net_income", "Tren Laba Bersih Kuartalan (IDR Juta)", SIDO_TEAL),
        ("operating_cash_flow", "Tren Arus Kas Operasi Kuartalan (IDR Juta)", SIDO_GOLD),
    ]
    for ax, (col, title, color) in zip(axes, series_cfg):
        ax.plot(df["periode"], df[col], marker="o", linewidth=2.4, color=color)
        ax.fill_between(df["periode"], df[col], alpha=0.08, color=color)
        ax.set_title(title, fontsize=12, fontweight="bold", color=SIDO_DARK, loc="left")
        ax.set_ylabel("IDR Juta")
        ax.grid(True, linestyle="--", alpha=0.4)
        for x, y in zip(df["periode"], df[col]):
            ax.annotate(
                f"{y:,.0f}",
                (x, y),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8,
                color="#333333",
            )
    plt.xticks(rotation=45)
    plt.tight_layout()
    p1 = output_dir / "01_tren_kuartalan.png"
    fig.savefig(p1, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(p1)

    # 2. Tren Penjualan Tahunan (IDR Triliun)
    fig, ax = plt.subplots(figsize=(9, 5))
    years_str = tahunan.index.astype(str)
    sales_t = tahunan["penjualan"] / 1_000_000
    bars = ax.bar(years_str, sales_t, color=SIDO_GREEN, width=0.55)
    ax.set_title("Tren Penjualan Bersih Tahunan SIDO (2023–2025)", fontsize=13, fontweight="bold", color=SIDO_DARK)
    ax.set_ylabel("IDR Triliun")
    ax.set_ylim(0, 5.0)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, sales_t):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 0.12,
            f"Rp{val:.2f} T",
            ha="center",
            va="bottom",
            fontweight="bold",
            color=SIDO_DARK,
        )
    plt.tight_layout()
    p2 = output_dir / "02_penjualan_tahunan.png"
    fig.savefig(p2, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(p2)

    # 3. Pertumbuhan Tahunan YoY (%)
    fig, ax = plt.subplots(figsize=(9, 5))
    growth_df = tahunan[["pertumbuhan_penjualan", "pertumbuhan_laba"]].dropna()
    x = np.arange(len(growth_df))
    w = 0.35
    b1 = ax.bar(x - w / 2, growth_df["pertumbuhan_penjualan"], width=w, label="Penjualan", color=SIDO_GREEN)
    b2 = ax.bar(x + w / 2, growth_df["pertumbuhan_laba"], width=w, label="Laba Bersih", color=SIDO_GOLD)
    ax.set_xticks(x)
    ax.set_xticklabels(growth_df.index.astype(str))
    ax.set_title("Pertumbuhan Tahunan (YoY %) Penjualan vs Laba Bersih SIDO", fontsize=13, fontweight="bold", color=SIDO_DARK)
    ax.set_ylabel("Pertumbuhan (%)")
    ax.set_ylim(0, 28)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bars_grp in (b1, b2):
        for bar in bars_grp:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.5,
                f"{val:.2f}%",
                ha="center",
                va="bottom",
                fontweight="bold",
                fontsize=9,
            )
    plt.tight_layout()
    p3 = output_dir / "03_pertumbuhan_yoy.png"
    fig.savefig(p3, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(p3)

    # 4. Dashboard Ringkasan 4 KPI Utama (2x2)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.suptitle("Dashboard Ringkasan Kinerja Keuangan SIDO (2023–2025)", fontsize=15, fontweight="bold", color=SIDO_DARK)

    panels = [
        (axes[0, 0], tahunan["penjualan"] / 1_000_000, "Penjualan Bersih (Rp Triliun)", SIDO_GREEN, "Rp{:.2f} T"),
        (axes[0, 1], tahunan["laba_bersih"] / 1_000_000, "Laba Bersih (Rp Triliun)", SIDO_TEAL, "Rp{:.2f} T"),
        (axes[1, 0], tahunan["NPM"], "Net Profit Margin (%)", SIDO_DARK, "{:.2f}%"),
        (axes[1, 1], tahunan["arus_kas_operasi"] / 1_000_000, "Arus Kas Operasi (Rp Triliun)", SIDO_GOLD, "Rp{:.2f} T"),
    ]
    for ax, series, title, color, fmt in panels:
        ax.plot(years_str, series, marker="o", linewidth=2.8, markersize=8, color=color)
        ax.set_title(title, fontsize=11, fontweight="bold", color=SIDO_DARK)
        ax.grid(True, linestyle="--", alpha=0.35)
        ymin, ymax = series.min(), series.max()
        pad = (ymax - ymin) * 0.45 if ymax > ymin else 1
        ax.set_ylim(max(0, ymin - pad), ymax + pad)
        for xi, yi in zip(years_str, series):
            ax.annotate(
                fmt.format(yi),
                (xi, yi),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center",
                fontweight="bold",
                fontsize=9.5,
                color=color,
            )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    p4 = output_dir / "04_dashboard_ringkasan.png"
    fig.savefig(p4, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(p4)

    return saved_files


def main() -> None:
    print("=" * 72)
    print("ANALISIS KINERJA KEUANGAN PT INDUSTRI JAMU DAN FARMASI SIDO MUNCUL TBK")
    print("Periode: 2023 - 2025 (12 Kuartal)")
    print("=" * 72)

    df = load_data()
    df = validate_data(df)
    df = compute_ratios(df)
    tahunan = build_annual_summary(df)

    print(f"\n[1] VALIDASI DATA")
    print(f"    - Ukuran dataset   : {df.shape[0]} baris x {df.shape[1]} kolom (asli 16 kolom)")
    print(f"    - Missing values   : {int(df.iloc[:, :16].isnull().sum().sum())}")
    print(f"    - Duplikasi baris  : {int(df.duplicated().sum())}")
    print(f"    - Max selisih GPM  : {df['selisih_gross_profit'].abs().max()} (0 = konsisten)")
    print(f"    - Max selisih Neraca: {df['selisih_neraca'].abs().max()} (0 = seimbang)")

    print("\n[2] RENTANG RASIO KEUANGAN KUARTALAN (2023-2025)")
    ratio_cols = [
        ("GPM", "gross_profit_margin"),
        ("OPM", "operating_profit_margin"),
        ("NPM", "net_profit_margin"),
        ("ROA", "ROA"),
        ("ROE", "ROE"),
        ("DAR", "debt_to_asset_ratio"),
        ("DER", "debt_to_equity_ratio"),
    ]
    for label, col in ratio_cols:
        print(f"    - {label:<4}: {df[col].min():6.2f}%  s/d  {df[col].max():6.2f}%")

    print("\n[3] RINGKASAN KINERJA TAHUNAN (Satuan IDR Juta & %)")
    print(tahunan.round(2).to_string())

    rata_penjualan = tahunan["penjualan"].mean()
    print(f"\n[4] RATA-RATA PENJUALAN TAHUNAN (2023-2025): Rp {rata_penjualan:,.2f} juta (Rp {rata_penjualan/1e6:.2f} T)")

    saved = generate_charts(df, tahunan)
    print("\n[5] GRAFIK BERHASIL DISIMPAN:")
    for path in saved:
        print(f"    - {path}")
    print("\nSelesai! Semua perhitungan & visualisasi berjalan tanpa error.")


if __name__ == "__main__":
    main()
