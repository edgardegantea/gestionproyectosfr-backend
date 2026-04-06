from app.extensions import db
from datetime import datetime

# Tabla intermedia para la relación Muchos a Muchos (Usuarios - Proyectos)
project_members = db.Table('project_members',
    db.Column('project_id', db.Integer, db.ForeignKey('projects.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True)
)

class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones
    tasks = db.relationship('Task', backref='project', lazy=True, cascade="all, delete-orphan")
    members = db.relationship('User', secondary=project_members, lazy='subquery',
        backref=db.backref('projects_joined', lazy=True))
