import hashlib
import hmac
import os

import streamlit as st

from database import koneksi
import menu


# =====================
# FUNGSI HASH PASSWORD
# =====================
def buat_hash(password):
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return salt.hex() + "$" + dk.hex()


def cek_hash(password, tersimpan):
    try:
        salt_hex, hash_hex = tersimpan.split("$")
        dk = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 100_000
        )
        return hmac.compare_digest(dk.hex(), hash_hex)
    except Exception:
        return False


# =====================
# MENGECEK STATUS LOGIN
# =====================
if "login" not in st.session_state:
    st.session_state["login"] = False
if "username" not in st.session_state:
    st.session_state["username"] = ""
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "nama" not in st.session_state:
    st.session_state["nama"] = ""

# =====================
# HALAMAN LOGIN
# =====================
if not st.session_state["login"]:

    st.title("🎓 Aplikasi Data Mahasiswa")

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    # ---------- LOGIN ----------
    if pilihan == "Login":

        st.subheader("Login Pengguna")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Masuk"):
            try:
                db = koneksi()
                cursor = db.cursor()

                sql = "SELECT id, nama, password FROM users WHERE username=%s"
                cursor.execute(sql, (username,))
                hasil = cursor.fetchone()

                cursor.close()
                db.close()

                if hasil and cek_hash(password, hasil[2]):
                    st.session_state["login"] = True
                    st.session_state["user_id"] = hasil[0]
                    st.session_state["nama"] = hasil[1]
                    st.session_state["username"] = username
                    st.rerun()
                else:
                    st.error("Login Gagal! Periksa username dan password.")

            except Exception as e:
                st.error("Terjadi kesalahan:")
                st.error(str(e))

    # ---------- REGISTER ----------
    elif pilihan == "Register":

        st.subheader("Pendaftaran Pengguna Baru")

        nama = st.text_input("Nama")
        username = st.text_input("Username Baru")
        password = st.text_input("Password Baru", type="password")

        if st.button("Daftar"):
            if nama.strip() and username.strip() and password:
                try:
                    db = koneksi()
                    cursor = db.cursor()

                    # cek username sudah dipakai atau belum
                    cursor.execute(
                        "SELECT id FROM users WHERE username=%s", (username,)
                    )

                    if cursor.fetchone():
                        st.warning("Username sudah dipakai, pilih yang lain.")
                    else:
                        sql = """
                        INSERT INTO users (nama, username, password)
                        VALUES (%s, %s, %s)
                        """
                        cursor.execute(sql, (nama, username, buat_hash(password)))
                        db.commit()
                        st.success("Register Berhasil! Silakan Login.")

                    cursor.close()
                    db.close()

                except Exception as e:
                    st.error("Register Gagal:")
                    st.error(str(e))
            else:
                st.warning("Semua data harus diisi!")

# =====================
# HALAMAN MENU
# =====================
else:
    menu.tampilkan_menu()