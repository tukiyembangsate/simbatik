"""
ANBK Infrastructure Management
"""
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKInfrastructure
from app import db

@anbk_bp.route('/<int:id>/infrastructure', methods=['GET', 'POST'])
@login_required
def infrastructure_edit(id):
    """Edit infrastructure details"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Get or create infrastructure
    infra = anbk.infrastructure[0] if anbk.infrastructure else None
    if not infra:
        infra = ANBKInfrastructure(anbk_id=anbk.id)
        db.session.add(infra)
        db.session.commit()
    
    if request.method == 'POST':
        # Computers
        infra.client_computers = request.form.get('client_computers', type=int)
        infra.backup_computers = request.form.get('backup_computers', type=int)
        infra.device_specs = request.form.get('device_specs')
        
        # Server & Network
        infra.local_server = request.form.get('local_server') == 'on'
        infra.lan_network = request.form.get('lan_network') == 'on'
        infra.internet_speed = request.form.get('internet_speed')
        infra.isp_provider = request.form.get('isp_provider')
        infra.anbk_bandwidth = request.form.get('anbk_bandwidth')
        infra.backup_internet = request.form.get('backup_internet')
        
        # Power
        infra.ups_available = request.form.get('ups_available') == 'on'
        infra.genset_available = request.form.get('genset_available') == 'on'
        infra.power_stability_notes = request.form.get('power_stability_notes')
        
        db.session.commit()
        flash('Infrastruktur berhasil diperbarui.', 'success')
        return redirect(url_for('anbk.dashboard'))
    
    return render_template('admin/anbk/infrastructure.html', anbk=anbk, infra=infra)
