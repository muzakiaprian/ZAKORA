import os

from flask import (
    Flask, render_template, abort,
    redirect, url_for, flash
)

from forms import ProdukForm, KontakForm

app = Flask(__name__)

# KONFIGURASI
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "zakora-development-key-2026"
)

# Username yang sudah terdaftar
TERDAFTAR = ["zaki", "bondan"]

# DATA PRODUK
PRODUK = {
    1: {"id": 1, "nama": "Buku Catatan", "harga": 15000, "stok": 10},
    2: {"id": 2, "nama": "Pulpen Gel Hitam", "harga": 8000, "stok": 3},
    3: {"id": 3, "nama": "Tas Kuliah", "harga": 125000, "stok": 0},
    4: {"id": 4, "nama": "Flashdisk 32GB", "harga": 65000, "stok": 8}
}

# DATA ADMIN
ADMIN = {
    "nama": "ZAKORA Admin",
    "role": "Administrator"
}

# DATA PENGGUNA
PENGGUNA = [
    {"nama": "Zaki", "username": "zaki"},
    {"nama": "Bondan", "username": "bondan"}
]

# DATA PENJUALAN
PENJUALAN = [
    {"produk": "Buku Catatan", "jumlah": 5, "total": 75000},
    {"produk": "Pulpen Gel Hitam", "jumlah": 3, "total": 24000},
    {"produk": "Flashdisk 32GB", "jumlah": 2, "total": 130000}
]

# DATA PESAN KONTAK
PESAN_KONTAK = []


# BERANDA
@app.route("/")
def beranda():
    return render_template("index.html")


# TENTANG
@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


# PRODUK
@app.route("/produk")
def produk():
    daftar_produk = list(PRODUK.values())
    return render_template("produk.html", produk=daftar_produk)


# KONTAK
@app.route("/kontak", methods=["GET", "POST"])
def kontak():
    form = KontakForm()

    if form.validate_on_submit():
        PESAN_KONTAK.append({
            "nama": form.nama.data,
            "email": form.email.data,
            "pesan": form.pesan.data
        })

        flash("Pesan berhasil dikirim!", "success")
        return redirect(url_for("kontak"))

    return render_template("kontak.html", form=form)


# CEK USERNAME
@app.route("/cek/<username>")
def cek_username(username):
    u = username.lower()
    valid = len(u) >= 4
    tersedia = valid and u not in TERDAFTAR

    status = 200 if valid else 400

    return render_template(
        "cek.html",
        username=u,
        valid=valid,
        tersedia=tersedia
    ), status


# PROFIL USER
@app.route("/user/<username>")
def profil_user(username):
    username = username.lower()

    if len(username) < 4:
        return "Username minimal 4 karakter", 400

    return render_template("user.html", username=username)


# DETAIL PRODUK
@app.route("/produk/<int:id>")
def detail_produk(id):
    p = PRODUK.get(id)

    if p is None:
        abort(404)

    return render_template("detail_produk.html", p=p)


# REDIRECT
@app.route("/home")
def home_lama():
    return redirect(url_for("beranda"))


# ADMIN DASHBOARD
@app.route("/admin")
def admin_dashboard():
    total_produk = len(PRODUK)
    total_pengguna = len(PENGGUNA)
    total_penjualan = sum(item["total"] for item in PENJUALAN)
    total_item_terjual = sum(item["jumlah"] for item in PENJUALAN)

    return render_template(
        "admin/dashboard.html",
        admin=ADMIN,
        total_produk=total_produk,
        total_pengguna=total_pengguna,
        total_penjualan=total_penjualan,
        total_item_terjual=total_item_terjual,
        penjualan=PENJUALAN
    )


# ADMIN PRODUK
@app.route("/admin/produk", methods=["GET", "POST"])
def admin_produk():
    form = ProdukForm()

    if form.validate_on_submit():
        id_baru = max(PRODUK.keys(), default=0) + 1

        PRODUK[id_baru] = {
            "id": id_baru,
            "nama": form.nama.data.strip(),
            "kategori": form.kategori.data,
            "harga": form.harga.data,
            "stok": form.stok.data,
            "deskripsi": form.deskripsi.data.strip()
        }

        flash("Produk berhasil ditambahkan!", "success")
        return redirect(url_for("admin_produk"))

    daftar_produk = list(PRODUK.values())

    return render_template(
        "admin/produk.html",
        produk=daftar_produk,
        form=form
    )


# CUSTOM ERROR 404
@app.errorhandler(404)
def halaman_tidak_ditemukan(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)