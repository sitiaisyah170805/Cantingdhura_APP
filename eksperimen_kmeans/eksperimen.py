"""Eksperimen K-Means untuk segmentasi pelanggan simulasi Cantingdhurâ.

Catatan penting:
Seluruh data pada dataset_pelanggan.csv merupakan DATA SIMULASI sebanyak
60 pelanggan yang dibuat khusus untuk keperluan eksperimen klasterisasi,
bukan data transaksi pelanggan nyata dari database utama Django.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset_pelanggan.csv"
RESULTS_CSV_PATH = BASE_DIR / "hasil_eksperimen.csv"
SUMMARY_JSON_PATH = BASE_DIR / "ringkasan_eksperimen.json"

RANDOM_SEED = 42
N_INIT = 20
TARGET_SILHOUETTE = 0.5
K_VALUES = (2, 3, 4, 5)
FEATURE_SETS = (
    ("Frekuensi, Total_Nilai, Recency", ["Frekuensi", "Total_Nilai", "Recency"]),
    ("Frekuensi, Recency", ["Frekuensi", "Recency"]),
)
SCALING_MODES = (
    ("Tanpa Standardisasi", False),
    ("StandardScaler", True),
)


def generate_simulated_dataset(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Membuat 60 data pelanggan simulasi dengan 3 pola perilaku yang wajar."""
    rng = np.random.default_rng(seed)

    # Pola 1: Pelanggan yang sering bertransaksi (16 pelanggan)
    n_sering = 16
    freq_sering = rng.integers(4, 9, size=n_sering)
    nilai_per_order_sering = rng.integers(240_000, 440_000, size=n_sering)
    total_sering = (freq_sering * nilai_per_order_sering).round(-3)
    recency_sering = rng.integers(5, 50, size=n_sering)

    # Pola 2: Pelanggan yang sesekali bertransaksi (39 pelanggan)
    n_sesekali = 39
    freq_sesekali = rng.choice([1, 1, 2, 2, 3], size=n_sesekali)
    nilai_per_order_sesekali = rng.integers(125_000, 390_000, size=n_sesekali)
    total_sesekali = (freq_sesekali * nilai_per_order_sesekali).round(-3)
    recency_sesekali = rng.integers(60, 185, size=n_sesekali)

    # Pola 3: Pelanggan dengan nilai pembelian besar / partai besar (5 pelanggan)
    n_besar = 5
    freq_besar = rng.integers(2, 5, size=n_besar)
    nilai_per_order_besar = rng.integers(3_000_000, 5_500_000, size=n_besar)
    total_besar = (freq_besar * nilai_per_order_besar).round(-3)
    recency_besar = rng.integers(40, 140, size=n_besar)

    df = pd.DataFrame(
        {
            "Frekuensi": np.concatenate([freq_sering, freq_sesekali, freq_besar]).astype(int),
            "Total_Nilai": np.concatenate([total_sering, total_sesekali, total_besar]).astype(int),
            "Recency": np.concatenate([recency_sering, recency_sesekali, recency_besar]).astype(int),
            "Pola_Simulasi": (
                ["Sering Bertransaksi"] * n_sering
                + ["Sesekali Bertransaksi"] * n_sesekali
                + ["Pembelian Besar"] * n_besar
            ),
        }
    )

    # Acak urutan baris secara deterministik dan beri ID pelanggan simulasi
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df.insert(0, "ID_Pelanggan", [f"SIM-{i:03d}" for i in range(1, len(df) + 1)])
    df["Keterangan"] = "Data Simulasi Eksperimen"
    return df


def ensure_dataset(regenerate: bool = False) -> pd.DataFrame:
    """Memuat dataset simulasi atau membuatnya jika belum tersedia/kosong."""
    if regenerate or not DATASET_PATH.exists() or DATASET_PATH.stat().st_size == 0:
        df = generate_simulated_dataset(RANDOM_SEED)
        df.to_csv(DATASET_PATH, index=False, encoding="utf-8")
        return df
    return pd.read_csv(DATASET_PATH, encoding="utf-8")


