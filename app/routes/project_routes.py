from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.project import Project
from datetime import datetime
from app.models.task import Task

project_bp = Blueprint('projects', __name__, url_prefix='/api/projects')

# CREATE: Crear un nuevo proyecto
@project_bp.route('/', methods=['POST'])
@jwt_required()
def create_project():
    # Obtener el ID del usuario desde el token JWT
    current_user_id = get_jwt_identity()
    data = request.get_json()

    # Validar datos mínimos
    if not data or not data.get('title'):
        return jsonify({"msg": "El título del proyecto es obligatorio"}), 400

    new_project = Project(
        title=data['title'],
        description=data.get('description', ''),
        start_date=datetime.strptime(data['start_date'], '%Y-%m-%d').date() if data.get('start_date') else None,
        end_date=datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data.get('end_date') else None,
        owner_id=current_user_id
    )

    db.session.add(new_project)
    db.session.commit()

    return jsonify({
        "msg": "Proyecto creado exitosamente", 
        "project": {"id": new_project.id, "title": new_project.title}
    }), 201


# READ: Obtener todos los proyectos del usuario
@project_bp.route('/', methods=['GET'])
@jwt_required()
def get_projects():
    current_user_id = get_jwt_identity()
    
    # Buscamos los proyectos donde el usuario es el dueño
    projects = Project.query.filter_by(owner_id=current_user_id).all()
    
    result = []
    for p in projects:
        result.append({
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "start_date": p.start_date.isoformat() if p.start_date else None,
            "end_date": p.end_date.isoformat() if p.end_date else None
        })

    return jsonify(result), 200


# READ: Obtener un proyecto específico
@project_bp.route('/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    current_user_id = get_jwt_identity()
    project = Project.query.get_or_404(project_id)

    # Validar que el usuario sea el dueño
    if str(project.owner_id) != str(current_user_id):
        return jsonify({"msg": "No tienes permiso para ver este proyecto"}), 403

    return jsonify({
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "start_date": project.start_date.isoformat() if project.start_date else None,
        "end_date": project.end_date.isoformat() if project.end_date else None
    }), 200


# UPDATE: Actualizar un proyecto
@project_bp.route('/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    current_user_id = get_jwt_identity()
    project = Project.query.get_or_404(project_id)

    if str(project.owner_id) != str(current_user_id):
        return jsonify({"msg": "No tienes permiso para editar este proyecto"}), 403

    data = request.get_json()
    
    if 'title' in data:
        project.title = data['title']
    if 'description' in data:
        project.description = data['description']
    if 'start_date' in data:
        project.start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
    if 'end_date' in data:
        project.end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()

    db.session.commit()
    return jsonify({"msg": "Proyecto actualizado"}), 200


# DELETE: Eliminar un proyecto
@project_bp.route('/<int:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    current_user_id = get_jwt_identity()
    project = Project.query.get_or_404(project_id)

    if str(project.owner_id) != str(current_user_id):
        return jsonify({"msg": "No tienes permiso para eliminar este proyecto"}), 403

    db.session.delete(project)
    db.session.commit()
    return jsonify({"msg": "Proyecto eliminado"}), 200


# GET: Obtener estadísticas generales del usuario
@project_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    current_user_id = get_jwt_identity()
    
    # 1. Obtener los proyectos del usuario
    projects = Project.query.filter_by(owner_id=current_user_id).all()
    project_ids = [p.id for p in projects]

    # Si no tiene proyectos, devolvemos todo en cero
    if not project_ids:
        return jsonify({
            "total_projects": 0, 
            "total_tasks": 0, 
            "to_do": 0, 
            "in_progress": 0, 
            "done": 0
        }), 200

    # 2. Obtener todas las tareas que pertenecen a esos proyectos
    tasks = Task.query.filter(Task.project_id.in_(project_ids)).all()

    # 3. Calcular métricas
    stats = {
        "total_projects": len(projects),
        "total_tasks": len(tasks),
        "to_do": sum(1 for t in tasks if t.status == 'TO_DO'),
        "in_progress": sum(1 for t in tasks if t.status == 'IN_PROGRESS'),
        "done": sum(1 for t in tasks if t.status == 'DONE'),
    }

    return jsonify(stats), 200