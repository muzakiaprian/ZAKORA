from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SelectField,
    IntegerField,
    TextAreaField,
    PasswordField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Email,
    Length,
    NumberRange
)


# FORM TAMBAH PRODUK
class ProdukForm(FlaskForm):

    nama = StringField("Nama Produk", validators=[
        DataRequired(message="Nama produk wajib diisi."),
        Length(min=3, max=50, message="Nama harus 3-50 karakter.")
    ])

    kategori = SelectField("Kategori", choices=[
        ("buku", "Buku"),
        ("alat_tulis", "Alat Tulis"),
        ("tas", "Tas & Aksesori"),
        ("elektronik", "Elektronik")
    ], validators=[
        DataRequired(message="Kategori wajib dipilih.")
    ])

    harga = IntegerField("Harga", validators=[
        InputRequired(message="Harga wajib diisi."),
        NumberRange(min=1, message="Harga harus lebih dari 0.")
    ])

    stok = IntegerField("Stok", validators=[
        InputRequired(message="Stok wajib diisi."),
        NumberRange(min=0, message="Stok tidak boleh negatif.")
    ])

    deskripsi = TextAreaField("Deskripsi", validators=[
        DataRequired(message="Deskripsi wajib diisi."),
        Length(min=5, max=500, message="Deskripsi harus 5-500 karakter.")
    ])

    submit = SubmitField("Simpan Produk")


# FORM KONTAK
class KontakForm(FlaskForm):

    nama = StringField("Nama", validators=[
        DataRequired(message="Nama wajib diisi."),
        Length(min=3, max=50, message="Nama harus 3-50 karakter.")
    ])

    email = StringField("Email", validators=[
        DataRequired(message="Email wajib diisi."),
        Email(message="Format email tidak valid.")
    ])

    pesan = TextAreaField("Pesan", validators=[
        DataRequired(message="Pesan wajib diisi."),
        Length(min=10, max=500, message="Pesan harus 10-500 karakter.")
    ])

    submit = SubmitField("Kirim Pesan")


# FORM LOGIN
class LoginForm(FlaskForm):

    username = StringField("Username", validators=[
        DataRequired(message="Username wajib diisi."),
        Length(min=4, max=50, message="Username harus 4-50 karakter.")
    ])

    password = PasswordField("Password", validators=[
        DataRequired(message="Password wajib diisi.")
    ])

    submit = SubmitField("Login")