"""
ANBK Scores and Analysis Management
"""
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from app.routes.anbk import anbk_bp
from app.models.anbk import ANBKGeneral, ANBKParticipant, ANBKScore
from app import db
from sqlalchemy import func

@anbk_bp.route('/<int:id>/scores')
@login_required
def scores_list(id):
    """Scores management and analysis"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Calculate statistics
    stats = {
        'literasi': calculate_subject_stats(anbk.id, 'literasi'),
        'numerasi': calculate_subject_stats(anbk.id, 'numerasi'),
        'survei': calculate_subject_stats(anbk.id, 'survei')
    }
    
    return render_template('admin/anbk/scores.html', anbk=anbk, stats=stats)

def calculate_subject_stats(anbk_id, subject):
    """Calculate statistics for a subject"""
    scores = ANBKScore.query.filter_by(anbk_id=anbk_id, subject=subject).all()
    
    if not scores:
        return {'count': 0, 'average': 0, 'min': 0, 'max': 0}
    
    score_values = [s.score for s in scores if s.score is not None]
    
    if not score_values:
        return {'count': 0, 'average': 0, 'min': 0, 'max': 0}
    
    return {
        'count': len(score_values),
        'average': round(sum(score_values) / len(score_values), 2),
        'min': min(score_values),
        'max': max(score_values)
    }

@anbk_bp.route('/<int:id>/scores/add', methods=['POST'])
@login_required
def scores_add(id):
    """Add score for a participant"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    try:
        score_val = request.form.get('score')
        if score_val:
            score_val = float(score_val.replace(',', '.'))
        
        score = ANBKScore(
            anbk_id=anbk.id,
            participant_id=request.form.get('participant_id', type=int),
            subject=request.form.get('subject'),
            score=score_val,
            category=request.form.get('category')
        )
        
        db.session.add(score)
        db.session.commit()
        
        flash('Nilai berhasil ditambahkan.', 'success')
    except ValueError:
        flash('Format nilai tidak valid. Gunakan titik atau koma untuk desimal.', 'error')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal menambahkan nilai: {str(e)}', 'error')
    
    return redirect(url_for('anbk.scores_list', id=id))

@anbk_bp.route('/<int:id>/scores/<int:score_id>/delete', methods=['POST'])
@login_required
def scores_delete(id, score_id):
    """Delete score"""
    score = ANBKScore.query.get_or_404(score_id)
    db.session.delete(score)
    db.session.commit()
    
    flash('Nilai berhasil dihapus.', 'success')
    return redirect(url_for('anbk.scores_list', id=id))

@anbk_bp.route('/<int:id>/scores/api/chart-data')
@login_required
def scores_chart_data(id):
    """API endpoint for chart data"""
    anbk = ANBKGeneral.query.get_or_404(id)
    
    # Get score distribution
    literasi_scores = [s.score for s in ANBKScore.query.filter_by(anbk_id=id, subject='literasi').all() if s.score]
    numerasi_scores = [s.score for s in ANBKScore.query.filter_by(anbk_id=id, subject='numerasi').all() if s.score]
    
    return jsonify({
        'literasi': {
            'average': round(sum(literasi_scores) / len(literasi_scores), 2) if literasi_scores else 0,
            'count': len(literasi_scores)
        },
        'numerasi': {
            'average': round(sum(numerasi_scores) / len(numerasi_scores), 2) if numerasi_scores else 0,
            'count': len(numerasi_scores)
        }
    })
