from datetime import datetime
from app import db

class ANBKGeneral(db.Model):
    """ANBK General Information - Main table"""
    __tablename__ = 'anbk_general'
    
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.String(20), nullable=False, unique=True)
    grade_level = db.Column(db.String(50), nullable=True)  # Jenjang kelas
    execution_mode = db.Column(db.String(50), nullable=True)  # online/offline/hybrid
    readiness_status = db.Column(db.String(50), nullable=True)  # planning/ready/executing/completed
    schedule_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    infrastructure = db.relationship('ANBKInfrastructure', backref='anbk', lazy=True, cascade='all, delete-orphan')
    rooms = db.relationship('ANBKRoom', backref='anbk', lazy=True, cascade='all, delete-orphan')
    participants = db.relationship('ANBKParticipant', backref='anbk', lazy=True, cascade='all, delete-orphan')
    proctors = db.relationship('ANBKProctor', backref='anbk', lazy=True, cascade='all, delete-orphan')
    simulations = db.relationship('ANBKSimulation', backref='anbk', lazy=True, cascade='all, delete-orphan')
    executions = db.relationship('ANBKExecution', backref='anbk', lazy=True, cascade='all, delete-orphan')
    scores = db.relationship('ANBKScore', backref='anbk', lazy=True, cascade='all, delete-orphan')
    documentation = db.relationship('ANBKDocumentation', backref='anbk', lazy=True, cascade='all, delete-orphan')
    final_report = db.relationship('ANBKFinalReport', backref='anbk', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ANBKGeneral {self.year}>'


class ANBKInfrastructure(db.Model):
    """ANBK Infrastructure details"""
    __tablename__ = 'anbk_infrastructure'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    # Komputer
    client_computers = db.Column(db.Integer, nullable=True)
    backup_computers = db.Column(db.Integer, nullable=True)
    device_specs = db.Column(db.Text, nullable=True)
    
    # Server & Network
    local_server = db.Column(db.Boolean, default=False)
    lan_network = db.Column(db.Boolean, default=False)
    internet_speed = db.Column(db.String(50), nullable=True)
    isp_provider = db.Column(db.String(100), nullable=True)
    anbk_bandwidth = db.Column(db.String(50), nullable=True)
    backup_internet = db.Column(db.String(100), nullable=True)
    
    # Power
    ups_available = db.Column(db.Boolean, default=False)
    genset_available = db.Column(db.Boolean, default=False)
    power_stability_notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKInfrastructure for {self.anbk.year}>'


class ANBKRoom(db.Model):
    """ANBK Rooms"""
    __tablename__ = 'anbk_rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    room_name = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=True)
    shift_count = db.Column(db.Integer, nullable=True)
    comfort_notes = db.Column(db.Text, nullable=True)
    photo_url = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKRoom {self.room_name}>'


class ANBKParticipant(db.Model):
    """ANBK Participants"""
    __tablename__ = 'anbk_participants'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    name = db.Column(db.String(200), nullable=False)
    nisn = db.Column(db.String(20), nullable=True)
    class_name = db.Column(db.String(50), nullable=True)
    group = db.Column(db.String(50), nullable=True)
    shift = db.Column(db.Integer, nullable=True)
    participant_type = db.Column(db.String(20), nullable=True)  # main/backup
    
    # Special needs
    special_needs = db.Column(db.Boolean, default=False)
    special_needs_desc = db.Column(db.Text, nullable=True)
    
    # Attendance
    attendance_status = db.Column(db.String(20), nullable=True)  # present/absent
    absence_reason = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to scores
    scores = db.relationship('ANBKScore', backref='participant', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ANBKParticipant {self.name}>'


class ANBKProctor(db.Model):
    """ANBK Proctors and Technicians"""
    __tablename__ = 'anbk_proctors'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    name = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # proctor/technician
    contact = db.Column(db.String(50), nullable=True)
    emergency_contact = db.Column(db.String(50), nullable=True)
    duty_schedule = db.Column(db.String(200), nullable=True)
    responsibilities = db.Column(db.Text, nullable=True)
    photo_url = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKProctor {self.name} - {self.role}>'


class ANBKSimulation(db.Model):
    """ANBK Simulation and Rehearsal"""
    __tablename__ = 'anbk_simulations'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    simulation_date = db.Column(db.DateTime, nullable=False)
    participant_count = db.Column(db.Integer, nullable=True)
    issues_found = db.Column(db.Text, nullable=True)
    completion_time = db.Column(db.String(50), nullable=True)
    readiness_notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKSimulation {self.simulation_date}>'


class ANBKExecution(db.Model):
    """ANBK Execution Day Records"""
    __tablename__ = 'anbk_executions'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    execution_date = db.Column(db.Date, nullable=False)
    shift = db.Column(db.Integer, nullable=False)
    students_present = db.Column(db.Integer, nullable=True)
    
    # Issues and solutions
    technical_issues = db.Column(db.Text, nullable=True)
    downtime_duration = db.Column(db.String(50), nullable=True)
    solutions_taken = db.Column(db.Text, nullable=True)
    
    # Timing
    progress_time = db.Column(db.String(50), nullable=True)
    completion_time = db.Column(db.String(50), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKExecution {self.execution_date} Shift {self.shift}>'


class ANBKScore(db.Model):
    """ANBK Scores and Analysis"""
    __tablename__ = 'anbk_scores'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    participant_id = db.Column(db.Integer, db.ForeignKey('anbk_participants.id'), nullable=False)
    
    subject = db.Column(db.String(50), nullable=False)  # literasi/numerasi/survei
    score = db.Column(db.Float, nullable=True)
    category = db.Column(db.String(50), nullable=True)  # kurang/cukup/baik/sangat baik
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKScore {self.participant.name} - {self.subject}>'


class ANBKDocumentation(db.Model):
    """ANBK Documentation (Enhanced)"""
    __tablename__ = 'anbk_documentation'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False)
    
    category = db.Column(db.String(50), nullable=False)  # execution/devices/rooms/people
    file_url = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(20), nullable=True)  # image/pdf/document
    caption = db.Column(db.String(500), nullable=True)
    
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKDocumentation {self.category}>'


class ANBKFinalReport(db.Model):
    """ANBK Final Report"""
    __tablename__ = 'anbk_final_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    anbk_id = db.Column(db.Integer, db.ForeignKey('anbk_general.id'), nullable=False, unique=True)
    
    summary = db.Column(db.Text, nullable=True)
    evaluation = db.Column(db.Text, nullable=True)
    recommendations = db.Column(db.Text, nullable=True)
    report_file_url = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ANBKFinalReport for {self.anbk.year}>'
