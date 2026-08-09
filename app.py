from flask import (Flask, render_template, request, redirect, url_for,flash, session, send_file, jsonify,)
from werkzeug.utils import secure_filename
from services.kmeans_service import (kmeans_manual, silhouette_score_manual, davies_bouldin_index_manual, find_best_k_elbow  # Tambahkan ini
)
from collections import Counter
from openpyxl import Workbook
import matplotlib.pyplot as plt
from datetime import datetime
import io
import os
import folium
import random
import math
import numpy as np
import pandas as pd
from fpdf import FPDF
import time

# Import konfigurasi Anda
from config import *

app = Flask(__name__)
app.secret_key = SECRET_KEY

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["RESULT_FOLDER"] = RESULT_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

# --- FITUR UTAMA: Sesuai urutan kolom database rekapitulasi_mapping Anda ---
FITUR_KOLOM = [
    "Penambangan_Illegal",
    "Kerusakan_Ekosistem",
    "Tanpa_Izin_Dokumen",
    "Pencurian",
    "Percobaan_Pencurian",
    "Penyelundupan_Manusia",
    "Pelanggaran_Wilayah",
    "Penyelundupan_Miras",
    "Penyelundupan_Hewan",
    "Penyelundupan_Barang",
    "Penyelundupan_Narkoba",
    "Penyelundupan_Senjata",
    "Penyelundupan_BBM",
    "Penangkapan_ikan_menggunakan_alat_bom",
    "IUU_fishing",
    "Kerusakan_Ekosistem_Lain",
    "Penyelundupan_Kayu",
    "Perampokan",
    "Penyelundupan_BMKT",
    "Human_Trafficking",
]

