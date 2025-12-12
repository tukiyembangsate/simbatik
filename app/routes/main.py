from flask import Blueprint, render_template
from app.models.program import Program
from app.models.facility import Facility
from app.models.teacher import Teacher
from app.models.student import Student
from app.models.documentation import Documentation
from app.models.anbk import ANBKGeneral, ANBKParticipant, ANBKInfrastructure, ANBKExecution, ANBKScore, ANBKDocumentation
from app.models.organization import OrganizationMember
from datetime import datetime
from app import db
from sqlalchemy import func

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page"""
    program = Program.query.first()
    facilities_count = Facility.query.filter_by(is_published=True).count()
    students_count = Student.query.filter(Student.status.ilike('active')).count()
    teachers_count = Teacher.query.filter_by(is_published=True).count()
    
    return render_template('public/index.html',
                         program=program,
                         facilities_count=facilities_count,
                         students_count=students_count,
                         teachers_count=teachers_count)

@main_bp.route('/program')
def program():
    """Program name page"""
    program = Program.query.first()
    return render_template('public/program.html', program=program)

@main_bp.route('/background')
def background():
    """Program background page"""
    program = Program.query.first()
    return render_template('public/background.html', program=program)

@main_bp.route('/objectives')
def objectives():
    """Program objectives page"""
    program = Program.query.first()
    return render_template('public/objectives.html', program=program)

@main_bp.route('/facilities')
def facilities():
    """Facilities page"""
    facilities = Facility.query.filter_by(is_published=True).all()
    teachers = Teacher.query.filter_by(is_published=True).all()
    students_count = Student.query.filter(Student.status.ilike('active')).count()
    documentation = Documentation.query.filter_by(category='timeline').order_by(Documentation.year.desc()).all()
    
    # Fetch ANBK reports
    anbk_reports = ANBKGeneral.query.order_by(ANBKGeneral.year.desc()).all()
    
    # Get student statistics by year
    from sqlalchemy import func
    student_stats = db.session.query(
        Student.year,
        func.count(Student.id).label('count')
    ).filter_by(status='active').group_by(Student.year).all()
    
    return render_template('public/facilities.html',
                         facilities=facilities,
                         teachers=teachers,
                         students_count=students_count,
                         student_stats=student_stats,
                         documentation=documentation,
                         anbk_reports=anbk_reports)

@main_bp.route('/anbk')
@main_bp.route('/anbk/<path:year>')
def anbk(year=None):
    """ANBK Public Page"""
    from app.models.anbk import ANBKGeneral, ANBKScore
    from sqlalchemy import func
    
    # Get all years for history
    history_anbk = ANBKGeneral.query.order_by(ANBKGeneral.year.desc()).all()
    
    # Determine current ANBK to show
    if year:
        year = year.replace('-', '/')  # Handle URL encoding if needed
        current_anbk = ANBKGeneral.query.filter_by(year=year).first_or_404()
    else:
        current_anbk = history_anbk[0] if history_anbk else None
        
    if not current_anbk:
        return render_template('public/anbk.html', current_anbk=None)
        
    # Infrastructure (handle list vs single object logic)
    infra = current_anbk.infrastructure[0] if current_anbk.infrastructure else None
    
    # Stats
    participant_count = len(current_anbk.participants)
    computer_count = infra.client_computers if infra else 0
    
    # Score Stats
    scores = current_anbk.scores
    score_values = [s.score for s in scores if s.score is not None]
    average_score = round(sum(score_values) / len(score_values), 1) if score_values else 0
    
    # Subject breakdown
    def calc_subj(subj):
        vals = [s.score for s in scores if s.subject == subj and s.score is not None]
        return round(sum(vals) / len(vals), 1) if vals else 0
        
    scores_summary = {
        'literasi': calc_subj('literasi'),
        'numerasi': calc_subj('numerasi'),
        'survei': calc_subj('survei')
    }
    
    return render_template('public/anbk.html',
                         current_anbk=current_anbk,
                         history_anbk=history_anbk,
                         participant_count=participant_count,
                         computer_count=computer_count,
                         average_score=average_score,
                         scores_summary=scores_summary,
                         infra=infra,
                         documentation=current_anbk.documentation)

@main_bp.route('/outputs')
def outputs():
    """Expected outputs page"""
    program = Program.query.first()
    return render_template('public/outputs.html', program=program)

@main_bp.route('/exit')
def exit_page():
    """Exit page"""
    return render_template('public/exit.html')

@main_bp.route('/organization')
def organization():
    # Only fetch root members (Head of School) that are published
    # And template needs to filter children
    root_members = OrganizationMember.query.filter_by(parent_id=None, is_published=True).order_by(OrganizationMember.level, OrganizationMember.order).all()
    return render_template('public/organization.html', root_members=root_members)

@main_bp.route('/visitor/dashboard')
def visitor_dashboard():
    """Visitor dashboard"""
    program = Program.query.first()
    facilities_count = Facility.query.filter_by(is_published=True).count()
    students_count = Student.query.filter(Student.status.ilike('active')).count()
    teachers_count = Teacher.query.filter_by(is_published=True).count()
    teachers = Teacher.query.filter_by(is_published=True).all()
    recent_docs = Documentation.query.filter_by(is_published=True).order_by(Documentation.upload_date.desc()).limit(5).all()
    
    # Get student statistics by year
    from sqlalchemy import func
    student_stats = db.session.query(
        Student.year,
        func.count(Student.id).label('count')
    ).filter(Student.status.ilike('active')).group_by(Student.year).all()
    
    return render_template('visitor/dashboard.html',
                         program=program,
                         facilities_count=facilities_count,
                         students_count=students_count,
                         teachers_count=teachers_count,
                         teachers=teachers,
                         recent_docs=recent_docs,
                         student_stats=student_stats)
