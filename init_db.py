#!/usr/bin/env python3
"""
Database initialization script for SIMBATIK
Creates database tables and optionally adds sample data
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.program import Program

def init_db():
    """Initialize database tables"""
    app = create_app()
    
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created successfully!")
        
        # Check if admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("\nCreating default admin user...")
            admin = User(
                username='admin',
                email='admin@sekolah.sch.id',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✓ Admin user created!")
            print("  Username: admin")
            print("  Password: admin123")
            print("  ⚠️  IMPORTANT: Change this password after first login!")
        else:
            print("\n✓ Admin user already exists")
        
        # Check if program exists
        program = Program.query.first()
        if not program:
            print("\nCreating sample program data...")
            program = Program(
                name='SIMBATIK - Sistem Informasi Manajemen Batik Asmen',
                tagline='Portal Informasi Program Sekolah Modern',
                description='Program unggulan sekolah untuk mengembangkan kompetensi siswa di bidang teknologi informasi dan komunikasi.',
                background='Program ini dibentuk untuk menjawab kebutuhan akan tenaga terampil di bidang TIK yang semakin meningkat. Dengan fasilitas modern dan pengajar berkompeten, program ini bertujuan mempersiapkan siswa menghadapi era digital.',
                objectives='Meningkatkan kompetensi digital siswa\nMempersiapkan siswa untuk dunia kerja\nMengembangkan kemampuan berpikir kritis\nMembentuk karakter yang inovatif dan kreatif'
            )
            db.session.add(program)
            db.session.commit()
            print("✓ Sample program data created!")
        else:
            print("\n✓ Program data already exists")
        
        print("\n" + "="*50)
        print("Database initialization complete!")
        print("="*50)
        print("\nYou can now run the application with:")
        print("  python run.py")
        print("\nAccess the application at: http://localhost:5000")
        print("Login to admin panel at: http://localhost:5000/auth/login")
        print("\n")

if __name__ == '__main__':
    init_db()