DAFTAR_BULAN = [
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

# --- PEMETAAN KOLOM: Menyelaraskan teks logis visual dengan nama kolom database MySQL ---
KOLOM_MAPPING = {
    "Penambangan_Illegal": "Penambangan Illegal",
    "Kerusakan_Ekosistem": "Kerusakan Ekosistem",
    "Tanpa_Izin_Dokumen": "Tanpa Izin/Dokumen",
    "Pencurian": "Pencurian",
    "Percobaan_Pencurian": "Percobaan Pencurian",
    "Penyelundupan_Manusia": "Penyelundupan Manusia",
    "Pelanggaran_Wilayah": "Pelanggaran Wilayah",
    "Penyelundupan_Miras": "Penyelundupan Miras",
    "Penyelundupan_Hewan": "Penyelundupan Hewan",
    "Penyelundupan_Barang": "Penyelundupan Barang",
    "Penyelundupan_Narkoba": "Penyelundupan Narkoba",
    "Penyelundupan_Senjata": "Penyelundupan Senjata",
    "Penyelundupan_BBM": "Penyelundupan BBM",
    "Penangkapan_Ikan_Bom": "Penangkapan Ikan Menggunakan Alat/Bom",
    "IUU_Fishing": "IUU Fishing",
    "Kerusakan_Ekosistem_Lain": "Kerusakan Ekosistem Lain",
    "Penyelundupan_Kayu": "Penyelundupan Kayu",
    "Perampokan": "Perampokan",
    "Penyelundupan_BMKT": "Penyelundupan BMKT",
    "Human_Trafficking": "Human Trafficking",
}
KOORDINAT = {
    "Laut Arafuru Bagian Tengah": [-7.0, 136.0],
    "Samudra Hindia Selatan NTT": [-11.0, 121.0],
    "Samudra Pasifik Utara Papua": [2.0, 140.5],
    "Selat Malaka Bagian Tengah": [3.0, 100.5],
    "Samudra Hindia Barat Aceh": [5.0, 93.0],
    "Samudra Hindia Barat Kep. Nias": [0.5, 95.5],
    "Samudra Hindia Barat Kep. Mentawai": [-2.5, 98.0],
    "Samudra Hindia Barat Bengkulu": [-4.5, 100.5],
    "Laut Banda": [-5.5, 129.5],
    "Samudra Hindia Barat Lampung": [-6.5, 102.0],
    "Laut Maluku": [1.0, 126.5],
    "Samudra Hindia Selatan Jawa Barat": [-8.0, 107.0],
    "Samudra Hindia Selatan Jawa Timur": [-9.5, 113.0],
    "Selat Malaka Bagian Utara": [5.5, 99.5],
    "Laut Natuna Utara": [6.0, 109.0],
    "Laut Jawa Bagian Tengah": [-5.8, 111.0],
    "Laut Jawa Bagian Timur": [-6.0, 114.0],
    "Laut Bali": [-8.3, 115.3],
    "Teluk Bali": [-8.15, 114.55],
    "Selat Makassar Bagian Selatan": [-3.0, 117.0],
    "Laut Seram": [-3.0, 130.0],
    "Laut Arafuru Bagian Utara": [-5.0, 136.0],
    "Laut Flores": [-7.5, 121.0],
    "Selat Karimata Bagian Selatan": [-2.5, 108.5],
    "Selat Karimata Bagian Utara": [0.5, 108.5],
    "Samudra Hindia Selatan Banten": [-7.5, 105.5],
    "Samudra Hindia Selatan Jawa Tengah": [-8.5, 109.5],
    "Samudra Hindia Selatan DI Yogyakarta": [-8.8, 110.5],
    "Samudra Hindia Selatan Bali": [-9.0, 115.0],
    "Samudra Hindia Selatan NTB": [-9.5, 117.5],
    "Laut Jawa Bagian Barat": [-5.8, 108.0],
    "Laut Sumbawa": [-8.3, 118.5],
    "Selat Makassar Bagian Utara": [1.5, 118.0],
    "Selat Makassar Bagian Tengah": [-0.5, 118.0],
    "Laut Sulawesi Bagian Timur": [4.0, 124.5],
    "Laut Sulawesi Bagian Barat": [4.0, 120.5],
    "Laut Sulawesi Bagian Tengah": [4.0, 122.5],
    "Samudra Pasifik Utara Maluku": [3.0, 128.0],
    "Samudra Pasifik Utara Papua Barat Daya": [1.5, 132.0],
    "Laut Arafuru Bagian Barat": [-7.0, 133.0],
    "Laut Arafuru Bagian Timur": [-7.0, 138.5],
    "samudra pasifik utara papua": [1.5, 134.0],
}


def create_temp_chart(filename, chart_type, labels, values, title, colors=None):
    plt.figure(figsize=(6, 4))
    if chart_type == "line":
        plt.plot(labels, values, marker="o", color="#0d6efd")
        plt.title(title)
    elif chart_type == "bar":
        plt.bar(labels, values, color=colors if colors else "#0d6efd")
        plt.title(title)
    elif chart_type == "pie":
        plt.pie(values, labels=labels, autopct="%1.1f%%", colors=colors)
        plt.title(title)

    path = os.path.join(app.config["RESULT_FOLDER"], f"{filename}.png")
    plt.savefig(path)
    plt.close()
    return path


def get_db_connection():
    import pymysql

    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
    )


def cari_daerah_terdekat(lat, lon):
    jarak_terdekat = float("inf")
    daerah_terpilih = "Tidak Diketahui"
    for daerah, koor in KOORDINAT.items():
        jarak = math.sqrt((lat - koor[0]) ** 2 + (lon - koor[1]) ** 2)
        if jarak < jarak_terdekat:
            jarak_terdekat = jarak
            daerah_terpilih = daerah
    return daerah_terpilih


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_rekapitulasi_mapping():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("TRUNCATE TABLE rekapitulasi_mapping")
    # 1. Masukkan semua daerah dari KOORDINAT
    for daerah in KOORDINAT.keys():
        cursor.execute(
            "INSERT INTO rekapitulasi_mapping (daerah) VALUES (%s)", (daerah,)
        )
    koordinat_map = {k.lower().strip(): k for k in KOORDINAT.keys()}
    cursor.execute(
        "SELECT tanggal, jenis_pelanggaran, daerah_maritim FROM pelanggaran_laut"
    )
    all_records = cursor.fetchall()
    rev_kolom_mapping = {v: k for k, v in KOLOM_MAPPING.items()}
    bulan_indo = {
        "01": "Januari",
        "02": "Februari",
        "03": "Maret",
        "04": "April",
        "05": "Mei",
        "06": "Juni",
        "07": "Juli",
        "08": "Agustus",
        "09": "September",
        "10": "Oktober",
        "11": "November",
        "12": "Desember",
    }
    for rec in all_records:
        drh_raw = str(rec["daerah_maritim"]).strip()
        drh_key = drh_raw.lower()
        # Tentukan daerah target (Gunakan koordinat_map, jika tidak ketemu masuk "Lainnya")
        if drh_key in koordinat_map:
            drh = koordinat_map[drh_key]
        else:
            drh = "Lainnya"
        jns = rec["jenis_pelanggaran"]
        target_kolom_jns = rev_kolom_mapping.get(jns, jns)
        # Update jenis pelanggaran (Gunakan try-except agar tidak berhenti saat kolom tidak ada)
        try:
            cursor.execute(
                f"UPDATE rekapitulasi_mapping SET {target_kolom_jns} = {target_kolom_jns} + 1 WHERE daerah = %s",
                (drh,),
            )
        except:
            pass
        # Update bulan
        try:
            if rec["tanggal"]:
                tgl_dt = pd.to_datetime(rec["tanggal"], errors="coerce")
                if pd.notnull(tgl_dt):
                    bln_nama = bulan_indo.get(tgl_dt.strftime("%m"))
                    if bln_nama:
                        cursor.execute(
                            f"UPDATE rekapitulasi_mapping SET {bln_nama} = {bln_nama} + 1 WHERE daerah = %s",
                            (drh,),
                        )
        except Exception:
            continue
    conn.commit()
    cursor.close()
    conn.close()


