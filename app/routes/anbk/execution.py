"""
ANBK Execution Day Management
"""
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKExecution
from app import db
from datetime import datetime

@anbk_bp.route('/<int:id>/execution')
@login_required
def execution_list(id):
    """List all execution day records"""
    anbk = ANBKGeneral.query.get_or_404(id)
    return render_template('admin/anbk/execution.html', anbk=anbk)

@anbk_bp.route('/<int:id>/execution/add', methods=['POST'])
@login_required
def execution_add(id):
    """Add new execution day record"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    exec_date_str = request.form.get('execution_date')
    exec_date = datetime.strptime(exec_date_str, '%Y-%m-%d').date() if exec_date_str else datetime.utcnow().date()
    
    execution = ANBKExecution(
        anbk_id=anbk.id,
        execution_date=exec_date,
        shift=request.form.get('shift', type=int),
        students_present=request.form.get('students_present', type=int),
        technical_issues=request.form.get('technical_issues'),
        downtime_duration=request.form.get('downtime_duration'),
        solutions_taken=request.form.get('solutions_taken'),
        progress_time=request.form.get('progress_time'),
        completion_time=request.form.get('completion_time')
    )
    
    db.session.add(execution)
    db.session.commit()
    
    flash('Data pelaksanaan berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.execution_list', id=id))

@anbk_bp.route('/<int:id>/execution/<int:exec_id>/delete', methods=['POST'])
@login_required
def execution_delete(id, exec_id):
    """Delete execution record"""
    execution = ANBKExecution.query.get_or_404(exec_id)
    db.session.delete(execution)
    db.session.commit()
    
    flash('Data pelaksanaan berhasil dihapus.', 'success')
    return redirect(url_for('anbk.execution_list', id=id))
