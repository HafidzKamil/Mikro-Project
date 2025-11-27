# Import library dan modul
import mysql.connector
from tkinter import *
from tkinter import ttk, messagebox, font
from mysql.connector import Error

# --- BAGIAN 1: FUNGSI UTAMA DATABASE (KONEKSI, CREATE DB/TABLE) ---

# Fungsi untuk membuat koneksi ke MySQL Server
def koneksi():
    conn = None 

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="db_kegiatan"
        )
        if conn.is_connected():
            return conn
        return None
    
    except Error as e:
        print(f"Gagal konek ke MySQL: {e.msg}")
        return None

# Fungsi untuk membuat database
def buat_database():
    conn_server = None

    try:
        conn_server = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
        )
        cur = conn_server.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS db_kegiatan")
        print("Database 'db_kegiatan' berhasil dibuat (atau sudah ada).")

    except Error as e:
        print(f"Gagal membuat database: {e.msg}")

    finally:
        conn_server.close()

# Fungsi untuk membuat tabel dalam database
def buat_tabel():
    conn = koneksi() 

    if conn is not None:

        try:
            cur = conn.cursor()
            sql = """
            CREATE TABLE IF NOT EXISTS kegiatan (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kegiatan TEXT,
                tanggal DATE,
                status BOOLEAN NOT NULL
            )"""
            cur.execute(sql)
            print("Tabel 'kegiatan' berhasil dibuat (atau sudah ada).")

        except Error as e:
            print(f"Gagal membuat tabel: {e.msg}")

        finally:
            conn.close()

    else:
        print("Pembuatan tabel dibatalkan karena koneksi ke database gagal.")

# --- BAGIAN 2: FUNGSI lOGIKA CRUD ---

# Inisialisasi fungsi/procedure tambah_kegiatan
def tambah_kegiatan():
    # Memvalidasi input tidak boleh kosong
    if  var_kegiatan.get() == "" or var_tanggal.get() == "":
        messagebox.showwarning("Peringatan", "Kolom Kegiatan dan tanggal wajib diisi!")
        return
    
    conn = koneksi()
    if conn is None:
        return
    
    try:
        cur = conn.cursor()
        sql = "INSERT INTO kegiatan (kegiatan, tanggal, status) VALUES (%s, %s, %s)"
        data = (var_kegiatan.get(), var_tanggal.get(), 0) # Kegiatan baru selalu memiliki status awal 0 (Belum Selesai)
        cur.execute(sql, data)
        conn.commit() # Menyimpan perubahan ke database

        tampilkan_kegiatan() # Refresh tampilan setelah menambah
        clear() # Kosongkan kolom input
        messagebox.showinfo("Sukses", "Kegiatan berhasil ditambahkan!")
    
    except Error as err:
        messagebox.showerror("Error", f"Gagal menambah kegiatan: {err.msg}")

    finally:
        conn.close()

# Inisialisasi fungsi/procedure tampilkan_kegiatan
def tampilkan_kegiatan():
    # Membersihkan Treeview dari data lama
    for i in tree.get_children():
        tree.delete(i)

    conn = koneksi()
    if conn is None:
        return
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM kegiatan")

        for row in cur.fetchall(): # mengembalikan semua baris data dari query SELECT * FROM kegiatan dalam bentuk list berisi tuple.
            task_id, task_kegiatan, task_tanggal, task_status_int = row # Baris ini mengambil semua elemen dari tuple row dan memecahnya (unpacking) ke dalam empat variabel terpisah secara berurutan.
            
            # Konversi status Boolean (0/1) menjadi string tampilan
            status_display = "✅ Selesai" if task_status_int == 1 else "⏳ Belum Selesai"
            
            # Menentukan tag berdasarkan status
            if task_status_int == 1:
                tag_to_apply = ('selesai_tag',)
            else:
                tag_to_apply = ()
            
            # Memasukkan data ke Treeview dan terapkan tag
            tree.insert("", END, values=(task_id, task_kegiatan, task_tanggal, status_display), tags=tag_to_apply)

    except Error as err:
        messagebox.showerror("Error", f"Error menampilkan kegiatan: {err.msg}")
        
    finally:
        conn.close()

# Inisialisasi fungsi/procedure ubah_kegiatan
def ubah_kegiatan():
    selected_item = tree.focus()

    if not selected_item:
        messagebox.showwarning("Peringatan", "Pilih kegiatan yang ingin diubah.")
        return
    
    # Mengambil data dari baris yang dipilih
    data = tree.item(selected_item)['values']
    kegiatan_id = data[0]

    # Menentukan status baru (Logika Toggle)
    current_status = data[3] # Status tampilan ada di indeks 3
    if current_status == "✅ Selesai":
        new_status = 0 # Mengubah dari Selesai menjadi Belum Selesai
    else:
        new_status = 1 # Mengubah dari Belum Selesai menjadi Selesai

    conn = koneksi()
    if conn is None:
        return
    
    try:
        cur = conn.cursor()
        sql = "UPDATE kegiatan SET status = %s WHERE id = %s"
        data = (new_status, kegiatan_id)
        cur.execute(sql, data)
        conn.commit()

        tampilkan_kegiatan()
        messagebox.showinfo("Sukses", "Status kegiatan berhasil diubah!")

    except Error as err:
        messagebox.showerror("Error", f"Gagal mengubah status: {err}")

    finally:
        conn.close()

