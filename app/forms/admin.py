from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, IntegerField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Optional, Email

class FacilityForm(FlaskForm):
    name = StringField('Nama Fasilitas', validators=[DataRequired(message='Nama fasilitas wajib diisi')])
    category = SelectField('Kategori', choices=[
        ('laboratory', 'Laboratorium'),
        ('classroom', 'Ruang Kelas'),
        ('library', 'Perpustakaan'),
        ('sports', 'Olahraga'),
        ('other', 'Lainnya')
    ])
    capacity = IntegerField('Kapasitas', validators=[Optional()])
    description = TextAreaField('Deskripsi')
    image = FileField('Gambar', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Hanya gambar yang diperbolehkan!')])
    submit = SubmitField('Simpan')

class TeacherForm(FlaskForm):
    name = StringField('Nama Lengkap', validators=[DataRequired(message='Nama wajib diisi')])
    role = StringField('Jabatan/Mata Pelajaran')
    competency = StringField('Kompetensi')
    bio = TextAreaField('Bio Singkat')
    email = StringField('Email', validators=[Optional(), Email(message='Format email salah')])
    phone = StringField('No Telepon')
    photo = FileField('Foto Profil', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Hanya gambar yang diperbolehkan!')])
    submit = SubmitField('Simpan')

class StudentForm(FlaskForm):
    name = StringField('Nama Siswa', validators=[DataRequired(message='Nama siswa wajib diisi')])
    nisn = StringField('NISN')
    class_name = StringField('Kelas')
    year = IntegerField('Angkatan/Tahun')
    status = SelectField('Status', choices=[
        ('active', 'Aktif'),
        ('alumni', 'Alumni'),
        ('transferred', 'Pindah'),
        ('dropped', 'Keluar')
    ], default='active')
    submit = SubmitField('Simpan')

class DocumentationForm(FlaskForm):
    title = StringField('Judul', validators=[DataRequired(message='Judul wajib diisi')])
    description = TextAreaField('Deskripsi')
    category = SelectField('Kategori', choices=[
        ('photo', 'Foto'),
        ('report', 'Laporan'),
        ('certificate', 'Sertifikat'),
        ('timeline', 'Timeline')
    ])
    year = IntegerField('Tahun', validators=[Optional()])
    file = FileField('File Dokumentasi', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'pdf', 'doc', 'docx'], 'Format file tidak didukung!')])
    submit = SubmitField('Upload')

class OrganizationMemberForm(FlaskForm):
    name = StringField('Nama Lengkap', validators=[DataRequired(message='Nama wajib diisi')])
    position = StringField('Jabatan', validators=[DataRequired(message='Jabatan wajib diisi')])
    parent_id = SelectField('Atasan (Parent)', coerce=int, validators=[Optional()])
    level = IntegerField('Level Hierarki', default=1)
    order = IntegerField('Urutan', default=0)
    photo = FileField('Foto Profil', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Hanya gambar yang diperbolehkan!')])
    submit = SubmitField('Simpan')
