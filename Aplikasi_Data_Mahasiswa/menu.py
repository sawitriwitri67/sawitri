import pandas as pd
import streamlit as st

from database import koneksi

PRODI = [
    "Teknik Informatika",
    "Sistem Informasi",
    "Manajemen",
    "Akuntansi",
    "Teknik Sipil",
    "Lainnya",
]

CSS = """
<style>
.hero {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: white; padding: 1.6rem 1.8rem; border-radius: 16px; margin-bottom: 1.2rem;
}
.hero h2 {margin: 0; color: white;}
.hero p {margin: .3rem 0 0 0; opacity: .9;}
div[data-testid="stMetric"] {
    background: #f5f3ff; border: 1px solid #e0e7ff;
    padding: 1rem; border-radius: 14px;
}
</style>
"""


def ambil_data():
    """SELECT data mahasiswa milik user yang sedang login."""
    db = koneksi()
    cursor = db.cursor()
    cursor.execute(
        "SELECT nim, nama, jenis_kelamin, program_studi, semester, email, created_at "
        "FROM mahasiswa WHERE user_id=%s ORDER BY id DESC",
        (st.session_state["user_id"],),
    )
    baris = cursor.fetchall()
    kolom = ["NIM", "Nama", "Jenis Kelamin", "Program Studi", "Semester", "Email", "Dibuat"]
    cursor.close()
    db.close()
    return pd.DataFrame(baris, columns=kolom)


def tampilkan_menu():
    st.markdown(CSS, unsafe_allow_html=True)

    st.sidebar.title("🎓 Data Mahasiswa")
    st.sidebar.caption("Masuk sebagai: " + st.session_state["username"])

    pilihan = st.sidebar.radio(
        "Pilih Menu",
        ["Beranda", "Tambah Data", "Lihat Data", "Logout"],
    )

    # ===== BERANDA =====
    if pilihan == "Beranda":
        nama = st.session_state["nama"] or st.session_state["username"]
        st.markdown(
            f"""<div class="hero">
                <h2>Halo, {nama} 👋</h2>
                <p>Selamat datang di Aplikasi Data Mahasiswa. Tambahkan data lewat
                menu <b>Tambah Data</b> dan lihat hasilnya di <b>Lihat Data</b>.</p>
            </div>""",
            unsafe_allow_html=True,
        )
        try:
            df = ambil_data()
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Mahasiswa", len(df))
            c2.metric("Jumlah Prodi", df["Program Studi"].nunique() if len(df) else 0)
            c3.metric(
                "Data Terakhir", df["Nama"].iloc[0] if len(df) else "-"
            )
        except Exception as e:
            st.error("Gagal mengambil data:")
            st.write(e)

    # ===== TAMBAH DATA =====
    elif pilihan == "Tambah Data":
        st.title("➕ Tambah Data Mahasiswa")

        with st.form("form_tambah_mahasiswa", clear_on_submit=True):
            k1, k2 = st.columns(2)
            nim = k1.text_input("NIM")
            nama = k2.text_input("Nama Lengkap")
            jenis_kelamin = k1.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"])
            prodi = k2.selectbox("Program Studi", PRODI)
            semester = k1.number_input("Semester", min_value=1, max_value=14, value=1, step=1)
            email = k2.text_input("Email")
            simpan = st.form_submit_button("💾 Simpan Data", use_container_width=True)

        if simpan:
            if nim.strip() == "" or nama.strip() == "":
                st.warning("NIM dan Nama harus diisi!")
            elif email.strip() and "@" not in email:
                st.warning("Format email tidak valid!")
            else:
                try:
                    db = koneksi()
                    cursor = db.cursor()
                    cursor.execute(
                        "SELECT id FROM mahasiswa WHERE user_id=%s AND nim=%s",
                        (st.session_state["user_id"], nim.strip()),
                    )
                    if cursor.fetchone():
                        st.warning("NIM tersebut sudah tersimpan.")
                    else:
                        sql = """
                        INSERT INTO mahasiswa
                            (user_id, nim, nama, jenis_kelamin, program_studi, semester, email)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """
                        cursor.execute(
                            sql,
                            (
                                st.session_state["user_id"],
                                nim.strip(),
                                nama.strip(),
                                jenis_kelamin,
                                prodi,
                                int(semester),
                                email.strip(),
                            ),
                        )
                        db.commit()
                        st.success("Data mahasiswa berhasil disimpan!")
                    cursor.close()
                    db.close()
                except Exception as e:
                    st.error("Gagal menyimpan data:")
                    st.write(e)

    # ===== LIHAT DATA =====
    elif pilihan == "Lihat Data":
        st.title("📋 Data Mahasiswa")
        try:
            df = ambil_data()
            cari = st.text_input("🔎 Cari berdasarkan NIM atau nama")
            if cari.strip():
                mask = df["NIM"].str.contains(cari, case=False, na=False) | df[
                    "Nama"
                ].str.contains(cari, case=False, na=False)
                df = df[mask]
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.write("Jumlah Data:", len(df))
        except Exception as e:
            st.error("Gagal mengambil data mahasiswa:")
            st.write(e)

    # ===== LOGOUT =====
    elif pilihan == "Logout":
        st.session_state["login"] = False
        st.session_state["username"] = ""
        st.session_state["user_id"] = None
        st.session_state["nama"] = ""
        st.rerun()