# Cursor Agents Configuration

Este archivo define las reglas, responsabilidades y estándares que deben seguir
los agentes de Cursor para el desarrollo del proyecto.

---

## 🔹 Reglas globales del proyecto

- Todo el código debe seguir **snake_case** para:
  - nombres de clases
  - variables
  - métodos
  - archivos y carpetas
- El proyecto debe usar **Python 3.12**
- Se debe trabajar siempre dentro de un **entorno virtual**
- El proyecto debe usar **Flask** como framework principal
- La documentación de la API debe realizarse con **Swagger**
- Se debe usar **pytest** para pruebas automatizadas
- El proyecto debe tener **control de versiones con Git**
- La arquitectura debe ser **Modular**
- Los esquemas de base de datos deben estar con **Pydantic**
---

## 🤖 Agent: project_initializer

**Responsabilidad:**
Inicializar la estructura base del proyecto.

**Tareas:**
- Crear entorno virtual con Python 3.12
- Activar el entorno virtual
- Crear archivo `requirements.txt`
- Inicializar repositorio Git (`git init`)
- Crear `.gitignore` para Python
- Crear estructura base de carpetas

**Estructura esperada:**
Se debe manejar una estuctura modular:

project_root/
│── app/
│ ├── main.py
│── tests/
│── requirements.txt
│── .gitignore
│── README.md
|── .env
|── Dockerfile
|── .dockerignore