def create_chart_image(data, labels, title, filename):
    plt.figure(figsize=(6, 4))
    plt.bar(labels, data, color="skyblue")
    plt.title(title)
    plt.savefig(f"static/{filename}.png")
    plt.close()


def regenerate_assets_from_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM hasil_clustering")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    if not rows:
        return
    os.makedirs(app.config["RESULT_FOLDER"], exist_ok=True)
    output_path = os.path.join(app.config["RESULT_FOLDER"], "hasil_klasterisasi.xlsx")
    wb = Workbook()
    ws = wb.active
    ws.title = "Hasil Clustering"
    ws.append(
        [
            "Daerah Maritim",
            "Total Kasus Pelanggaran",
            "Kategori Kesiapan Zona",
            "Identitas Klaster",
        ]
    )
    for r in rows:
        ws.append(
            [r["daerah"], r["total_pelanggaran"], r["zona"], f"Cluster {r['cluster']}"]
        )
    wb.save(output_path)
    os.makedirs("static", exist_ok=True)
    peta = folium.Map(location=[-2.5, 118.0], zoom_start=5)
    random.seed(42)
    for r in rows:
        daerah = r["daerah"]
        zona = r["zona"]
        cluster = r["cluster"]
        total = r["total_pelanggaran"]
        if daerah in KOORDINAT:
            lat = KOORDINAT[daerah][0] + random.uniform(-0.05, 0.05)
            lon = KOORDINAT[daerah][1] + random.uniform(-0.05, 0.05)
            warna_map = {
                "Kerawanan Sangat Tinggi":"red",
                "Kerawanan Tinggi":"orange",
                "Kerawanan Sedang":"green",
                "Kerawanan Rendah":"blue",
                "Aman":"cadetblue"
            }
            warna = warna_map.get(zona.strip(),"gray")
          
            html_popup = f"""
            <div style='font-family: Arial, sans-serif; width: 180px;'>
                <h6 style='margin: 0 0 5px 0; color: #1565c0;'><b>{daerah}</b></h6>
                <hr style='margin: 5px 0;'>
                <span style='font-size: 12px;'>
                    <b>Klaster:</b> Cluster {cluster}<br>
                    <b>Kategori:</b> {zona}<br>
                    <b>Total Kejadian:</b> {int(total)} kasus
                </span>
            </div>
            """
            folium.Marker(
                [lat, lon],
                popup=folium.Popup(html_popup, max_width=250),
                icon=folium.Icon(color=warna),
            ).add_to(peta)
    peta.save("static/peta_cluster.html")


# =========================================================================
# CLUSTERING ENGINE (K-MEANS MURNI)
# =========================================================================


def hitung_jarak_euclidean(p1, p2):
    return math.sqrt(sum((p1[i] - p2[i]) ** 2 for i in range(len(p1))))


