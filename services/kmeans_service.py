import random
import math

# Menetapkan seed di tingkat global agar inisialisasi centroid konsisten
random.seed(42)

# ==================================================
# 1. FUNGSI MATEMATIKA DASAR (MANUAL)
# ==================================================
def euclidean_distance(a, b):
    """Menghitung jarak Euclidean antara dua titik data."""
    total = 0
    for i in range(len(a)):
        total += (a[i] - b[i]) ** 2
    return math.sqrt(total)

def initialize_centroids(data, k):
    """Memilih k centroid awal secara acak dari dataset."""
    return random.sample(data, k)

# ==================================================
# 2. ALGORITMA CORE K-MEANS
# ==================================================
def assign_clusters(data, centroids):
    """Menetapkan setiap data ke centroid terdekat."""
    labels = []
    for point in data:
        distances = []
        for centroid in centroids:
            distance = euclidean_distance(point, centroid)
            distances.append(distance)        
        # Ambil indeks cluster dengan jarak minimum
        cluster_index = distances.index(min(distances))
        labels.append(cluster_index)
    return labels

def update_centroids(data, labels, k):
    """Menghitung ulang koordinat centroid berdasarkan rata-rata anggotanya."""
    centroids = []
    for cluster_id in range(k):
        cluster_points = [
            data[i]
            for i in range(len(data))
            if labels[i] == cluster_id
        ]
        # Penanganan jika ada cluster kosong (ambil poin acak)
        if len(cluster_points) == 0:
            centroids.append(data[random.randint(0, len(data) - 1)])
            continue
        centroid = []
        jumlah_fitur = len(data[0])
        for col in range(jumlah_fitur):
            rata = sum(point[col] for point in cluster_points) / len(cluster_points)
            centroid.append(rata)
        centroids.append(centroid)
    return centroids

def calculate_inertia(data, labels, centroids):
    """Menghitung WCSS (Within-Cluster Sum of Squares) atau Inertia."""
    total = 0
    for i in range(len(data)):
        centroid = centroids[labels[i]]
        distance = euclidean_distance(data[i], centroid)
        total += distance ** 2
    return total

def _single_kmeans(data, k, max_iter=300, tol=1e-4):
    """Satu kali jalaran K-Means (helper untuk kmeans_manual)."""
    centroids = initialize_centroids(data, k)
    labels = []
    for iteration in range(max_iter):
        labels = assign_clusters(data, centroids)
        new_centroids = update_centroids(data, labels, k)
        
        pergeseran_total = 0
        for c_idx in range(k):
            pergeseran_total += euclidean_distance(centroids[c_idx], new_centroids[c_idx])
        
        if pergeseran_total < tol:
            break
        centroids = new_centroids
    
    inertia = calculate_inertia(data, labels, centroids)
    return labels, centroids, inertia

def kmeans_manual(data, k, max_iter=300, tol=1e-4, n_init=10):
    """Menjalankan K-Means n_init kali dan memilih hasil dengan inertia terbaik."""
    best_inertia = float('inf')
    best_labels = None
    best_centroids = None
    
    # Jalankan beberapa kali untuk menghindari local minima buruk
    for _ in range(n_init):
        labels, centroids, inertia = _single_kmeans(data, k, max_iter, tol)
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels
            best_centroids = centroids
            
    return best_labels, best_centroids, best_inertia

