import pandas as pd

from services.preprocessing_service import (
    validasi_data
)

# ==================================================
# PROCESS EXCEL
# ==================================================

def process_excel(path):

    # ==============================================
    # BACA EXCEL
    # ==============================================

    df = pd.read_excel(path)

    # ==============================================
    # NORMALISASI KOLOM
    # ==============================================

    df.columns = (

        df.columns
        .astype(str)
        .str.replace("\n", " ", regex=False)
        .str.strip()

    )

    # ==============================================
    # UBAH KE DICTIONARY
    # ==============================================

    data = df.to_dict(
        orient="records"
    )

    # ==============================================
    # VALIDASI DATA
    # ==============================================

    valid, invalid = validasi_data(
        data
    )

    # ==============================================
    # TAMBAH NO PERAIRAN
    # ==============================================

    nomor_perairan = {}

    counter = 1

    for row in valid:

        nama = str(

            row.get(
                "Daerah",
                "Tidak Diketahui"
            )

        )

        if nama not in nomor_perairan:

            nomor_perairan[nama] = counter

            counter += 1

        row["No_Perairan"] = (
            nomor_perairan[nama]
        )

    # ==============================================
    # ENCODE JENIS PELANGGARAN
    # ==============================================

    mapping_jenis = {}

    counter_jenis = 1

    for row in valid:

        jenis = str(

            row.get(
                "Jenis Pelanggaran",
                "Unknown"
            )

        )

        if jenis not in mapping_jenis:

            mapping_jenis[jenis] = counter_jenis

            counter_jenis += 1

        row["Jenis_Code"] = (
            mapping_jenis[jenis]
        )

    # ==============================================
    # HEADER
    # ==============================================

    headers = list(df.columns)

    return headers, valid, invalid