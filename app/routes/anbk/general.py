"""
ANBK General Information Management
"""
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral
from app import db
from datetime import datetime

@anbk_bp.route('/<int:id>/general', methods=['GET', 'POST'])
@login_required
def general_edit(id):
    """Edit general information"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    if request.method == 'POST':
        anbk.year = request.form.get('year')
        anbk.grade_level = request.form.get('grade_level')
        anbk.execution_mode = request.form.get('execution_mode')
        anbk.readiness_status = request.form.get('readiness_status')
        
        # Parse schedule date
        schedule_str = request.form.get('schedule_date')
        if schedule_str:
            try:
                anbk.schedule_date = datetime.strptime(schedule_str, '%Y-%m-%d')
            except:
                pass
        
        db.session.commit()
        flash('Informasi umum berhasil diperbarui.', 'success')
        return redirect(url_for('anbk.dashboard'))
    
    return render_template('admin/anbk/general.html', anbk=anbk)
