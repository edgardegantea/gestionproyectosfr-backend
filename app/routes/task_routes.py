from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.task import Task
from app.models.project import Project

task_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

# CREATE: Crear una nueva tarea dentro de un proyecto
@task_bp.route('/<int:project_id>', methods=['POST'])
@jwt_required()
def create_task(project_id):
    current_user_id = get_jwt_identity()
    project = Project.query.get_or_404(project_id)

    # Validar que el usuario sea el dueño del proyecto (regla básica de negocio)
    if str(project.owner_id) != str(current_user_id):
        return jsonify({"msg": "No tienes permiso para agregar tareas a este proyecto"}), 403

    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({"msg": "El título de la tarea es obligatorio"}), 400

    new_task = Task(
        title=data['title'],
        description=data.get('description', ''),
        status=data.get('status', 'TO_DO'),
        priority=data.get('priority', 'MEDIUM'),
        project_id=project.id,
        assignee_id=data.get('assignee_id') # Puede venir vacío si aún no se asigna
    )

    db.session.add(new_task)
    db.session.commit()

    return jsonify({
        "msg": "Tarea creada exitosamente", 
        "task": {"id": new_task.id, "title": new_task.title}
    }), 201

# READ: Obtener todas las tareas de un proyecto específico
@task_bp.route('/project/<int:project_id>', methods=['GET'])
@jwt_required()
def get_tasks(project_id):
    tasks = Task.query.filter_by(project_id=project_id).all()
    
    result = []
    for t in tasks:
        result.append({
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "status": t.status,
            "priority": t.priority,
            "assignee_id": t.assignee_id
        })

    return jsonify(result), 200

# UPDATE: Actualizar el estado, prioridad o asignado de una tarea
@task_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()

    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = data['status']
    if 'priority' in data:
        task.priority = data['priority']
    if 'assignee_id' in data:
        task.assignee_id = data['assignee_id']

    db.session.commit()
    return jsonify({"msg": "Tarea actualizada correctamente"}), 200

# DELETE: Eliminar una tarea
@task_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    db.session.delete(task)
    db.session.commit()
    return jsonify({"msg": "Tarea eliminada"}), 200