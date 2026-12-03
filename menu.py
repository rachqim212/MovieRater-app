import pandas as pd
import streamlit as st
from database import koneksi


def tampilkan_menu():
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
        [data-testid="stSidebar"] {
            background-color: #0d1633;
        }
        /* kotak isian */
        .stTextInput input, .stNumberInput input {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #2f4a8a;
        }
        /* tombol: gradasi abu-abu ke biru */
        .stButton > button, [data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(90deg, #6b7280, #2563eb);
            color: white;
            border: none;
            border-radius: 8px;
        }
        .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(90deg, #4b5563, #1d4ed8);
            color: white;
        }
        /* tombol menu yang sedang aktif: biru solid */
        [data-testid="stSidebar"] button[kind="primary"] {
            background: #2563eb;
            border: 2px solid #93c5fd;
            color: white;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # halaman
    if "halaman" not in st.session_state:
        st.session_state["halaman"] = "Beranda"

    st.sidebar.title("🎬 APLIKASI RATING FILM")
    st.sidebar.write("Login sebagai:", st.session_state["username"])

    # tombol menu di sb
    for nama_menu in ["Beranda", "Tambah Film", "Lihat Data"]:
        if st.session_state["halaman"] == nama_menu:
            tipe = "primary"      # menu aktif: berwarna merah
        else:
            tipe = "secondary"    # menu lain: biasa

        if st.sidebar.button(nama_menu, key="btn_" + nama_menu, type=tipe, use_container_width=True):
            st.session_state["halaman"] = nama_menu
            st.rerun()

    # tombol Logout
    st.sidebar.divider()
    if st.sidebar.button("Logout", key="btn_logout", use_container_width=True):
        st.session_state["login"] = False
        st.session_state["username"] = ""
        st.session_state["nama"] = ""
        st.session_state["user_id"] = None
        st.session_state["halaman"] = "Beranda"
        st.rerun()

    pilihan = st.session_state["halaman"]

    # BERANDA
    if pilihan == "Beranda":
        st.title("Halaman Beranda")
        st.success("Selamat Datang, " + st.session_state["nama"] + "!")

        with st.container(border=True):
            st.write(
                "Aplikasi ini digunakan untuk mencatat dan merating film yang sudah kamu tonton. "
                "Gunakan menu **Tambah Film** untuk menyimpan data, dan "
                "**Lihat Data** untuk menampilkannya."
            )
        
        st.subheader("Ini musik biar nggak sepi")
        st.audio("https://www.youtube.com/watch?v=MdKdaKysXPQ", autoplay=True, loop=True)

    # TAMBAH FILM
    elif pilihan == "Tambah Film":
        st.title("Tambah Film")

        with st.form("form_tambah_film", clear_on_submit=True):
            judul = st.text_input("Judul Film")
            genre = st.selectbox(
                "Genre",
                ["Aksi", "Drama", "Komedi", "Horor", "Romantis", "Sci-Fi", "Animasi"],
            )
            sutradara = st.text_input("Sutradara")
            tahun_rilis = st.number_input(
                "Tahun Rilis", min_value=1900, max_value=2100, value=2020, step=1
            )
            rating = st.number_input(
                "Rating (0 - 10)", min_value=0.0, max_value=10.0, value=7.0, step=0.1
            )

            simpan = st.form_submit_button("Simpan Film")

        if simpan:
            if judul.strip() == "":
                st.warning("Judul film harus diisi!")
            else:
                try:
                    db = koneksi()
                    cursor = db.cursor()
                    sql = """
                        INSERT INTO film
                        (user_id, judul, genre, sutradara, tahun_rilis, rating)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """
                    cursor.execute(
                        sql,
                        (
                            st.session_state["user_id"],
                            judul.strip(),
                            genre,
                            sutradara.strip(),
                            int(tahun_rilis),
                            float(rating),
                        ),
                    )
                    db.commit()
                    cursor.close()
                    db.close()
                    st.success("Film berhasil disimpan!")
                except Exception as e:
                    st.error("Gagal menyimpan film:")
                    st.write(e)

    # LIHAT DATA
    elif pilihan == "Lihat Data":
        st.title("Daftar Film Saya")

        try:
            db = koneksi()
            cursor = db.cursor()
            cursor.execute(
                """
                SELECT id, judul, genre, sutradara, tahun_rilis, rating
                FROM film
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (st.session_state["user_id"],),
            )
            baris = cursor.fetchall()
            kolom = [
                "ID", "Judul", "Genre", "Sutradara",
                "Tahun Rilis", "Rating"
            ]
            cursor.close()
            db.close()

            data = pd.DataFrame(baris, columns=kolom)
            if data.empty:
                st.info("Belum ada data film. Tambahkan lewat menu Tambah Film.")
            else:
                st.dataframe(data, use_container_width=True, hide_index=True)
                st.write("Jumlah Film:", len(data))
        except Exception as e:
            st.error("Gagal mengambil data film:")
            st.write(e)