# def inisialisasi_kmeans_plus_plus(data, k, seed=42):
#     np.random.seed(seed)
#     n_samples = len(data)
#     if n_samples == 0:
#         return []

#     centroids = [data[np.random.randint(n_samples)]]
#     for _ in range(1, k):
#         dist_sq = []
#         for x in data:
#             min_d = min(
#                 sum((x[i] - c[i]) ** 2 for i in range(len(x))) for c in centroids
#             )
#             dist_sq.append(min_d)
#         sum_dist = sum(dist_sq)
#         probs = [d / sum_dist if sum_dist > 0 else 1.0 / n_samples for d in dist_sq]
#         cum_probs = np.cumsum(probs)
#         r = np.random.rand()
#         selected_idx = 0
#         for idx, val in enumerate(cum_probs):
#             if r < val:
#                 selected_idx = idx
#                 break
#         centroids.append(data[selected_idx])
#     return centroids


# def run_kmeans_engine(data, k, max_iter=300, seed=42):
#     centroids = inisialisasi_kmeans_plus_plus(data, k, seed=seed)
#     labels = [0] * len(data)
#     for _ in range(max_iter):
#         new_labels = []
#         for x in data:
#             distances = [hitung_jarak_euclidean(x, c) for c in centroids]
#             new_labels.append(distances.index(min(distances)))
#         new_centroids = []
#         for j in range(k):
#             cluster_points = [data[i] for i in range(len(data)) if new_labels[i] == j]
#             if cluster_points:
#                 mean_point = [
#                     sum(dim) / len(cluster_points) for dim in zip(*cluster_points)
#                 ]
#                 new_centroids.append(mean_point)
#             else:
#                 new_centroids.append(centroids[j])
#         if new_labels == labels:
#             break
#         labels = new_labels
#         centroids = new_centroids
#     inertia = 0.0
#     for i, x in enumerate(data):
#         inertia += sum((x[d] - centroids[labels[i]][d]) ** 2 for d in range(len(x)))
#     return labels, centroids, inertia


# def hitung_silhouette_pure(data, labels):
#     n_samples = len(data)
#     if len(set(labels)) < 2:
#         return 0.0
#     scores = []
#     for i in range(n_samples):
#         curr_label = labels[i]
#         same_cluster = [
#             data[j] for j in range(n_samples) if labels[j] == curr_label and j != i
#         ]
#         if not same_cluster:
#             scores.append(0.0)
#             continue
#         a_i = sum(
#             hitung_jarak_euclidean(data[i], other) for other in same_cluster
#         ) / len(same_cluster)
#         b_i = float("inf")
#         for label in set(labels):
#             if label == curr_label:
#                 continue
#             other_cluster = [data[j] for j in range(n_samples) if labels[j] == label]
#             avg_dist = sum(
#                 hitung_jarak_euclidean(data[i], other) for other in other_cluster
#             ) / len(other_cluster)
#             if avg_dist < b_i:
#                 b_i = avg_dist
#         s_i = (b_i - a_i) / max(a_i, b_i) if max(a_i, b_i) > 0 else 0.0
#         scores.append(s_i)
#     return sum(scores) / n_samples if scores else 0.0


# def hitung_dbi_pure(data, labels, centroids):
    k = len(centroids)
    if k < 2:
        return 0.0
    S = []
    for j in range(k):
        cluster_points = [data[i] for i in range(len(data)) if labels[i] == j]
        if not cluster_points:
            S.append(0.0)
            continue
        avg_d = sum(
            hitung_jarak_euclidean(x, centroids[j]) for x in cluster_points
        ) / len(cluster_points)
        S.append(avg_d)
    R = []
    for i in range(k):
        R_i = []
        for j in range(k):
            if i == j:
                continue
            M_ij = hitung_jarak_euclidean(centroids[i], centroids[j])
            if M_ij == 0:
                continue
            R_i.append((S[i] + S[j]) / M_ij)
        R.append(max(R_i) if R_i else 0.0)
    return sum(R) / k


