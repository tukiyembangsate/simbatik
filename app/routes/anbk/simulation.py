"""
ANBK Simulation and Rehearsal Management
"""
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKSimulation
from app import db
from datetime import datetime

@anbk_bp.route('/<int:id>/simulation')
@login_required
def simulation_list(id):
    """List all simulations"""
    anbk = ANBKGeneral.query.get_or_404(id)
    return render_template('admin/anbk/simulation.html', anbk=anbk)

@anbk_bp.route('/<int:id>/simulation/add', methods=['POST'])
@login_required
def simulation_add(id):
    """Add new simulation record"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    sim_date_str = request.form.get('simulation_date')
    sim_date = datetime.strptime(sim_date_str, '%Y-%m-%d') if sim_date_str else datetime.utcnow()
    
    simulation = ANBKSimulation(
        anbk_id=anbk.id,
        simulation_date=sim_date,
        participant_count=request.form.get('participant_count', type=int),
        issues_found=request.form.get('issues_found'),
        completion_time=request.form.get('completion_time'),
        readiness_notes=request.form.get('readiness_notes')
    )
    
    db.session.add(simulation)
    db.session.commit()
    
    flash('Data simulasi berhasil ditambahkan.', 'success')
    return redirect(url_for('anbk.simulation_list', id=id))

@anbk_bp.route('/<int:id>/simulation/<int:sim_id>/delete', methods=['POST'])
@login_required
def simulation_delete(id, sim_id):
    """Delete simulation record"""
    simulation = ANBKSimulation.query.get_or_404(sim_id)
    db.session.delete(simulation)
    db.session.commit()
    
    flash('Data simulasi berhasil dihapus.', 'success')
    return redirect(url_for('anbk.simulation_list', id=id))
