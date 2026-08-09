from data.perairan_data import PERAIRAN
from services.distance_service import haversine
def get_nearest_perairan(lat, lon):
    min_dist = float("inf")
    nearest = {
        "No_Perairan": 0,
        "Nama_Perairan": "Tidak Diketahui",
        "Jarak_km": 0
    }
    for no, nama, lat_ref, lon_ref in PERAIRAN:
        dist = haversine(
            lat,
            lon,
            lat_ref,
            lon_ref
        )
        if dist < min_dist:
            min_dist = dist
            nearest = {
                "No_Perairan": no,
                "Nama_Perairan": nama,
                "Jarak_km": round(dist, 2)
            }
    return nearest