# ================================================================================================


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin":
            session["login"] = True
            session["username"] = username
            flash("Login berhasil!", "success")
            return redirect(url_for("index"))
        flash("Username atau password salah!", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Berhasil logout!", "success")
    return redirect(url_for("login"))


@app.route("/")
def index():
    if "login" not in session:
        return redirect(url_for("login"))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) as total_data, COUNT(DISTINCT cluster) as total_cluster, SUM(total_pelanggaran) as total_pelanggaran FROM hasil_clustering"
    )
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    if not stats or stats["total_data"] == 0:
        return render_template("index.html", show_dashboard=False)
    return render_template(
        "index.html",
        show_dashboard=True,
        total_data=stats["total_data"],
        total_cluster=stats["total_cluster"],
        total_pelanggaran=stats["total_pelanggaran"] or 0,
    )


@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    if "login" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("File belum dipilih!", "danger")
            return redirect(request.url)
        filename = secure_filename(file.filename)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)

        try:
            if filename.endswith(".csv"):
                df_raw = pd.read_csv(save_path)
            else:
                df_raw = pd.read_excel(save_path)

            df_raw.columns = df_raw.columns.str.strip().str.lower()
            kolom_lat = [c for c in df_raw.columns if "lat" in c][0]
            kolom_lon = [c for c in df_raw.columns if "long" in c or "lng" in c][0]
            kolom_tgl = [c for c in df_raw.columns if "tgl" in c or "tanggal" in c][0]
            kolom_jns = [
                c for c in df_raw.columns if "jenis" in c or "pelanggaran" in c
            ][0]

            df_raw = df_raw.dropna(subset=[kolom_lon, kolom_lat])
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("TRUNCATE TABLE pelanggaran_laut")

            for _, row_data in df_raw.iterrows():
                try:
                    val_tgl = row_data.get(kolom_tgl)
                    tgl = None
                    if pd.notnull(val_tgl) and str(val_tgl).strip() != "":
                        tgl = pd.to_datetime(
                            str(val_tgl).split()[0].strip(), errors="coerce"
                        ).strftime("%Y-%m-%d")
                    jenis = str(row_data.get(kolom_jns, "Lainnya")).strip()
                    lon = float(str(row_data.get(kolom_lon)).strip())
                    lat = float(str(row_data.get(kolom_lat)).strip())
                    daerah_maritim = cari_daerah_terdekat(lat, lon)

                    cursor.execute(
                        "INSERT INTO pelanggaran_laut (tanggal, jenis_pelanggaran, longitude, latitude, daerah_maritim, sumber_file) VALUES (%s, %s, %s, %s, %s, %s)",
                        (tgl, jenis, lon, lat, daerah_maritim, filename),
                    )
                except Exception:
                    continue
            conn.commit()
            cursor.close()
            conn.close()
            generate_rekapitulasi_mapping()
            flash("Data mentah berhasil dibersihkan dan disimpan ke MySQL!", "success")
            return redirect(url_for("show_data"))
        except Exception as e:
            flash(f"Gagal memproses file mentah: {str(e)}", "danger")
            return redirect(request.url)
    return render_template("upload.html")


@app.route("/show-data")
def show_data():
    if "login" not in session:
        return redirect(url_for("login"))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pelanggaran_laut")
    db_data = cursor.fetchall()
    cursor.close()
    conn.close()
    headers = [
        "No",
        "ID",
        "Tanggal",
        "Jenis Pelanggaran",
        "Longitude",
        "Latitude",
        "Daerah Maritim",
        "Sumber File",
    ]
    return render_template(
        "show_data.html",
        headers=headers,
        data=db_data[:1200],
        total_data=len(db_data),
        total_invalid=0,
        jumlah_atribut=len(headers),
    )


@app.route("/mapping")
def show_mapping_page():
    if "login" not in session:
        return redirect(url_for("login"))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rekapitulasi_mapping")
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        "mapping.html",
        data_mapping=records,
        kolom_mapping=KOLOM_MAPPING,
        daftar_fitur=FITUR_KOLOM,
        daftar_bulan=DAFTAR_BULAN,
    )


@app.route("/cluster")
def cluster():
    if "login" not in session:
        return redirect(url_for("login"))
    return render_template("cluster.html")