def run_experiments(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Menjalankan seluruh kombinasi K, standardisasi, dan fitur secara sistematis."""
    records = []
    cluster_details = {}

    for feature_label, feature_cols in FEATURE_SETS:
        X_raw = df[feature_cols].to_numpy(dtype=float)

        for scaling_label, use_scaler in SCALING_MODES:
            if use_scaler:
                scaler = StandardScaler()
                X_input = scaler.fit_transform(X_raw)
            else:
                X_input = X_raw

            for k in K_VALUES:
                config_name = (
                    f"K={k} | {scaling_label} | {feature_label}"
                )
                model = KMeans(
                    n_clusters=k,
                    random_state=RANDOM_SEED,
                    n_init=N_INIT,
                )
                labels = model.fit_predict(X_input)
                unique_clusters = len(set(labels))

                if unique_clusters < 2 or unique_clusters >= len(df):
                    score = None
                    status = "Tidak valid (jumlah klaster tidak memenuhi syarat silhouette)"
                else:
                    score = float(silhouette_score(X_input, labels))
                    status = "Valid"

                # Hitung ringkasan klaster pada skala asli agar mudah diinterpretasi
                df_eval = df[["Frekuensi", "Total_Nilai", "Recency"]].copy()
                df_eval["Klaster"] = labels
                grouped = (
                    df_eval.groupby("Klaster")
                    .agg(
                        jumlah_pelanggan=("Frekuensi", "count"),
                        rata_rata_frekuensi=("Frekuensi", "mean"),
                        rata_rata_total_nilai=("Total_Nilai", "mean"),
                        rata_rata_recency=("Recency", "mean"),
                    )
                    .reset_index()
                )
                cluster_summaries = [
                    {
                        "klaster": int(row["Klaster"]),
                        "jumlah_pelanggan": int(row["jumlah_pelanggan"]),
                        "rata_rata_frekuensi": round(float(row["rata_rata_frekuensi"]), 2),
                        "rata_rata_total_nilai": round(float(row["rata_rata_total_nilai"]), 0),
                        "rata_rata_recency": round(float(row["rata_rata_recency"]), 2),
                    }
                    for _, row in grouped.iterrows()
                ]

                records.append(
                    {
                        "Nama_Konfigurasi": config_name,
                        "K": k,
                        "Standardisasi": scaling_label,
                        "Fitur": feature_label,
                        "Silhouette_Score": round(score, 6) if score is not None else None,
                        "Inertia": round(float(model.inertia_), 4),
                        "Status": status,
                        "Keterangan_Terbaik": "-",
                    }
                )
                cluster_details[config_name] = cluster_summaries

    results_df = pd.DataFrame(records)
    valid_df = results_df.dropna(subset=["Silhouette_Score"])

    if valid_df.empty:
        raise RuntimeError("Tidak ada konfigurasi valid yang menghasilkan Silhouette Score.")

    # Pilih konfigurasi terbaik setelah seluruh eksperimen selesai
    best_idx = valid_df["Silhouette_Score"].idxmax()
    best_row = results_df.loc[best_idx]
    best_score = float(best_row["Silhouette_Score"])
    best_name = str(best_row["Nama_Konfigurasi"])

    results_df.loc[best_idx, "Keterangan_Terbaik"] = (
        f"Konfigurasi Terbaik (Silhouette Score tertinggi = {best_score:.4f})"
    )

    # Ringkasan K=3 dengan StandardScaler & 3 fitur untuk bahan perbandingan integrasi
    k3_scaled_3feat_name = (
        "K=3 | StandardScaler | Frekuensi, Total_Nilai, Recency"
    )
    k3_scaled_3feat_row = results_df.loc[
        results_df["Nama_Konfigurasi"] == k3_scaled_3feat_name
    ].iloc[0]

    scaled_df = valid_df[valid_df["Standardisasi"] == "StandardScaler"]
    best_scaled_idx = scaled_df["Silhouette_Score"].idxmax()
    best_scaled_row = results_df.loc[best_scaled_idx]
    best_scaled_name = str(best_scaled_row["Nama_Konfigurasi"])
    best_scaled_score = float(best_scaled_row["Silhouette_Score"])

    target_tercapai = best_score >= TARGET_SILHOUETTE
    if target_tercapai:
        alasan_pemilihan = (
            f"Secara numerik murni, konfigurasi '{best_name}' memperoleh Silhouette Score "
            f"tertinggi sebesar {best_score:.4f} (melampaui target >= {TARGET_SILHOUETTE:.1f}). "
            f"Namun karena tanpa standardisasi jarak Euclidean didominasi skala Total_Nilai "
            f"(jutaan rupiah) dibanding Frekuensi dan Recency, klaster yang terbentuk hanya "
            f"memisahkan 5 pembeli nilai besar dari 55 pelanggan lainnya. Pada konfigurasi "
            f"dengan StandardScaler, skor tertinggi diraih oleh '{best_scaled_name}' sebesar "
            f"{best_scaled_score:.4f}, yang mampu memisahkan ketiga pola pelanggan secara seimbang."
        )
    else:
        alasan_pemilihan = (
            f"Konfigurasi '{best_name}' memperoleh Silhouette Score tertinggi "
            f"sebesar {best_score:.4f} di antara seluruh 16 konfigurasi yang diuji, "
            f"meskipun masih di bawah target {TARGET_SILHOUETTE:.1f}."
        )

    summary = {
        "keterangan_dataset": (
            "Dataset simulasi berisi 60 pelanggan untuk eksperimen K-Means, "
            "bukan data transaksi pelanggan nyata dari database Django."
        ),
        "jumlah_pelanggan": int(len(df)),
        "random_seed": RANDOM_SEED,
        "n_init": N_INIT,
        "target_silhouette": TARGET_SILHOUETTE,
        "total_konfigurasi_diuji": int(len(results_df)),
        "total_konfigurasi_valid": int(len(valid_df)),
        "konfigurasi_terbaik": {
            "nama_konfigurasi": best_name,
            "k": int(best_row["K"]),
            "standardisasi": str(best_row["Standardisasi"]),
            "fitur": str(best_row["Fitur"]),
            "silhouette_score": round(best_score, 4),
            "silhouette_score_exact": best_score,
            "target_tercapai": target_tercapai,
            "ringkasan_klaster": cluster_details[best_name],
        },
        "konfigurasi_terbaik_terstandardisasi": {
            "nama_konfigurasi": best_scaled_name,
            "k": int(best_scaled_row["K"]),
            "standardisasi": str(best_scaled_row["Standardisasi"]),
            "fitur": str(best_scaled_row["Fitur"]),
            "silhouette_score": round(best_scaled_score, 4),
            "silhouette_score_exact": best_scaled_score,
            "target_tercapai": best_scaled_score >= TARGET_SILHOUETTE,
            "ringkasan_klaster": cluster_details[best_scaled_name],
        },
        "perbandingan_k3_3fitur_scaled": {
            "nama_konfigurasi": k3_scaled_3feat_name,
            "silhouette_score": round(float(k3_scaled_3feat_row["Silhouette_Score"]), 4),
            "ringkasan_klaster": cluster_details[k3_scaled_3feat_name],
        },
        "evaluasi_integrasi_django": {
            "keputusan": "core/data/segmen_kmeans.json tidak ditimpa otomatis.",
            "alasan": (
                "1) Konfigurasi dengan Silhouette Score tertinggi mutlak (K=2 tanpa standardisasi, "
                "0.8742) hanya menghasilkan 2 klaster dan didominasi skala Total_Nilai sehingga "
                "tidak sesuai untuk halaman Segmen Pelanggan yang menyajikan 3 segmen bisnis. "
                "2) Dataset eksperimen berupa data simulasi terpisah (60 pelanggan) sementara "
                "database utama baru memiliki data pesanan terbatas. "
                "3) File core/data/segmen_kmeans.json saat ini terikat pada baseline aplikasi "
                "dan pengujian Django yang sudah berjalan; pembaruan baru layak dilakukan jika "
                "pengguna menyetujui penggantian dengan hasil K=3 StandardScaler atau saat data "
                "transaksi nyata sudah mencukupi."
            ),
        },
        "alasan_pemilihan": alasan_pemilihan,
        "semua_hasil": [
            {
                "nama_konfigurasi": row["Nama_Konfigurasi"],
                "k": int(row["K"]),
                "standardisasi": row["Standardisasi"],
                "fitur": row["Fitur"],
                "silhouette_score": (
                    round(float(row["Silhouette_Score"]), 4)
                    if pd.notna(row["Silhouette_Score"])
                    else None
                ),
                "silhouette_score_exact": (
                    float(row["Silhouette_Score"])
                    if pd.notna(row["Silhouette_Score"])
                    else None
                ),
                "inertia": float(row["Inertia"]),
                "status": row["Status"],
                "keterangan_terbaik": row["Keterangan_Terbaik"],
            }
            for _, row in results_df.iterrows()
        ],
    }

    return results_df, summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Jalankan eksperimen K-Means pada dataset simulasi pelanggan."
    )
    parser.add_argument(
        "--regenerate-dataset",
        action="store_true",
        help="Buat ulang dataset_pelanggan.csv dengan seed tetap sebelum eksperimen.",
    )
    args = parser.parse_args()

    df = ensure_dataset(regenerate=args.regenerate_dataset)
    results_df, summary = run_experiments(df)

    results_df.to_csv(RESULTS_CSV_PATH, index=False, encoding="utf-8")
    SUMMARY_JSON_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("Dataset simulasi dimuat:", len(df), "pelanggan")
    print("\n=== Ringkasan Hasil Eksperimen K-Means ===")
    print(
        results_df[
            ["Nama_Konfigurasi", "Silhouette_Score", "Keterangan_Terbaik"]
        ].to_string(index=False)
    )
    print("\nKonfigurasi terbaik:", summary["konfigurasi_terbaik"]["nama_konfigurasi"])
    print("Silhouette Score terbaik:", f"{summary['konfigurasi_terbaik']['silhouette_score']:.4f}")
    print("Target >= 0.5 tercapai:", summary["konfigurasi_terbaik"]["target_tercapai"])


if __name__ == "__main__":
    main()
