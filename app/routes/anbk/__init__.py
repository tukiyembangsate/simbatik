"""
ANBK Blueprint Package
Comprehensive ANBK Management System
"""
from flask import Blueprint

# Create main ANBK blueprint
anbk_bp = Blueprint('anbk', __name__)

# Import routes
from app.routes.anbk import dashboard, general, infrastructure, rooms, participants, proctors, simulation, execution, scores, documentation, reports

__all__ = ['anbk_bp']