@app.route("/process-cluster", methods=["POST"])
def process_cluster():

    if "login" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM rekapitulasi_mapping")
            all_mapping_records = cursor.fetchall()
    finally:
        conn.close()

    if not all_mapping_records:
        flash("Tidak ada data!", "danger")
        return redirect(url_for("upload_file"))

    SEMUA_KOLOM = FITUR_KOLOM + DAFTAR_BULAN

    valid = []
    matrix_raw = []

    # ==========================================
    # Membentuk Matriks Data
    # ==========================================
    for rec in all_mapping_records:

        row_values = [
            float(rec.get(col, 0) or 0)
            for col in SEMUA_KOLOM
        ]

        total_pelanggaran = sum(
            float(rec.get(fitur, 0) or 0)
            for fitur in FITUR_KOLOM
        )

        valid.append({
            "Daerah": rec["daerah"],
            "TOTAL_PELANGGARAN": total_pelanggaran,
            "Cluster_Raw": 0
        })

        matrix_raw.append(row_values)

    if len(valid) < 2:
        flash("Minimal 2 daerah diperlukan.", "danger")
        return redirect(url_for("upload_file"))

    # ==========================================
    # ELBOW + KMEANS
    # ==========================================
    max_k = min(5, len(valid))

    hasil_elbow = find_best_k_elbow(
        matrix_raw,
        min_k=2,
        max_k=max_k
    )

    best_k = hasil_elbow["best_k"]
    labels = hasil_elbow["labels"]
    centroids = hasil_elbow["centroids"]

    # ==========================================
    # SIMPAN KE SESSION
    # ==========================================
    session["best_k"] = best_k
    session["evaluations"] = hasil_elbow["evaluations"]
    session["final_silhouette"] = round(
        hasil_elbow["silhouette"], 4
    )
    session["final_dbi"] = round(
        hasil_elbow["dbi"], 4
    )

    # ==========================================
    # Simpan label cluster
    # ==========================================
    for i, label in enumerate(labels):
        valid[i]["Cluster_Raw"] = label

    # ==========================================
    # Ranking Cluster
    # (tetap memakai logika Anda)
    # ==========================================
    cluster_scores = {}

    for c_id in range(best_k):
        cluster_scores[c_id] = sum(
            centroids[c_id]
        )

    sorted_cluster = sorted(
        cluster_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    new_id_mapping = {
        old_id: i + 1
        for i, (old_id, _) in enumerate(sorted_cluster)
    }

    zona_list = [
        "Kerawanan Sangat Tinggi",
        "Kerawanan Tinggi",
        "Kerawanan Sedang",
        "Kerawanan Rendah"
    ]

    # ==========================================
    # SIMPAN DATA CENTROID
    # ==========================================
    centroids_session_data = []

    for idx_fitur, fitur in enumerate(FITUR_KOLOM):

        nilai_cluster = {}

        for old_id, new_id in new_id_mapping.items():

            nilai_cluster[str(new_id)] = round(
                centroids[old_id][idx_fitur],
                4
            )

        centroids_session_data.append({
            "nama_parameter": fitur,
            "nilai_per_cluster": nilai_cluster
        })

    session["centroids_data"] = centroids_session_data

    # ==========================================
    # SIMPAN DATABASE
    # ==========================================
    try:

        conn = get_db_connection()

        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE hasil_clustering")

        for i, row in enumerate(valid):

            old_id = labels[i]

            new_id = new_id_mapping[old_id]

            zona = (
                zona_list[new_id - 1]
                if (new_id - 1) < len(zona_list)
                else "Aman"
            )

            cursor.execute("""

                INSERT INTO hasil_clustering
                (daerah,total_pelanggaran,centroid,cluster,zona)

                VALUES(%s,%s,%s,%s,%s)

            """, (

                row["Daerah"],

                int(row["TOTAL_PELANGGARAN"]),

                float(cluster_scores[old_id]),

                new_id,

                zona

            ))

        conn.commit()

        cursor.close()

        conn.close()

    except Exception as e:

        flash(f"Gagal simpan ke DB: {e}", "danger")

        return redirect(url_for("upload_file"))

    # ==========================================
    # Generate Asset Peta
    # ==========================================
    regenerate_assets_from_db()

    flash(
        f"Klasterisasi berhasil dengan {best_k} cluster.",
        "success"
    )

    return redirect(url_for("show_result_page"))


@app.route("/result")
def show_result_page():
    if "login" not in session:
        return redirect(url_for("login"))
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    daerah AS Daerah,
                    total_pelanggaran AS TOTAL_PELANGGARAN,
                    centroid AS Centroid,
                    cluster AS Cluster,
                    zona AS Zona
                FROM hasil_clustering
                ORDER BY cluster ASC, daerah ASC
            """)
            valid_rows = cursor.fetchall()
            cursor.execute("""
                SELECT daerah_maritim, jenis_pelanggaran
                FROM pelanggaran_laut
            """)
            raw_records = cursor.fetchall()
    finally:
        conn.close()
    if not valid_rows:
        flash("Jalankan proses klasterisasi terlebih dahulu.", "warning")
        return redirect(url_for("cluster"))

    # ==========================================
    # Ringkasan Cluster
    # ==========================================
    list_cluster_id = sorted({r["Cluster"] for r in valid_rows})
    summary = []
    for cluster_id in list_cluster_id:
        cluster_data = [
            r for r in valid_rows
            if r["Cluster"] == cluster_id
        ]
        jumlah = len(cluster_data)
        persentase = round(
            jumlah / len(valid_rows) * 100,
            2
        )
        zona = cluster_data[0]["Zona"]
        centroid = cluster_data[0]["Centroid"]
        daerah_cluster = {
            r["Daerah"] for r in cluster_data
        }
        counter = Counter(
            r["jenis_pelanggaran"]
            for r in raw_records
            if r["daerah_maritim"] in daerah_cluster
        )
        dominan = ", ".join(
            f"{nama} ({jumlah})"
            for nama, jumlah in counter.most_common()
        )
        if dominan == "":
            dominan = "Tidak Ada"
        summary.append({
            "Cluster": cluster_id,
            "Zona": zona,
            "Jumlah_Data": jumlah,
            "Persentase": persentase,
            "Daerah_Dominan": dominan,
            "Centroid": centroid
        })

    # ==========================================
    # Chart
    # ==========================================

    cluster_chart = dict(
        Counter(
            f"Cluster {r['Cluster']}"
            for r in valid_rows
        )
    )
    zona_chart = dict(
        Counter(
            r["Zona"]
            for r in valid_rows
        )
    )
    total_pelanggaran = sum(
        float(r["TOTAL_PELANGGARAN"])
        for r in valid_rows
    )

    # ==========================================
    # Tabel Centroid
    # ==========================================

    matriks_tabel_bab4 = []
    for item in session.get("centroids_data", []):
        matriks_tabel_bab4.append({
            "nama_parameter": item["nama_parameter"],
            "nilai_per_cluster": {
                int(k): v
                for k, v in item["nilai_per_cluster"].items()
            }

        })

    # ==========================================
    # Interpretasi
    # ==========================================

    interpretasi = [
        f"Cluster {x['Cluster']} ({x['Zona']}) "
        f"menaungi {x['Jumlah_Data']} wilayah maritim."
        for x in summary

    ]

    return render_template(

        "result.html",
        best_k=session.get("best_k", 3),
        evaluations=session.get("evaluations", []),
        summary=summary,
        interpretasi=interpretasi,
        clustered_data=valid_rows,
        cluster_chart=cluster_chart,
        zona_chart=zona_chart,
        total_pelanggaran=total_pelanggaran,
        silhouette_score=session.get("final_silhouette", 0),
        dbi_score=session.get("final_dbi", 0),
        list_cluster_id=list_cluster_id,
        matriks_tabel_bab4=matriks_tabel_bab4,
        timestamp=time.time()
    )

@app.route("/update-cluster-label", methods=["POST"])
def update_cluster_label():
    if "login" not in session:
        return jsonify({
            "success": False,
            "message": "Silakan login terlebih dahulu."
        }), 401

    cluster_id = request.form.get("cluster_id")
    zona_baru = request.form.get("zona")

    # Validasi input
    if not cluster_id or not zona_baru:
        return jsonify({
            "success": False,
            "message": "Cluster atau zona tidak boleh kosong."
        }), 400

    try:
        cluster_id = int(cluster_id)

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE hasil_clustering
            SET zona = %s
            WHERE cluster = %s
        """, (zona_baru, cluster_id))

        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({
                "success": False,
                "message": "Cluster tidak ditemukan."
            }), 404

        conn.commit()

        cursor.close()
        conn.close()

        # Generate ulang peta dan file hasil
        regenerate_assets_from_db()

        return jsonify({
            "success": True,
            "message": "Label cluster berhasil diperbarui."
        })

    except Exception as e:
        try:
            conn.rollback()
        except:
            pass

        try:
            cursor.close()
            conn.close()
        except:
            pass

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500



