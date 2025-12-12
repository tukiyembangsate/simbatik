"""
ANBK Rooms Management
"""
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKRoom
from app import db
import os
from werkzeug.utils import secure_filename

def save_room_photo(file):
    """Save uploaded room photo"""
    if file and file.filename:
        filename = secure_filename(file.filename)
        # Add timestamp to avoid conflicts
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        file.save(os.path.join(upload_folder, filename))
        return filename
    return None

@anbk_bp.route('/<int:id>/rooms')
@login_required
def rooms_list(id):
    """List all rooms for this ANBK"""
    anbk = ANBKGeneral.query.get_or_404(id)
    return render_template('admin/anbk/rooms.html', anbk=anbk)

@anbk_bp.route('/<int:id>/rooms/add', methods=['POST'])
@login_required
def rooms_add(id):
    """Add new room"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Handle photo upload
    photo_url = None
    if 'photo' in request.files:
        photo_url = save_room_photo(request.files['photo'])
    
    room = ANBKRoom(
        anbk_id=anbk.id,
        room_name=request.form.get('room_name'),
        capacity=request.form.get('capacity', type=int),
        shift_count=request.form.get('shift_count', type=int),
        comfort_notes=request.form.get('comfort_notes'),
        photo_url=photo_url
    )
    
    db.session.add(room)
    db.session.commit()
    
    flash('Ruangan berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.rooms_list', id=id))

@anbk_bp.route('/<int:id>/rooms/<int:room_id>/delete', methods=['POST'])
@login_required
def rooms_delete(id, room_id):
    """Delete room"""
    room = ANBKRoom.query.get_or_404(room_id)
    
    # Delete photo file if exists
    if room.photo_url:
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        photo_path = os.path.join(upload_folder, room.photo_url)
        if os.path.exists(photo_path):
            os.remove(photo_path)
    
    db.session.delete(room)
    db.session.commit()
    
    flash('Ruangan berhasil dihapus.', 'success')
    return redirect(url_for('anbk.rooms_list', id=id))
