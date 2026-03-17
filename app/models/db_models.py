from datetime import datetime, timezone

from app.extensions import db


def _utc_now():
    return datetime.now(timezone.utc)


class usuario_schema(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(120), nullable=False)
    fecha_visita = db.Column(db.DateTime, nullable=False, default=_utc_now)


class ejercicios_schema(db.Model):
    __tablename__ = "ejercicios"

    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    ecuacion = db.Column(db.String(255), nullable=False)
    ecuacion_normalizada = db.Column(db.String(255), nullable=True)
    x1 = db.Column(db.String(120), nullable=True)
    x2 = db.Column(db.String(120), nullable=True)
    latex = db.Column(db.String(500), nullable=True)
    description = db.Column(db.String(255), nullable=False)
    creado_en = db.Column(db.DateTime, nullable=False, default=_utc_now)
