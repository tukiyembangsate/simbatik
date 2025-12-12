"""
ANBK Documentation Management
"""
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKDocumentation
from app import db
import os
from werkzeug.utils import secure_filename

def save_documentation_file(file):
    """Save uploaded documentation file"""
    if file and file.filename:
        filename = secure_filename(file.filename)
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        file.save(os.path.join(upload_folder, filename))
        return filename
    return None

def get_file_type(filename):
    """Determine file type from extension"""
    if not filename:
        return 'document'
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext == 'pdf':
        return 'pdf'
    elif ext in ['jpg', 'jpeg', 'png', 'gif']:
        return 'image'
    else:
        return 'document'

@anbk_bp.route('/<int:id>/documentation')
@login_required
def documentation_list(id):
    """List all documentation"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Group by category
    docs_by_category = {
        'execution': [],
        'devices': [],
        'rooms': [],
        'people': []
    }
    
    for doc in anbk.documentation:
        if doc.category in docs_by_category:
            docs_by_category[doc.category].append(doc)
    
    return render_template('admin/anbk/documentation.html', anbk=anbk, docs_by_category=docs_by_category)

@anbk_bp.route('/<int:id>/documentation/add', methods=['POST'])
@login_required
def documentation_add(id):
    """Add new documentation"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Handle multiple file uploads
    files = request.files.getlist('files')
    category = request.form.get('category')
    
    for file in files:
        if file and file.filename:
            file_url = save_documentation_file(file)
            if file_url:
                doc = ANBKDocumentation(
                    anbk_id=anbk.id,
                    category=category,
                    file_url=file_url,
                    file_type=get_file_type(file_url),
                    caption=request.form.get('caption')
                )
                db.session.add(doc)
    
    db.session.commit()
    flash('Dokumentasi berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.documentation_list', id=id))

@anbk_bp.route('/<int:id>/documentation/<int:doc_id>/delete', methods=['POST'])
@login_required
def documentation_delete(id, doc_id):
    """Delete documentation"""
    doc = ANBKDocumentation.query.get_or_404(doc_id)
    
    # Delete file
    if doc.file_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        file_path = os.path.join(upload_folder, doc.file_url)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.session.delete(doc)
    db.session.commit()
    
    flash('Dokumentasi berhasil dihapus.', 'success')
    return redirect(url_for('anbk.documentation_list', id=id))