@app.route("/download-result")
def download_result():
    if "login" not in session:
        return redirect(url_for("login"))
    regenerate_assets_from_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT MIN(tanggal) as start_date, MAX(tanggal) as end_date FROM pelanggaran_laut"
        )
        date_range = cursor.fetchone()
        # Ambil data mentah
        start = date_range.get("start_date")
        end = date_range.get("end_date")

        # Format tanggal agar terlihat profesional (contoh: 01/JANUARI/2025)
        def format_date(d):
            if not d:
                return "..."
            # Asumsi d adalah object date dari MySQL, jika string gunakan datetime.strptime
            if isinstance(d, str):
                d = datetime.strptime(d, "%Y-%m-%d")
            return d.strftime("%d/%B/%Y").upper()

        formatted_date_range = f"{format_date(start)} - {format_date(end)}"
        cursor.execute(
            "SELECT daerah, total_pelanggaran, zona, cluster FROM hasil_clustering ORDER BY cluster ASC, total_pelanggaran DESC"
        )
        rows = cursor.fetchall()
        cursor.execute(
            "SELECT cluster, COUNT(*) as jumlah FROM hasil_clustering GROUP BY cluster ORDER BY cluster ASC"
        )
        chart_data = cursor.fetchall()
    except Exception as e:
        flash(f"Terjadi kesalahan: {str(e)}", "danger")
        return redirect(url_for("show_result_page"))
    finally:
        cursor.close()
        conn.close()
    if not rows:
        flash("Data tidak ditemukan untuk diunduh.", "warning")
        return redirect(url_for("show_result_page"))
    # 4. Inisialisasi PDF
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    # --- Header PDF ---
    pdf.set_font("Arial", "B", 14)
    pdf.cell(
        0, 8, "BADAN KEAMANAN LAUT REPUBLIK INDONESIA (BAKAMLA RI)", ln=True, align="C"
    )
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "LAPORAN HASIL KLASTERISASI KEAMANAN LAUT", ln=True, align="C")
    pdf.set_font("Arial", "", 11)
    # Menggunakan variabel yang sudah diformat dengan benar
    pdf.cell(0, 8, formatted_date_range, ln=True, align="C")
    pdf.ln(5)
    # --- Sisa kode (Grafik & Tabel) tetap sama ---
    chart_path = os.path.join(app.config["RESULT_FOLDER"], "temp_chart.png")
    plt.figure(figsize=(6, 3))
    clusters = [f"C{r['cluster']}" for r in chart_data]
    counts = [r["jumlah"] for r in chart_data]
    plt.bar(clusters, counts, color="#0d6efd")
    plt.title("Distribusi Data per Cluster")
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()
    pdf.image(chart_path, x=20, w=170)
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(200, 200, 200)
    pdf.cell(70, 10, "Daerah Maritim", 1, 0, "C", True)
    pdf.cell(30, 10, "Total Kasus", 1, 0, "C", True)
    pdf.cell(50, 10, "Zona", 1, 0, "C", True)
    pdf.cell(30, 10, "Cluster", 1, 1, "C", True)
    pdf.set_font("Arial", "", 10)
    for r in rows:
        if pdf.get_y() > 270:
            pdf.add_page()
        pdf.cell(70, 10, str(r["daerah"]), 1)
        pdf.cell(30, 10, str(int(r["total_pelanggaran"])), 1)
        pdf.cell(50, 10, str(r["zona"]), 1)
        pdf.cell(30, 10, f"C{r['cluster']}", 1, 1)
    pdf_path = os.path.join(app.config["RESULT_FOLDER"], "Laporan_Klasterisasi.pdf")
    pdf.output(pdf_path)
    if os.path.exists(chart_path):
        os.remove(chart_path)
    return send_file(
        pdf_path, as_attachment=True, download_name="Laporan_Klasterisasi.pdf"
    )


@app.route("/about")
def about():
    if "login" not in session:
        return redirect(url_for("login"))
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
