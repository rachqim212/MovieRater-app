import streamlit as st
import menu
from database import koneksi

# Pengaturan halaman (harus paling atas)
st.set_page_config(page_title="MOVIERATER", page_icon="🎬", layout="wide")


# Menyiapkan data sesi (ingatan aplikasi saat pengguna login)
if "login" not in st.session_state:
    st.session_state["login"] = False
if "username" not in st.session_state:
    st.session_state["username"] = ""
if "nama" not in st.session_state:
    st.session_state["nama"] = ""
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None


if st.session_state["login"] == False:

    # Tampilan
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0a1128;
            color: #e8eefc;
        }
        h1, h2, h3, label, p {
            color: #e8eefc !important;
        }
        /* kartu form login */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #111c3a;
            border: 1px solid #2f4a8a;
            border-radius: 12px;
            padding: 1rem;
        }
        /* kotak isian */
        .stTextInput input {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #2f4a8a;
        }
        /* tombol: gradasi abu-abu ke biru */
        .stButton > button {
            background: linear-gradient(90deg, #6b7280, #2563eb);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
        }
        .stButton > button:hover {
            background: linear-gradient(90deg, #4b5563, #1d4ed8);
            color: white;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    
    kiri, kanan = st.columns([1.2, 1], gap="large")

    #kiri
    with kiri:
        st.title("🎬 MOVIERATER")
        st.subheader("Catat. Nilai. Ceritakan.")

        st.info("⭐ **Beri rating** untuk setiap film yang kamu tonton")
        st.info("📝 **Catat** film favorit lengkap dengan genre dan sutradara")
        st.info("🔒 **Data pribadi**, setiap akun hanya melihat film miliknya")

    #KANAN
    with kanan:
        with st.container(border=True):
            pilihan = st.radio("Pilih Aktivitas", ["Login", "Register"], horizontal=True)

            #L
            if pilihan == "Login":
                st.subheader("Login")
                username = st.text_input("👤 Username")
                password = st.text_input("🔒 Password", type="password")

                if st.button("Masuk"):
                    db = koneksi()
                    cursor = db.cursor()

                    # cari akun dengan username dan password yang cocok
                    sql = "SELECT id, nama FROM users WHERE username=%s AND password=%s"
                    cursor.execute(sql, (username, password))
                    hasil = cursor.fetchone()

                    cursor.close()
                    db.close()

                    if hasil:
                        # simpan data user
                        st.session_state["login"] = True
                        st.session_state["user_id"] = hasil[0]
                        st.session_state["nama"] = hasil[1]
                        st.session_state["username"] = username
                        st.rerun()
                    else:
                        st.error("Login gagal! Username atau password salah.")

            #R
            else:
                st.subheader("Register")
                nama = st.text_input("🙂 Nama")
                username = st.text_input("👤 Username Baru")
                password = st.text_input("🔒 Password Baru", type="password")

                if st.button("Daftar"):
                    if nama == "" or username == "" or password == "":
                        st.warning("Semua data harus diisi!")
                    else:
                        db = koneksi()
                        cursor = db.cursor()

                        # cek username sudah dipakai atau belum
                        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
                        sudah_ada = cursor.fetchone()

                        if sudah_ada:
                            st.error("Username sudah dipakai, coba yang lain.")
                        else:
                            # simpan akun
                            sql = "INSERT INTO users (nama, username, password) VALUES (%s, %s, %s)"
                            cursor.execute(sql, (nama, username, password))
                            db.commit()
                            st.success("Register berhasil! Silakan Login.")

                        cursor.close()
                        db.close()

    # Footer
    st.divider()
    st.caption("Okan")


else:
    menu.tampilkan_menu()