# ==================================================
# 3. METRIK EVALUASI TAMBAHAN (MANUAL)
# ==================================================
def silhouette_score_manual(data, labels):
    """Menghitung Silhouette Score secara manual."""
    if len(set(labels)) <= 1:
        return 0
    scores = []
    for i in range(len(data)):
        current_cluster = labels[i]
        same_cluster_distances = []
        for j in range(len(data)):
            if i != j and labels[j] == current_cluster:
                distance = euclidean_distance(data[i], data[j])
                same_cluster_distances.append(distance)
        a = sum(same_cluster_distances) / len(same_cluster_distances) if same_cluster_distances else 0
        
        other_clusters = set(labels) - {current_cluster}
        b_values = []
        for cluster in other_clusters:
            cluster_distances = []
            for j in range(len(data)):
                if labels[j] == cluster:
                    distance = euclidean_distance(data[i], data[j])
                    cluster_distances.append(distance)
            if cluster_distances:
                rata_cluster = sum(cluster_distances) / len(cluster_distances)
                b_values.append(rata_cluster)
        b = min(b_values) if b_values else 0
        
        if max(a, b) == 0:
            s = 0
        else:
            s = (b - a) / max(a, b)
        scores.append(s)
    return sum(scores) / len(scores)

def davies_bouldin_index_manual(data, labels, centroids):
    """Menghitung Davies-Bouldin Index (DBI) secara manual."""
    k = len(centroids)
    cluster_scatters = []
    for cluster_id in range(k):
        cluster_points = [
            data[i]
            for i in range(len(data))
            if labels[i] == cluster_id
        ]
        if len(cluster_points) == 0:
            cluster_scatters.append(0)
            continue
        total_distance = sum(euclidean_distance(point, centroids[cluster_id]) for point in cluster_points)
        scatter = total_distance / len(cluster_points)
        cluster_scatters.append(scatter)
    dbi_total = 0
    for i in range(k):
        max_ratio = 0
        for j in range(k):
            if i == j:
                continue
            distance_centroid = euclidean_distance(centroids[i], centroids[j])
            if distance_centroid == 0:
                continue
            ratio = (cluster_scatters[i] + cluster_scatters[j]) / distance_centroid
            if ratio > max_ratio:
                max_ratio = ratio
        dbi_total += max_ratio
    return dbi_total / k

# ==================================================
# 4. SISTEM OTOMATIS METODE ELBOW
# ==================================================
def find_best_k_elbow(data, min_k=2, max_k=5):
    evaluations = []
    all_results = {}
    for k in range(min_k, max_k + 1):
        # Menggunakan n_init=10 agar hasil inertia stabil dan tidak acak
        labels, centroids, inertia = kmeans_manual(data, k, n_init=10)
        silhouette = silhouette_score_manual(data, labels)
        dbi = davies_bouldin_index_manual(data, labels, centroids)
        evaluations.append({
            "k": k,
            "inertia": round(inertia, 4),
            "silhouette": round(silhouette, 4),
            "dbi": round(dbi, 4)
            })
        all_results[k] = {
            "labels": labels,
            "centroids": centroids,
            "inertia": inertia,
            "silhouette": silhouette,
            "dbi": dbi
        }
        
    # ===============================
    # ELBOW (Distance to Line)
    # ===============================
    p1 = (evaluations[0]["k"], evaluations[0]["inertia"])
    p2 = (evaluations[-1]["k"], evaluations[-1]["inertia"])
    best_k = evaluations[0]["k"]
    max_distance = -1
    details = []
    for item in evaluations:
        x0 = item["k"]
        y0 = item["inertia"]
        numerator = abs(
            (p2[1]-p1[1])*x0 - (p2[0]-p1[0])*y0 + p2[0]*p1[1] - p2[1]*p1[0]
        )
        denominator = math.sqrt(
            (p2[1]-p1[1])**2 + (p2[0]-p1[0])**2
        )
        distance = numerator / denominator
        details.append({
            "k": x0,
            "distance": round(distance, 4)
        })
        if distance > max_distance:
            max_distance = distance
            best_k = x0
            
    return {
        "best_k": best_k,
        "labels": all_results[best_k]["labels"],
        "centroids": all_results[best_k]["centroids"],
        "inertia": all_results[best_k]["inertia"],
        "silhouette": all_results[best_k]["silhouette"],
        "dbi": all_results[best_k]["dbi"],
        "evaluations": evaluations,
        "elbow_details": details
}
