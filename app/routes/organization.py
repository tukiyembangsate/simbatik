from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app import db
from app.models.organization import OrganizationMember
from app.forms.admin import OrganizationMemberForm
from app.utils.helpers import save_upload_file, delete_file
import os

org_bp = Blueprint('organization', __name__, url_prefix='/admin/organization')

@org_bp.route('/')
@login_required
def manage():
    # Get all members ordered by level and order
    members = OrganizationMember.query.order_by(OrganizationMember.level, OrganizationMember.order).all()
    
    form = OrganizationMemberForm()
    # Populate choices for parent_id
    # We include 0 as 'No Parent' option
    choices = [(0, '-- Tidak Ada (Posisi Teratas) --')] + [(m.id, f"{m.name} - {m.position}") for m in members]
    form.parent_id.choices = choices
    
    return render_template('admin/organization/manage.html', members=members, form=form)

@org_bp.route('/add', methods=['POST'])
@login_required
def add():
    form = OrganizationMemberForm()
    # Populate choices again for validation
    members = OrganizationMember.query.all()
    form.parent_id.choices = [(0, '-- Tidak Ada --')] + [(m.id, f"{m.name} - {m.position}") for m in members]
    
    if form.validate_on_submit():
        parent_id = form.parent_id.data
        if parent_id == 0:
            parent_id = None
            
        new_member = OrganizationMember(
            name=form.name.data,
            position=form.position.data,
            parent_id=parent_id,
            level=form.level.data,
            order=form.order.data,
            photo_url=None
        )
        
        # Handle Photo
        if form.photo.data:
            file = form.photo.data
            upload_folder = current_app.config['UPLOAD_FOLDER']
            filename = save_upload_file(file, upload_folder)
            if filename:
                new_member.photo_url = filename

        db.session.add(new_member)
        db.session.commit()
        flash('Anggota organisasi berhasil ditambahkan.', 'success')
        return redirect(url_for('organization.manage'))
    
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'error')
            
    return redirect(url_for('organization.manage'))

@org_bp.route('/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    member = OrganizationMember.query.get_or_404(id)
    
    form = OrganizationMemberForm()
    # Populate choices
    all_members = OrganizationMember.query.all()
    form.parent_id.choices = [(0, '-- Tidak Ada --')] + [(m.id, f"{m.name} - {m.position}") for m in all_members]
    
    if form.validate_on_submit():
        member.name = form.name.data
        member.position = form.position.data
        
        parent_id = form.parent_id.data
        if parent_id == 0:
            member.parent_id = None
        elif parent_id != member.id: # Prevent self-parenting
            member.parent_id = parent_id
            
        member.level = form.level.data
        member.order = form.order.data
        
        # Handle Photo
        if form.photo.data:
            file = form.photo.data
            upload_folder = current_app.config['UPLOAD_FOLDER']
            filename = save_upload_file(file, upload_folder)
            if filename:
                # Delete old
                if member.photo_url:
                    delete_file(member.photo_url, upload_folder)
                member.photo_url = filename
            
        db.session.commit()
        flash('Data anggota berhasil diperbarui.', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}", 'error')

    return redirect(url_for('organization.manage'))

@org_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    member = OrganizationMember.query.get_or_404(id)
    
    if member.photo_url:
        delete_file(member.photo_url, current_app.config['UPLOAD_FOLDER'])

        
    db.session.delete(member)
    db.session.commit()
    flash('Anggota dan bawahannya berhasil dihapus.', 'success')
    return redirect(url_for('organization.manage'))

@org_bp.route('/toggle/<int:id>', methods=['POST'])
@login_required
def toggle(id):
    member = OrganizationMember.query.get_or_404(id)
    member.is_published = not member.is_published
    db.session.commit()
    return jsonify({'status': 'success', 'new_state': member.is_published})

@org_bp.route('/data')
def get_data():
    # Public API for chart
    members = OrganizationMember.query.all()
    # Serialize logic
    data = [m.to_dict() for m in members]
    return jsonify(data)
