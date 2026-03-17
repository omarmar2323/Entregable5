from datetime import datetime, timezone

from flask import Blueprint, jsonify, redirect, render_template, request, url_for
from sqlalchemy import text

from app.extensions import db
from app.models.db_models import ejercicios_schema, usuario_schema
from app.services.equation_service import solve_equation


web_blueprint = Blueprint("web_blueprint", __name__)


def _get_or_create_usuario(nombre: str) -> usuario_schema:
    nombre_normalizado = nombre.strip() if nombre and nombre.strip() else "anonimo"
    usuario = usuario_schema.query.filter_by(usuario=nombre_normalizado).first()

    if usuario is None:
        usuario = usuario_schema(usuario=nombre_normalizado, fecha_visita=datetime.now(timezone.utc))
        db.session.add(usuario)
    else:
        usuario.fecha_visita = datetime.now(timezone.utc)

    db.session.commit()
    return usuario


@web_blueprint.route("/", methods=["GET"])
def index_view():
    """
    Pagina de inicio
    ---
    tags:
      - Web
    responses:
      200:
        description: Retorna la pagina HTML de bienvenida con formulario de usuario
    """
    return render_template("index.html")


@web_blueprint.route("/start", methods=["POST"])
def start_view():
    """
    Inicia sesion de usuario
    ---
    tags:
      - Web
    parameters:
      - name: usuario
        in: formData
        type: string
        required: false
        description: Nombre del usuario (por defecto anonimo)
    responses:
      302:
        description: Redirecciona a la pagina del solver
    """
    nombre = request.form.get("usuario", "anonimo")
    nombre = nombre.strip() if nombre else "anonimo"
    if not nombre:
        nombre = "anonimo"

    _get_or_create_usuario(nombre)
    return redirect(url_for("web_blueprint.solver_view", nombre=nombre))


@web_blueprint.route("/solver/<nombre>", methods=["GET"])
def solver_view(nombre: str):
    """
    Pagina del solver de ecuaciones
    ---
    tags:
      - Web
    parameters:
      - name: nombre
        in: path
        type: string
        required: true
        description: Nombre del usuario
    responses:
      200:
        description: Retorna la pagina HTML del solver con el historial de ejercicios
    """
    usuario = _get_or_create_usuario(nombre)
    ejercicios = (
        ejercicios_schema.query.filter_by(id_usuario=usuario.id)
        .order_by(ejercicios_schema.creado_en.desc())
        .all()
    )

    return render_template(
        "solver.html",
        usuario=usuario,
        ejercicios=ejercicios,
    )


@web_blueprint.route("/find", methods=["POST"])
def find_view():
    """
    Resuelve una ecuacion polinomial
    ---
    tags:
      - Solver
    consumes:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - equation
          properties:
            equation:
              type: string
              description: Ecuacion a resolver (ej. x^2 + 2x + 1 = 0)
              example: "x^2 - 4 = 0"
            usuario:
              type: string
              description: Nombre del usuario
              example: "anonimo"
    responses:
      200:
        description: Ecuacion resuelta exitosamente
        schema:
          type: object
          properties:
            usuario:
              type: string
            equation:
              type: string
            x1:
              type: string
            x2:
              type: string
            description:
              type: string
            latex:
              type: string
            source:
              type: string
      400:
        description: Ecuacion vacia o invalida
    """
    payload = request.get_json(silent=True) or request.form
    ecuacion = payload.get("equation", "")
    nombre = payload.get("usuario", "anonimo")

    if not ecuacion:
        return jsonify({"message": "ecuacion inconsistente"}), 400

    usuario = _get_or_create_usuario(nombre)

    resultado = solve_equation(ecuacion)

    if resultado["status"] in {"ok", "inconsistent", "out_of_scope", "error"}:
        exercise_found = ejercicios_schema.query.filter_by(
            id_usuario=usuario.id,
            ecuacion_normalizada=resultado["normalized"],
        ).first()

        if exercise_found:
            return jsonify(
                {
                    "usuario": usuario.usuario,
                    "equation": exercise_found.ecuacion,
                    "x1": exercise_found.x1,
                    "x2": exercise_found.x2,
                    "description": exercise_found.description,
                    "latex": exercise_found.latex or resultado["latex"],
                    "source": "database",
                }
            )

    if resultado["status"] == "ok":
        nuevo_ejercicio = ejercicios_schema(
            id_usuario=usuario.id,
            ecuacion=resultado["original"],
            ecuacion_normalizada=resultado["normalized"],
            x1=resultado["x1"],
            x2=resultado["x2"],
            latex=resultado["latex"],
            description=resultado["description"],
        )
        db.session.add(nuevo_ejercicio)
        db.session.commit()

    return jsonify(
        {
            "usuario": usuario.usuario,
            "equation": resultado["original"],
            "x1": resultado["x1"],
            "x2": resultado["x2"],
            "description": resultado["description"],
            "latex": resultado["latex"],
            "source": "solver",
        }
    )


@web_blueprint.route("/health", methods=["GET"])
def health_view():
    """
    Verifica el estado de la conexion a la base de datos
    ---
    tags:
      - Health
    responses:
      200:
        description: Conexion a base de datos exitosa
        schema:
          type: object
          properties:
            message:
              type: string
              example: "base de datos ok"
      500:
        description: Error de conexion a base de datos
        schema:
          type: object
          properties:
            message:
              type: string
              example: "error al verificar conexion de base de datos"
    """
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"message": "base de datos ok"}), 200
    except Exception:
        return jsonify({"message": "error al verificar conexion de base de datos"}), 500
