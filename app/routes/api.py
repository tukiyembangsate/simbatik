from flask import Blueprint, jsonify
from app.models.student import Student
from app.models.facility import Facility
from app.models.teacher import Teacher
from app.models.documentation import Documentation
from app import db
from sqlalchemy import func

api_bp = Blueprint('api', __name__)

@api_bp.route('/stats/students')
def stats_students():
    """Get student statistics by year"""
    stats = db.session.query(
        Student.year,
        func.count(Student.id).label('count')
    ).filter_by(status='active').group_by(Student.year).all()
    
    data = {
        'labels': [str(s.year) for s in stats],
        'values': [s.count for s in stats]
    }
    
    return jsonify(data)

@api_bp.route('/stats/overview')
def stats_overview():
    """Get overview statistics"""
    data = {
        'facilities': Facility.query.count(),
        'students': Student.query.filter_by(status='active').count(),
        'teachers': Teacher.query.count(),
        'documentation': Documentation.query.count()
    }
    
    return jsonify(data)

@api_bp.route('/students/by-class')
def students_by_class():
    """Get student count by class"""
    stats = db.session.query(
        Student.class_name,
        func.count(Student.id).label('count')
    ).filter_by(status='active').group_by(Student.class_name).all()
    
    data = {
        'labels': [s.class_name for s in stats],
        'values': [s.count for s in stats]
    }
    
    return jsonify(data)
