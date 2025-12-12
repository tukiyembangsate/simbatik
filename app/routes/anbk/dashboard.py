"""
ANBK Dashboard - Overview of all ANBK years and quick stats
"""
from flask import render_template, redirect, url_for
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKParticipant, ANBKExecution, ANBKScore
from app import db

@anbk_bp.route('/')
@login_required
def dashboard():
    """ANBK Dashboard - List all ANBK years with stats"""
    anbk_list = ANBKGeneral.query.order_by(ANBKGeneral.year.desc()).all()
    
    # Calculate stats for each ANBK
    anbk_stats = []
    for anbk in anbk_list:
        stats = {
            'anbk': anbk,
            'total_participants': len(anbk.participants),
            'total_rooms': len(anbk.rooms),
            'total_proctors': len(anbk.proctors),
            'execution_days': len(anbk.executions),
            'has_infrastructure': len(anbk.infrastructure) > 0,
            'has_final_report': anbk.final_report is not None,
            'completion_percentage': calculate_completion(anbk)
        }
        anbk_stats.append(stats)
    
    return render_template('admin/anbk/dashboard.html', anbk_stats=anbk_stats)


def calculate_completion(anbk):
    """Calculate completion percentage based on filled categories"""
    total_categories = 10
    completed = 0
    
    # Check each category
    if anbk.grade_level and anbk.execution_mode:
        completed += 1  # General info
    if anbk.infrastructure:
        completed += 1  # Infrastructure
    if len(anbk.rooms) > 0:
        completed += 1  # Rooms
    if len(anbk.participants) > 0:
        completed += 1  # Participants
    if len(anbk.proctors) > 0:
        completed += 1  # Proctors
    if len(anbk.simulations) > 0:
        completed += 1  # Simulation
    if len(anbk.executions) > 0:
        completed += 1  # Execution
    if len(anbk.scores) > 0:
        completed += 1  # Scores
    if len(anbk.documentation) > 0:
        completed += 1  # Documentation
    if anbk.final_report:
        completed += 1  # Final report
    
    return int((completed / total_categories) * 100)


@anbk_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create new ANBK year"""
    from flask import request, flash
    
    if request.method == 'POST':
        year = request.form.get('year')
        
        # Check if year already exists
        existing = ANBKGeneral.query.filter_by(year=year).first()
        if existing:
            flash('ANBK untuk tahun ini sudah ada.', 'error')
            return redirect(url_for('anbk.dashboard'))
        
        # Create new ANBK
        anbk = ANBKGeneral(
            year=year,
            grade_level=request.form.get('grade_level'),
            execution_mode=request.form.get('execution_mode'),
            readiness_status='planning'
        )
        
        db.session.add(anbk)
        db.session.commit()
        
        flash(f'ANBK {year} berhasil dibuat.', 'success')
        return redirect(url_for('anbk.general_edit', id=anbk.id))
    
    return render_template('admin/anbk/create.html')


@anbk_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete ANBK year and all related data"""
    from flask import flash
    
    anbk = ANBKGeneral.query.get_or_404(id)
    year = anbk.year
    
    db.session.delete(anbk)
    db.session.commit()
    
    flash(f'ANBK {year} dan semua data terkait berhasil dihapus.', 'success')
    return redirect(url_for('anbk.dashboard'))
