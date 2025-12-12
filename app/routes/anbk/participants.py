"""
ANBK Participants Management
"""
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKParticipant
from app import db

@anbk_bp.route('/<int:id>/participants')
@login_required
def participants_list(id):
    """List all participants"""
    anbk = ANBKGeneral.query.get_or_404(id)
    return render_template('admin/anbk/participants.html', anbk=anbk)

@anbk_bp.route('/<int:id>/participants/add', methods=['POST'])
@login_required
def participants_add(id):
    """Add new participant"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    participant = ANBKParticipant(
        anbk_id=anbk.id,
        name=request.form.get('name'),
        nisn=request.form.get('nisn'),
        class_name=request.form.get('class_name'),
        group=request.form.get('group'),
        shift=request.form.get('shift', type=int),
        participant_type=request.form.get('participant_type'),
        special_needs=request.form.get('special_needs') == 'on',
        special_needs_desc=request.form.get('special_needs_desc'),
        attendance_status=request.form.get('attendance_status'),
        absence_reason=request.form.get('absence_reason')
    )
    
    db.session.add(participant)
    db.session.commit()
    
    flash('Peserta berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.participants_list', id=id))

@anbk_bp.route('/<int:id>/participants/<int:participant_id>/delete', methods=['POST'])
@login_required
def participants_delete(id, participant_id):
    """Delete participant"""
    participant = ANBKParticipant.query.get_or_404(participant_id)
    db.session.delete(participant)
    db.session.commit()
    
    flash('Peserta berhasil dihapus.', 'success')
    return redirect(url_for('anbk.participants_list', id=id))

@anbk_bp.route('/<int:id>/participants/<int:participant_id>/edit', methods=['POST'])
@login_required
def participants_edit(id, participant_id):
    """Edit participant"""
    participant = ANBKParticipant.query.get_or_404(participant_id)
    
    participant.name = request.form.get('name')
    participant.nisn = request.form.get('nisn')
    participant.class_name = request.form.get('class_name')
    participant.group = request.form.get('group')
    participant.shift = request.form.get('shift', type=int)
    participant.participant_type = request.form.get('participant_type')
    participant.special_needs = request.form.get('special_needs') == 'on'
    participant.special_needs_desc = request.form.get('special_needs_desc')
    participant.attendance_status = request.form.get('attendance_status')
    participant.absence_reason = request.form.get('absence_reason')
    
    db.session.commit()
    
    flash('Peserta berhasil diperbarui.', 'success')
    return redirect(url_for('anbk.participants_list', id=id))
