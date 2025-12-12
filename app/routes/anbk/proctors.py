"""
ANBK Proctors and Technicians Management
"""
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKProctor
from app import db
import os
from werkzeug.utils import secure_filename

def save_proctor_photo(file):
    """Save uploaded proctor photo"""
    if file and file.filename:
        filename = secure_filename(file.filename)
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        file.save(os.path.join(upload_folder, filename))
        return filename
    return None

@anbk_bp.route('/<int:id>/proctors')
@login_required
def proctors_list(id):
    """List all proctors and technicians"""
    anbk = ANBKGeneral.query.get_or_404(id)
    return render_template('admin/anbk/proctors.html', anbk=anbk)

@anbk_bp.route('/<int:id>/proctors/add', methods=['POST'])
@login_required
def proctors_add(id):
    """Add new proctor/technician"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    photo_url = None
    if 'photo' in request.files:
        photo_url = save_proctor_photo(request.files['photo'])
    
    proctor = ANBKProctor(
        anbk_id=anbk.id,
        name=request.form.get('name'),
        role=request.form.get('role'),
        contact=request.form.get('contact'),
        emergency_contact=request.form.get('emergency_contact'),
        duty_schedule=request.form.get('duty_schedule'),
        responsibilities=request.form.get('responsibilities'),
        photo_url=photo_url
    )
    
    db.session.add(proctor)
    db.session.commit()
    
    flash('Proktor/Teknisi berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.proctors_list', id=id))

@anbk_bp.route('/<int:id>/proctors/<int:proctor_id>/delete', methods=['POST'])
@login_required
def proctors_delete(id, proctor_id):
    """Delete proctor/technician"""
    proctor = ANBKProctor.query.get_or_404(proctor_id)
    
    if proctor.photo_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        photo_path = os.path.join(upload_folder, proctor.photo_url)
        if os.path.exists(photo_path):
            os.remove(photo_path)
    
    db.session.delete(proctor)
    db.session.commit()
    
    flash('Proktor/Teknisi berhasil dihapus.', 'success')
    return redirect(url_for('anbk.proctors_list', id=id))
