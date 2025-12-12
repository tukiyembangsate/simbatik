from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_file, make_response, jsonify
from flask_login import login_required, current_user
from app.models.program import Program
from app.models.facility import Facility
from app.models.teacher import Teacher
from app.models.student import Student
from app.models.documentation import Documentation
# ANBK is now handled by separate blueprint at app/routes/anbk/
from app.utils.decorators import admin_required
from app.utils.helpers import save_upload_file, delete_file
from app.utils.data_utils import export_to_excel, export_to_csv, export_to_json, parse_import_file
from app.forms.admin import FacilityForm, TeacherForm, StudentForm, DocumentationForm
from app import db
import os

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard"""
    facilities_count = Facility.query.count()
    students_count = Student.query.count()
    teachers_count = Teacher.query.count()
    docs_count = Documentation.query.count()
    
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    recent_docs = Documentation.query.order_by(Documentation.upload_date.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         facilities_count=facilities_count,
                         students_count=students_count,
                         teachers_count=teachers_count,
                         docs_count=docs_count,
                         recent_students=recent_students,
                         recent_docs=recent_docs)

@admin_bp.route('/chart-data')
@login_required
def chart_data():
    """API for dashboard charts"""
    # Student Status Distribution
    active_students = Student.query.filter(Student.status.ilike('active')).count()
    inactive_students = Student.query.filter(~Student.status.ilike('active')).count()
    
    # Facility by Category
    lab_count = Facility.query.filter_by(category='laboratorium').count()
    class_count = Facility.query.filter_by(category='kelas').count()
    office_count = Facility.query.filter_by(category='kantor').count()
    other_facility = Facility.query.filter(~Facility.category.in_(['laboratorium', 'kelas', 'kantor'])).count()
    
    # Teacher Roles/Competency
    # Group by competency for variety
    from sqlalchemy import func
    competency_stats = db.session.query(Teacher.competency, func.count(Teacher.id)).group_by(Teacher.competency).all()
    comp_labels = [c[0] for c in competency_stats if c[0]]
    comp_data = [c[1] for c in competency_stats if c[0]]
    
    return jsonify({
        'students': {
            'labels': ['Aktif', 'Non-Aktif/Alumni'],
            'data': [active_students, inactive_students],
            'colors': ['#10B981', '#6B7280']
        },
        'facilities': {
            'labels': ['Laboratorium', 'Ruang Klas', 'Kantor', 'Lainnya'],
            'data': [lab_count, class_count, office_count, other_facility],
            'colors': ['#3B82F6', '#F59E0B', '#8B5CF6', '#9CA3AF']
        },
        'teachers': {
            'labels': comp_labels,
            'data': comp_data
        }
    })

# Program Management
@admin_bp.route('/program', methods=['GET', 'POST'])
@login_required
def program_manage():
    """Manage program information"""
    program = Program.query.first()
    
    if request.method == 'POST':
        if not program:
            program = Program()
        
        program.name = request.form.get('name')
        program.tagline = request.form.get('tagline')
        program.background = request.form.get('background')
        program.objectives = request.form.get('objectives')
        program.description = request.form.get('description')
        
        # Handle hero image upload
        if 'hero_image' in request.files:
            file = request.files['hero_image']
            if file and file.filename:
                upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
                filename = save_upload_file(file, upload_folder, resize=(1920, 1080))
                if filename:
                    # Delete old image
                    if program.hero_image:
                        delete_file(program.hero_image, upload_folder)
                    program.hero_image = filename
        
        if not program.id:
            db.session.add(program)
        db.session.commit()
        
        flash('Informasi program berhasil disimpan.', 'success')
        return redirect(url_for('admin.program_manage'))
    
    return render_template('admin/program_manage.html', program=program)

# Facilities Management
@admin_bp.route('/facilities')
@login_required
def facilities_manage():
    """Manage facilities"""
    facilities = Facility.query.all()
    form = FacilityForm()
    return render_template('admin/facilities_manage.html', facilities=facilities, form=form)

@admin_bp.route('/facilities/add', methods=['POST'])
@login_required
def facilities_add():
    """Add new facility"""
    form = FacilityForm()
    if form.validate_on_submit():
        facility = Facility(
            name=form.name.data,
            description=form.description.data,
            capacity=form.capacity.data,
            category=form.category.data
        )
        
        # Handle image upload
        if form.image.data:
            file = form.image.data
            upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
            filename = save_upload_file(file, upload_folder, resize=(800, 600))
            if filename:
                facility.image_url = filename
        
        db.session.add(facility)
        db.session.commit()
        
        flash('Fasilitas berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.facilities_manage'))
    
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'error')
            
    return redirect(url_for('admin.facilities_manage'))

@admin_bp.route('/facilities/edit/<int:id>', methods=['POST'])
@login_required
def facilities_edit(id):
    """Edit facility"""
    facility = Facility.query.get_or_404(id)
    form = FacilityForm()
    
    # We don't validate_on_submit() strictly here because the form might be partial or manually submitted via modal
    # But for cleaner refactor, we should use validate_on_submit() if csrf is present.
    # Note: 'image' field is optional in edit, but FileField usually implies required if not Optional(). 
    # FacilityForm image has FileAllowed validators but NOT DataRequired. So it returns Empty?
    
    if form.validate_on_submit():
        facility.name = form.name.data
        facility.description = form.description.data
        facility.capacity = form.capacity.data
        facility.category = form.category.data
        
        # Handle image upload
        if form.image.data:
            file = form.image.data
            upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
            filename = save_upload_file(file, upload_folder, resize=(800, 600))
            if filename:
                # Delete old image
                if facility.image_url:
                    delete_file(facility.image_url, upload_folder)
                facility.image_url = filename
        
        db.session.commit()
        flash('Fasilitas berhasil diperbarui.', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}", 'error')
                
    return redirect(url_for('admin.facilities_manage'))

@admin_bp.route('/facilities/delete/<int:id>', methods=['POST'])
@login_required
def facilities_delete(id):
    """Delete facility"""
    facility = Facility.query.get_or_404(id)
    
    # Delete image
    if facility.image_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        delete_file(facility.image_url, upload_folder)
    
    db.session.delete(facility)
    db.session.commit()
    
    flash('Fasilitas berhasil dihapus.', 'success')
    return redirect(url_for('admin.facilities_manage'))

@admin_bp.route('/facilities/toggle/<int:id>', methods=['POST'])
@login_required
def facilities_toggle(id):
    item = Facility.query.get_or_404(id)
    item.is_published = not item.is_published
    db.session.commit()
    return jsonify({'status': 'success', 'new_state': item.is_published})

# Students Management
@admin_bp.route('/students')
@login_required
def students_manage():
    """Manage students"""
    students = Student.query.order_by(Student.year.desc(), Student.class_name).all()
    form = StudentForm()
    return render_template('admin/students_manage.html', students=students, form=form)

@admin_bp.route('/students/add', methods=['POST'])
@login_required
def students_add():
    """Add new student"""
    form = StudentForm()
    if form.validate_on_submit():
        student = Student(
            name=form.name.data,
            class_name=form.class_name.data,
            year=form.year.data,
            nisn=form.nisn.data,
            status=form.status.data
        )
        
        db.session.add(student)
        db.session.commit()
        
        flash('Data siswa berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.students_manage'))
        
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'error')
            
    return redirect(url_for('admin.students_manage'))

@admin_bp.route('/students/edit/<int:id>', methods=['POST'])
@login_required
def students_edit(id):
    """Edit student"""
    student = Student.query.get_or_404(id)
    form = StudentForm()
    
    if form.validate_on_submit():
        student.name = form.name.data
        student.class_name = form.class_name.data
        student.year = form.year.data
        student.nisn = form.nisn.data
        student.status = form.status.data
        
        db.session.commit()
        flash('Data siswa berhasil diperbarui.', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}", 'error')
                
    return redirect(url_for('admin.students_manage'))

@admin_bp.route('/students/delete/<int:id>', methods=['POST'])
@login_required
def students_delete(id):
    """Delete student"""
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    
    flash('Data siswa berhasil dihapus.', 'success')
    return redirect(url_for('admin.students_manage'))

@admin_bp.route('/students/export', methods=['POST'])
@login_required
def students_export():
    format = request.form.get('format', 'excel')
    students = Student.query.all()
    # Define columns to export (exclude internal IDs usually, include readable ones)
    columns = ['name', 'class_name', 'year', 'nisn', 'status']
    
    if format == 'excel':
        output = export_to_excel(students, columns)
        return send_file(output, download_name='students.xlsx', as_attachment=True)
    elif format == 'csv':
        output = export_to_csv(students, columns)
        return send_file(output, download_name='students.csv', as_attachment=True, mimetype='text/csv')
    elif format == 'json':
        output = export_to_json(students)
        response = make_response(output)
        response.headers['Content-Disposition'] = 'attachment; filename=students.json'
        # response.mimetype = 'application/json' # Flask default make_response from string is text/html usually, enforce json
        response.headers['Content-Type'] = 'application/json'
        return response
    
    flash('Format tidak didukung', 'error')
    return redirect(url_for('admin.students_manage'))

@admin_bp.route('/students/import', methods=['POST'])
@login_required
def students_import():
    file = request.files.get('file')
    if not file:
        flash('Tidak ada file yang diunggah', 'error')
        return redirect(url_for('admin.students_manage'))
        
    # Expected columns based on model
    expected_columns = ['name', 'class_name', 'year', 'nisn', 'status']
    status, message, result = parse_import_file(file, expected_columns)
    
    if status == 'error':
        flash(message, 'error')
        return redirect(url_for('admin.students_manage'))
        
    return render_template('admin/import_preview.html', 
                         title='Data Siswa',
                         target_url=url_for('admin.students_import_confirm'),
                         status=status,
                         message=message,
                         result=result,
                         expected_columns=expected_columns)

@admin_bp.route('/students/confirm-import', methods=['POST'])
@login_required
def students_import_confirm():
    data_json = request.form.get('data')
    try:
        data = json.loads(data_json)
        count = 0
        for row in data:
            if not row.get('name'): continue
            
            student = Student(
                name=row.get('name'),
                class_name=row.get('class_name'),
                year=row.get('year'),
                nisn=row.get('nisn'),
                status=row.get('status', 'active')
            )
            db.session.add(student)
            count += 1
            
        db.session.commit()
        flash(f'Berhasil mengimpor {count} data siswa.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal mengimpor data: {str(e)}', 'error')
        
    return redirect(url_for('admin.students_manage'))
@admin_bp.route('/teachers')
@login_required
def teachers_manage():
    """Manage teachers"""
    teachers = Teacher.query.all()
    form = TeacherForm()
    return render_template('admin/teachers_manage.html', teachers=teachers, form=form)

@admin_bp.route('/teachers/add', methods=['POST'])
@login_required
def teachers_add():
    """Add new teacher"""
    form = TeacherForm()
    if form.validate_on_submit():
        teacher = Teacher(
            name=form.name.data,
            competency=form.competency.data,
            role=form.role.data,
            bio=form.bio.data,
            email=form.email.data,
            phone=form.phone.data
        )
        
        # Handle photo upload
        if form.photo.data:
            file = form.photo.data
            upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
            filename = save_upload_file(file, upload_folder, resize=(400, 400))
            if filename:
                teacher.photo_url = filename
        
        db.session.add(teacher)
        db.session.commit()
        
        flash('Data pengajar berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.teachers_manage'))
        
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'error')
            
    return redirect(url_for('admin.teachers_manage'))

@admin_bp.route('/teachers/edit/<int:id>', methods=['POST'])
@login_required
def teachers_edit(id):
    """Edit teacher"""
    teacher = Teacher.query.get_or_404(id)
    form = TeacherForm()
    
    if form.validate_on_submit():
        teacher.name = form.name.data
        teacher.competency = form.competency.data
        teacher.role = form.role.data
        teacher.bio = form.bio.data
        teacher.email = form.email.data
        teacher.phone = form.phone.data
        
        # Handle photo upload
        if form.photo.data:
            file = form.photo.data
            upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
            filename = save_upload_file(file, upload_folder, resize=(400, 400))
            if filename:
                # Delete old photo
                if teacher.photo_url:
                    delete_file(teacher.photo_url, upload_folder)
                teacher.photo_url = filename
        
        db.session.commit()
        flash('Data pengajar berhasil diperbarui.', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}", 'error')
                
    return redirect(url_for('admin.teachers_manage'))

@admin_bp.route('/teachers/delete/<int:id>', methods=['POST'])
@login_required
def teachers_delete(id):
    """Delete teacher"""
    teacher = Teacher.query.get_or_404(id)
    
    # Delete photo
    if teacher.photo_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        delete_file(teacher.photo_url, upload_folder)
    
    db.session.delete(teacher)
    db.session.commit()
    
    flash('Data pengajar berhasil dihapus.', 'success')
    return redirect(url_for('admin.teachers_manage'))

@admin_bp.route('/teachers/export', methods=['POST'])
@login_required
def teachers_export():
    format = request.form.get('format', 'excel')
    teachers = Teacher.query.all()
    columns = ['name', 'competency', 'role', 'bio', 'email', 'phone']
    
    if format == 'excel':
        output = export_to_excel(teachers, columns)
        return send_file(output, download_name='teachers.xlsx', as_attachment=True)
    elif format == 'csv':
        output = export_to_csv(teachers, columns)
        return send_file(output, download_name='teachers.csv', as_attachment=True, mimetype='text/csv')
    elif format == 'json':
        output = export_to_json(teachers)
        response = make_response(output)
        response.headers['Content-Disposition'] = 'attachment; filename=teachers.json'
        response.headers['Content-Type'] = 'application/json'
        return response
    
    flash('Format tidak didukung', 'error')
    return redirect(url_for('admin.teachers_manage'))

@admin_bp.route('/teachers/import', methods=['POST'])
@login_required
def teachers_import():
    file = request.files.get('file')
    if not file:
        flash('Tidak ada file yang diunggah', 'error')
        return redirect(url_for('admin.teachers_manage'))
        
    expected_columns = ['name', 'competency', 'role', 'bio', 'email', 'phone']
    status, message, result = parse_import_file(file, expected_columns)
    
    if status == 'error':
        flash(message, 'error')
        return redirect(url_for('admin.teachers_manage'))
        
    return render_template('admin/import_preview.html', 
                         title='Data Pengajar',
                         target_url=url_for('admin.teachers_import_confirm'),
                         status=status,
                         message=message,
                         result=result,
                         expected_columns=expected_columns)

@admin_bp.route('/teachers/confirm-import', methods=['POST'])
@login_required
def teachers_import_confirm():
    data_json = request.form.get('data')
    try:
        data = json.loads(data_json)
        count = 0
        for row in data:
            if not row.get('name'): continue
            
            teacher = Teacher(
                name=row.get('name'),
                competency=row.get('competency'),
                role=row.get('role'),
                bio=row.get('bio'),
                email=row.get('email'),
                phone=row.get('phone')
            )
            # Handle photo? Default None or generic?
            db.session.add(teacher)
            count += 1
            
        db.session.commit()
        flash(f'Berhasil mengimpor {count} data pengajar.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal mengimpor data: {str(e)}', 'error')
        
    return redirect(url_for('admin.teachers_manage'))

    flash('Data pengajar berhasil dihapus.', 'success')
    return redirect(url_for('admin.teachers_manage'))

@admin_bp.route('/teachers/toggle/<int:id>', methods=['POST'])
@login_required
def teachers_toggle(id):
    item = Teacher.query.get_or_404(id)
    item.is_published = not item.is_published
    db.session.commit()
    return jsonify({'status': 'success', 'new_state': item.is_published})

# Documentation Management
@admin_bp.route('/documentation')
@login_required
def documentation_manage():
    """Manage documentation"""
    documentation = Documentation.query.order_by(Documentation.upload_date.desc()).all()
    form = DocumentationForm()
    return render_template('admin/documentation_manage.html', documentation=documentation, form=form)

@admin_bp.route('/documentation/add', methods=['POST'])
@login_required
def documentation_add():
    """Add new documentation"""
    form = DocumentationForm()
    if form.validate_on_submit():
        doc = Documentation(
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            year=form.year.data,
            file_url=''
        )
        
        # Handle file upload
        if form.file.data:
            file = form.file.data
            upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
            filename = save_upload_file(file, upload_folder)
            if filename:
                doc.file_url = filename
                # Determine file type
                ext = filename.rsplit('.', 1)[1].lower()
                if ext in ['jpg', 'jpeg', 'png', 'gif']:
                    doc.file_type = 'image'
                elif ext == 'pdf':
                    doc.file_type = 'pdf'
                else:
                    doc.file_type = 'document'
        
        db.session.add(doc)
        db.session.commit()
        
        flash('Dokumentasi berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.documentation_manage'))
        
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'error')
            
    return redirect(url_for('admin.documentation_manage'))

@admin_bp.route('/documentation/delete/<int:id>', methods=['POST'])
@login_required
def documentation_delete(id):
    """Delete documentation"""
    doc = Documentation.query.get_or_404(id)
    
    # Delete file
    if doc.file_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        delete_file(doc.file_url, upload_folder)
    
    db.session.delete(doc)
    db.session.commit()
    
    flash('Dokumentasi berhasil dihapus.', 'success')
    return redirect(url_for('admin.documentation_manage'))

@admin_bp.route('/documentation/toggle/<int:id>', methods=['POST'])
@login_required
def documentation_toggle(id):
    item = Documentation.query.get_or_404(id)
    item.is_published = not item.is_published
    db.session.commit()
    return jsonify({'status': 'success', 'new_state': item.is_published})

@admin_bp.route('/documentation/view/<int:id>')
def documentation_view(id):
    """View documentation file (inline in browser)"""
    from flask import send_from_directory
    doc = Documentation.query.get_or_404(id)
    
    if not doc.file_url:
        flash('File tidak ditemukan.', 'error')
        return redirect(url_for('admin.documentation_manage'))
    
    upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
    file_path = os.path.join(upload_folder, doc.file_url)
    
    if not os.path.exists(file_path):
        flash('File tidak ditemukan di server.', 'error')
        return redirect(url_for('admin.documentation_manage'))
    
    return send_from_directory(upload_folder, doc.file_url)

@admin_bp.route('/documentation/download/<int:id>')
def documentation_download(id):
    """Download documentation file"""
    from flask import send_from_directory
    doc = Documentation.query.get_or_404(id)
    
    if not doc.file_url:
        flash('File tidak ditemukan.', 'error')
        return redirect(url_for('admin.documentation_manage'))
    
    upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
    file_path = os.path.join(upload_folder, doc.file_url)
    
    if not os.path.exists(file_path):
        flash('File tidak ditemukan di server.', 'error')
        return redirect(url_for('admin.documentation_manage'))
    
    # Get original filename or use title
    filename = doc.file_url
    if '.' in filename:
        ext = filename.rsplit('.', 1)[1]
        # Create a clean filename from title
        clean_title = "".join(c for c in doc.title if c.isalnum() or c in (' ', '-', '_')).strip()
        filename = f"{clean_title}.{ext}"
    
    return send_from_directory(upload_folder, doc.file_url, as_attachment=True, download_name=filename)


# ANBK Management is now handled by separate blueprint at /admin/anbk
# See app/routes/anbk/ for the new comprehensive ANBK system
