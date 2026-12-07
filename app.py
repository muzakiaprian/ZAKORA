import os
from functools import wraps

from flask import (
    Flask, render_template, abort,
    redirect, url_for, flash, session,
    request, jsonify
)

from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect

from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from forms import ProdukForm, KontakForm, LoginForm
from models import db, User

load_dotenv()

app = Flask(__name__)


# ==========================================
# KONFIGURASI
# ==========================================

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

# DATABASE SQLITE / POSTGRESQL
database_url = os.getenv("DATABASE_URL", "sqlite:///zakora.db")

# Penyesuaian URL PostgreSQL dari Render
if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql://",
        1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# SESSION SECURITY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
)

# AKTIVASI CSRF PROTECTION
csrf = CSRFProtect(app)

# DATABASE DAN JWT
db.init_app(app)
jwt = JWTManager(app)


# ==========================================
# DECORATOR AUTENTIKASI
# ==========================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))

        return f(*args, **kwargs)

    return decorated_function


def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):

            if "user_id" not in session:
                flash("Silakan login terlebih dahulu.", "warning")
                return redirect(url_for("login"))

            if session.get("role") != role:
                abort(403)

            return f(*args, **kwargs)

        return decorated_function

    return decorator


# ==========================================
# DATA PRODUK
# ==========================================

TERDAFTAR = ["zaki", "bondan"]

PRODUK = {
    1: {"id": 1, "nama": "Buku Catatan", "harga": 15000, "stok": 10},
    2: {"id": 2, "nama": "Pulpen Gel Hitam", "harga": 8000, "stok": 3},
    3: {"id": 3, "nama": "Tas Kuliah", "harga": 125000, "stok": 0},
    4: {"id": 4, "nama": "Flashdisk 32GB", "harga": 65000, "stok": 8}
}

PENJUALAN = [
    {"produk": "Buku Catatan", "jumlah": 5, "total": 75000},
    {"produk": "Pulpen Gel Hitam", "jumlah": 3, "total": 24000},
    {"produk": "Flashdisk 32GB", "jumlah": 2, "total": 130000}
]

PESAN_KONTAK = []


# ==========================================
# BERANDA
# ==========================================

@app.route("/")
def beranda():
    return render_template("index.html")


# ==========================================
# TENTANG
# ==========================================

@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


# ==========================================
# PRODUK
# ==========================================

@app.route("/produk")
def produk():
    daftar_produk = list(PRODUK.values())
    return render_template("produk.html", produk=daftar_produk)


# ==========================================
# KONTAK
# ==========================================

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


# ==========================================
# CEK USERNAME
# ==========================================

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


# ==========================================
# PROFIL USER
# ==========================================

@app.route("/user/<username>")
def profil_user(username):
    username = username.lower()

    if len(username) < 4:
        return "Username minimal 4 karakter", 400

    return render_template("user.html", username=username)


# ==========================================
# DETAIL PRODUK
# ==========================================

@app.route("/produk/<int:id>")
def detail_produk(id):
    p = PRODUK.get(id)

    if p is None:
        abort(404)

    return render_template("detail_produk.html", p=p)


# ==========================================
# REDIRECT
# ==========================================

@app.route("/home")
def home_lama():
    return redirect(url_for("beranda"))


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        if session.get("role") == "admin":
            return redirect(url_for("admin_dashboard"))

        return redirect(url_for("customer_dashboard"))

    form = LoginForm()

    if form.validate_on_submit():

        username = form.username.data.strip().lower()

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(form.password.data):

            session.clear()

            session["user_id"] = user.id
            session["username"] = user.username
            session["nama"] = user.nama
            session["role"] = user.role

            flash("Login berhasil. Selamat datang!", "success")

            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("customer_dashboard"))

        flash("Username atau password salah.", "danger")

    return render_template("login.html", form=form)


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash("Anda berhasil logout.", "success")

    return redirect(url_for("beranda"))


# ==========================================
# DASHBOARD CUSTOMER
# ==========================================

@app.route("/customer")
@role_required("customer")
def customer_dashboard():

    return render_template(
        "customer.html",
        nama=session.get("nama"),
        username=session.get("username")
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
@role_required("admin")
def admin_dashboard():

    total_produk = len(PRODUK)
    total_pengguna = User.query.count()

    total_penjualan = sum(
        item["total"] for item in PENJUALAN
    )

    total_item_terjual = sum(
        item["jumlah"] for item in PENJUALAN
    )

    admin = {
        "nama": session.get("nama"),
        "role": "Administrator"
    }

    return render_template(
        "admin/dashboard.html",
        admin=admin,
        total_produk=total_produk,
        total_pengguna=total_pengguna,
        total_penjualan=total_penjualan,
        total_item_terjual=total_item_terjual,
        penjualan=PENJUALAN
    )


# ==========================================
# ADMIN KELOLA PRODUK
# ==========================================

@app.route("/admin/produk", methods=["GET", "POST"])
@role_required("admin")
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


# ==========================================
# API LOGIN JWT
# ==========================================

@app.route("/api/login", methods=["POST"])
@csrf.exempt
def api_login():

    data = request.get_json(silent=True) or {}

    username = str(data.get("username", "")).strip().lower()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({
            "message": "Username dan password wajib diisi."
        }), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({
            "message": "Username atau password salah."
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role
        }
    )

    return jsonify({
        "message": "Login API berhasil.",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "nama": user.nama,
            "username": user.username,
            "role": user.role
        }
    }), 200


# ==========================================
# API PROFIL DENGAN JWT
# ==========================================

@app.route("/api/profile", methods=["GET"])
@jwt_required()
def api_profile():

    user_id = get_jwt_identity()

    user = db.session.get(User, int(user_id))

    if not user:
        return jsonify({
            "message": "Pengguna tidak ditemukan."
        }), 404

    claims = get_jwt()

    return jsonify({
        "message": "Token JWT valid.",
        "user": {
            "id": user.id,
            "nama": user.nama,
            "username": user.username,
            "role": claims.get("role")
        }
    }), 200


# ==========================================
# INISIALISASI DATABASE DAN AKUN DEMO
# ==========================================

@app.cli.command("init-db")
def init_db():

    db.create_all()

    akun_demo = [
        {
            "nama": "Administrator ZAKORA",
            "username": os.getenv("ADMIN_USERNAME", "admin"),
            "email": os.getenv("ADMIN_EMAIL", "admin@zakora.local"),
            "password": os.getenv("ADMIN_PASSWORD"),
            "role": "admin"
        },
        {
            "nama": "Customer ZAKORA",
            "username": os.getenv("CUSTOMER_USERNAME", "customer"),
            "email": os.getenv("CUSTOMER_EMAIL", "customer@zakora.local"),
            "password": os.getenv("CUSTOMER_PASSWORD"),
            "role": "customer"
        }
    ]

    for data in akun_demo:

        if not data["password"]:
            continue

        user = User.query.filter_by(
            username=data["username"]
        ).first()

        if not user:
            user = User(
                nama=data["nama"],
                username=data["username"],
                email=data["email"],
                role=data["role"]
            )

            user.set_password(data["password"])

            db.session.add(user)

    db.session.commit()

    print("Database ZAKORA berhasil diinisialisasi.")


# ==========================================
# ERROR HANDLER
# ==========================================

@app.errorhandler(403)
def akses_ditolak(e):
    return "403 - Anda tidak memiliki hak akses.", 403


@app.errorhandler(404)
def halaman_tidak_ditemukan(e):
    return render_template("404.html"), 404


# ==========================================
# MENJALANKAN APLIKASI
# ==========================================

if __name__ == "__main__":
    app.run(
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )