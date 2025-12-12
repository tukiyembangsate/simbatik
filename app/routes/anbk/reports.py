"""
ANBK Final Report Management
"""
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKFinalReport
from app import db
import os
from werkzeug.utils import secure_filename

def save_report_file(file):
    """Save uploaded report PDF"""
    if file and file.filename:
        filename = secure_filename(file.filename)
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
        file.save(os.path.join(upload_folder, filename))
        return filename
    return None

@anbk_bp.route('/<int:id>/report', methods=['GET', 'POST'])
@login_required
def report_edit(id):
    """Edit final report"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Get or create report
    report = anbk.final_report
    if not report:
        report = ANBKFinalReport(anbk_id=anbk.id)
        db.session.add(report)
        db.session.commit()
    
    if request.method == 'POST':
        report.summary = request.form.get('summary')
        report.evaluation = request.form.get('evaluation')
        report.recommendations = request.form.get('recommendations')
        
        # Handle file upload
        if 'report_file' in request.files:
            file = request.files['report_file']
            if file and file.filename:
                # Delete old file if exists
                if report.report_file_url:
                    upload_folder = os.path.join(current_app.root_path, 'static/images/uploads')
                    old_path = os.path.join(upload_folder, report.report_file_url)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                report.report_file_url = save_report_file(file)
        
        db.session.commit()
        flash('Laporan akhir berhasil diperbarui.', 'success')
        return redirect(url_for('anbk.dashboard'))
    
    return render_template('admin/anbk/report.html', anbk=anbk, report=report)