# Inisialisasi fungsi/procedure hapus_kegiatan
def hapus_kegiatan():
    selected_item = tree.focus()

    if not selected_item:
        messagebox.showwarning("Peringatan", "Pilih kegiatan yang akan dihapus!")
        return
    
    konfirmasi = messagebox.askyesno("Konfirmasi Hapus", "Apakah Anda yakin ingin menghapus kegiatan ini?")

    if not konfirmasi:
        return
    
    data = tree.item(selected_item, 'values')
    kegiatan_id = data[0]

    conn = koneksi()
    if conn is None:
        return

    try:
        cur = conn.cursor()

        sql = "DELETE FROM kegiatan WHERE id = %s"
        data = (kegiatan_id,) 
        cur.execute(sql, data)
        conn.commit()

        tampilkan_kegiatan()
        clear()
        messagebox.showinfo("Sukses", "Data berhasil dihapus!")
    
    except Error as err:
        messagebox.showerror("Error", f"Gagal menghapus kegiatan: {err}")
    
    finally:
        conn.close()

# Inisialisasi fungsi/procedure clear
def clear():
    var_kegiatan.set("")
    var_tanggal.set("")


# --- BAGIAN 3: KONFIGURASI GUI DAN TAMPILAN ---

# Inisialisasi Root Window
root = Tk() # Baris ini membuat window utama, Tk() adalah kelas dari tkinter
root.title("Aplikasi Daftar Kegiatan")
root.geometry("600x450") # Lebar x tinggi
root.resizable(False, False) # Nonaktifkan resize window

# Mendefinisikan Variabel Global Tkinter
var_kegiatan = StringVar()
var_tanggal = StringVar()

# Mendefinisikan Style untuk Coretan Teks (Strike-through)
style = ttk.Style()

# Mengambil nama font default Treeview untuk diwarisi
default_font_name = style.lookup("Treeview", 'font')
default_font_obj = font.nametofont(default_font_name)

# Membuat objek font baru dengan properti overstrike
strike_font = font.Font(family=default_font_obj.actual('family'),
                        size=default_font_obj.actual('size'),
                        weight=default_font_obj.actual('weight'),
                        overstrike=1)

# Frame Input (Menggunakan Grid Layout)
input_frame = Frame(root)
input_frame.pack(pady=10)

# Input dan field kegiatan (Row 0)
Label(input_frame, text="Kegiatan Baru:").grid(row=0, column=0, sticky=W, padx=5, pady=2)
entry_kegiatan = Entry(input_frame, textvariable=var_kegiatan, width=40)
entry_kegiatan.grid(row=0, column=1, padx=5, pady=2)

# Input dan field Tanggal (Row 1)
Label(input_frame, text ="Tanggal (YYYY-MM-DD):").grid(row=1, column=0, sticky=W, padx=5, pady=2)
entry_tanggal = Entry(input_frame, textvariable=var_tanggal, width=40)
entry_tanggal.grid(row=1, column=1, padx=5, pady=2)

# Frame Tombol Aksi
action_frame = Frame(root)
action_frame.pack(pady=10)

# Tombol-tombol fungsi CRUD
Button(action_frame, text="Tambah Kegiatan", command=tambah_kegiatan, bg='green', fg='white').pack(side=LEFT, padx=5)
Button(action_frame, text="Tandai Selesai / Belum", command=ubah_kegiatan, bg='blue', fg='white').pack(side=LEFT, padx=5)
Button(action_frame, text="Hapus Kegiatan", command=hapus_kegiatan, bg='red', fg='white').pack(side=LEFT, padx=5)

# --- Treeview (Tampilan Daftar Kegiatan) ---

# Inisialisasi Treeview dengan 4 kolom data (ID disembunyikan)
tree = ttk.Treeview(root, columns=("id_kegiatan", "kolom_kegiatan", "kolom_tanggal", "kolom_status"), show='headings', height=15)

# Konfigurasi Kolom ID (Sembunyikan)
tree.column("id_kegiatan", width=0, stretch=NO) # width=0 dan stretch=NO menyembunyikan kolom
tree.heading("id_kegiatan", text="")

# Konfigurasi Kolom Kegiatan (Visible)
tree.column("kolom_kegiatan", width=300, anchor=W)
tree.heading("kolom_kegiatan", text="Kegiatan")

# Konfigurasi Kolom Tanggal (Visible)
tree.column("kolom_tanggal", width=100, anchor=W)
tree.heading("kolom_tanggal", text="Tanggal")

# Konfigurasi Kolom Status (Visible)
tree.column("kolom_status", width=100, anchor=CENTER)
tree.heading("kolom_status", text="Status")

tree.pack(padx=10)

# Hubungkan tag 'selesai_tag' dengan font yang dicoret ('strike_font')
tree.tag_configure('selesai_tag', font=strike_font.name, foreground='gray')

# --- BAGIAN 4: INISIASI APLIKASI DAN MAIN LOOP ---

# Jalankan inisialisasi database dan tabel
buat_database()
buat_tabel()

# Tampilkan data awal
tampilkan_kegiatan()

# Jalankan aplikasi GUI
root.mainloop()