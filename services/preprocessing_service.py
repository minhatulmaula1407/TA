import numpy as np

def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

def min_max_scaling(data):
    # Cek apakah data kosong atau bukan list
    if not data or len(data) == 0:
        return []

    # Konversi ke numpy array
    mat = np.array(data, dtype=float)

    # Menghitung min dan max per kolom (axis 0)
    minimum = np.min(mat, axis=0)
    maximum = np.max(mat, axis=0)

    # Menghitung selisih (range)
    selisih = maximum - minimum

    # Mencegah pembagian dengan nol:
    # Jika selisih adalah 0 (berarti semua nilai di kolom tersebut sama), 
    # maka hasil pembagian dibuat 1 agar tidak terjadi error NaN
    selisih[selisih == 0] = 1.0

   











































# import numpy as np

# def to_float(value):
#     try:
#         return float(value)
#     except (TypeError, ValueError):
#         return 0.0

# # ==================================================
# # ROBUST SCALING (Lebih stabil untuk data banyak nol)
# # ==================================================
# def robust_scaling(data):
#     if not data:
#         return data

#     # Ubah ke numpy array agar perhitungan jauh lebih cepat dan akurat
#     mat = np.array(data, dtype=float)

#     # Menggunakan Median dan IQR (Interquartile Range)
#     # Ini jauh lebih baik daripada Min-Max karena mengabaikan pencilan (outliers)
#     median = np.median(mat, axis=0)
#     q75, q25 = np.percentile(mat, [75, 25], axis=0)
#     iqr = q75 - q25

#     # Jika IQR = 0 (data terlalu seragam), gunakan deviasi standar sebagai pengganti
#     iqr[iqr == 0] = np.std(mat, axis=0)[iqr == 0]
#     # Jika masih 0, hindari pembagian dengan nol
#     iqr[iqr == 0] = 1.0

#     # Proses scaling: (x - median) / iqr
#     scaled_mat = (mat - median) / iqr
    
#     # Opsional: Kembalikan ke list agar sesuai dengan format lama Anda
#     return scaled_mat.tolist()

# # ==================================================
# # DEKORATOR FUNGSI (Dipanggil di app.py)
# # ==================================================
# def normalize_matrix(matrix):
#     """
#     Menggunakan Robust Scaling agar K-Means lebih tajam 
#     dalam menangani data pelanggaran yang banyak bernilai nol.
#     """
#     return robust_scaling(matrix)