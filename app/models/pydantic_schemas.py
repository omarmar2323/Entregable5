from pydantic import BaseModel


class usuarios_schema(BaseModel):
    id: int
    usuario: str
    fecha_visita: str


class ejercicios_schema(BaseModel):
    id: int
    id_usuario: int
    x1: str | None = None
    x2: str | None = None
    description: str
    ecuacion: str
