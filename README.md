# Entregable 5 - Solver de Ecuaciones Polinomiales

Aplicación web desarrollada con **Flask** para resolver ecuaciones polinomiales de hasta segundo grado, utilizando matemática simbólica con **SymPy** y **NumPy**.

---

## Descripción del Proyecto

Esta aplicación permite:

- Resolver ecuaciones de la forma `f(x) = 0` donde `f(x)` es un polinomio de grado máximo 2.
- Almacenar los ejercicios resueltos en una base de datos **PostgreSQL**.
- Mostrar resultados en formato **LaTeX** para mejor visualización matemática.
- Gestionar usuarios y su historial de ejercicios.

### Características principales

| Característica | Descripción |
|----------------|-------------|
| Resolución de ecuaciones | Ecuaciones lineales y cuadráticas, incluyendo raíces complejas |
| Validación de entrada | Detecta expresiones incompletas (sin signo `=`) |
| Visualización LaTeX | Resultados renderizados con MathJax |
| Persistencia | Almacenamiento en PostgreSQL de usuarios y ejercicios |
| Detección de duplicados | Evita recalcular ecuaciones equivalentes |
| Interfaz web | Bootstrap 5 con diseño en tonos verdes |
| API documentada | Swagger/OpenAPI integrado |
| Contenedorización | Docker y docker-compose (usuario no-root) |
| Pruebas | Pytest con 35 tests unitarios |

---

## Estructura del Proyecto

```
project_root/
├── app/
│   ├── __init__.py          # Factory de la aplicación Flask
│   ├── main.py               # Punto de entrada
│   ├── config_loader.py      # Carga de configuración (.env o settingsDB.json)
│   ├── extensions.py         # Extensiones (SQLAlchemy)
│   ├── models/
│   │   ├── db_models.py      # Modelos SQLAlchemy
│   │   └── pydantic_schemas.py # Esquemas Pydantic
│   ├── routes/
│   │   └── web_routes.py     # Endpoints de la aplicación
│   ├── services/
│   │   └── equation_service.py # Lógica de resolución de ecuaciones
│   ├── static/
│   │   └── css/style.css     # Estilos personalizados
│   └── templates/
│       ├── base.html         # Template base Jinja2
│       ├── index.html        # Página de inicio
│       └── solver.html       # Página del solver
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Fixtures de pytest
│   ├── test_equation_service.py
│   └── test_routes.py
├── .env                      # Variables de entorno
├── .gitignore
├── .dockerignore
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── settingsDB.json           # Configuración alternativa de BD
└── README.md
```

---

## Requisitos Previos

- **Python 3.12** o superior
- **Docker** y **Docker Compose** (para despliegue con contenedores)
- **Git**

---

## Configuración e Instalación

### Opción 1: Instalación Local (sin Docker)

#### 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd Entregable5
```

#### 2. Crear y activar entorno virtual

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

#### 4. Configurar la base de datos

Crear una base de datos PostgreSQL manualmente o usando Docker:

```bash
docker run -d \
  --name entregable5_postgres \
  -e POSTGRES_DB=entregable5_db \
  -e POSTGRES_USER=entregable5_user \
  -e POSTGRES_PASSWORD=entregable5_pass \
  -p 5432:5432 \
  postgres:16
```

#### 5. Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```env
INLOCAL=entregable5
DB_HOST=localhost
DB_PORT=5432
DB_NAME=entregable5_db
DB_USER=entregable5_user
DB_PASSWORD=entregable5_pass
FLASK_ENV=development
FLASK_DEBUG=1
```

> **Nota:** Si `INLOCAL=entregable5` está presente, se usan las variables del `.env`. De lo contrario, se carga la configuración desde `settingsDB.json`.

#### 6. Ejecutar la aplicación

```bash
python app/main.py
```

La aplicación estará disponible en: `http://localhost:5000`

---

### Opción 2: Despliegue con Docker Compose (Recomendado)

#### 1. Construir y levantar los servicios

```bash
docker-compose up -d --build
```

Este comando:
- Construye la imagen de la aplicación desde el `Dockerfile`
- Levanta un contenedor de PostgreSQL 16
- Conecta ambos servicios
- Las tablas se crean automáticamente al iniciar

#### 2. Verificar el estado

- **Aplicación:** `http://localhost:5000`
- **Health check:** `http://localhost:5000/health`
- **Swagger UI:** `http://localhost:5000/apidocs`

#### 3. Detener los servicios

```bash
docker-compose down
```

Para eliminar también los volúmenes (datos de BD):
```bash
docker-compose down -v
```

---

## Uso de la Aplicación

### Flujo de Usuario

1. **Página de inicio (`/`)**: Ingresar nombre de usuario (opcional, por defecto "anónimo")
2. **Solver (`/solver/{nombre}`)**: Escribir ecuaciones y resolverlas
3. Ver historial de ejercicios resueltos con resultados en formato LaTeX
4. Botón **"Regresar"** para volver a la página de inicio

### Ejemplos de Ecuaciones Soportadas

| Entrada | Tipo | Resultado |
|---------|------|-----------|
| `x + 1 = 0` | Lineal | x₁ = -1 |
| `2x = 4` | Lineal | x₁ = 2 |
| `x^2 - 4 = 0` | Cuadrática | x₁ = 2, x₂ = -2 |
| `x*x + 2x + 1 = 0` | Cuadrática | x₁ = x₂ = -1 |
| `x^2 + 1 = 0` | Cuadrática (compleja) | x₁ = -i, x₂ = i |
| `x + 213 = 2x - 1` | Lineal (ambos lados) | x₁ = 214 |
| `x + 2` | Sin signo igual | Error: expresión incompleta |

### Mensajes de Resultado

- **"solucion unica"**: Ecuación lineal con una solución
- **"solucion de dos raices reales diferentes"**: Discriminante > 0
- **"solucion de dos raices reales iguales"**: Discriminante = 0
- **"solucion de dos raices imaginarias"**: Discriminante < 0
- **"expresion incompleta"**: Falta el signo `=` en la ecuación
- **"ecuacion inconsistente"**: a=0 y b=0
- **"ecuacion fuera de alcance"**: Grado > 2

---

## API Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Página de inicio |
| POST | `/start` | Procesa usuario e inicia sesión |
| GET | `/solver/{nombre}` | Página del solver para el usuario |
| POST | `/find` | Resuelve la ecuación |
| GET | `/health` | Verifica conexión a BD |
| GET | `/apidocs` | Documentación Swagger |

### Ejemplo de uso del endpoint `/find`

**Request:**
```bash
curl -X POST http://localhost:5000/find \
  -H "Content-Type: application/json" \
  -d '{"equation": "x^2 - 4 = 0", "usuario": "test"}'
```

**Response:**
```json
{
  "usuario": "test",
  "equation": "x^2 - 4 = 0",
  "x1": "2",
  "x2": "-2",
  "description": "solucion de dos raices reales diferentes",
  "latex": "x_1 = 2\\quad x_2 = -2",
  "source": "solver"
}
```

> **Nota:** El campo `equation` muestra la ecuación tal como el usuario la escribió. Internamente se usa una forma normalizada para detectar ecuaciones equivalentes.

---

## Pruebas

### Ejecutar todas las pruebas

```bash
pytest tests/ -v
```

### Ejecutar con cobertura

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## Tecnologías Utilizadas

- **Flask 3.1**: Framework web
- **Flask-SQLAlchemy**: ORM para PostgreSQL
- **Flasgger**: Documentación Swagger/OpenAPI
- **SymPy**: Matemática simbólica
- **NumPy**: Cálculos numéricos
- **Pydantic**: Validación de esquemas
- **PostgreSQL 16**: Base de datos
- **Bootstrap 5**: Framework CSS
- **MathJax**: Renderizado de LaTeX
- **Docker/Docker Compose**: Contenedorización
- **Pytest**: Pruebas unitarias

---

## Configuración de Base de Datos

### Carga de configuración

La aplicación verifica la variable de entorno `INLOCAL`:

1. Si `INLOCAL=entregable5` → Carga configuración desde `.env`
2. Si `INLOCAL` no existe o tiene otro valor → Carga desde `settingsDB.json`

### Esquema de la Base de Datos

**Tabla `usuarios`:**
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER (PK) | Identificador único |
| usuario | VARCHAR(120) | Nombre del usuario |
| fecha_visita | DATETIME | Última visita |

**Tabla `ejercicios`:**
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER (PK) | Identificador único |
| id_usuario | INTEGER (FK) | Referencia a usuarios |
| ecuacion | VARCHAR(255) | Ecuación original (como la escribió el usuario) |
| ecuacion_normalizada | VARCHAR(255) | Forma normalizada para detectar duplicados |
| x1 | VARCHAR(120) | Primera solución |
| x2 | VARCHAR(120) | Segunda solución |
| latex | VARCHAR(500) | Representación LaTeX del resultado |
| description | VARCHAR(255) | Tipo de solución |
| creado_en | DATETIME | Fecha de creación |

---

## Migraciones de Base de Datos

Si ya tienes una base de datos de una versión anterior, ejecuta las siguientes migraciones:

```sql
-- Agregar columna para ecuación normalizada (búsqueda de duplicados)
ALTER TABLE ejercicios ADD COLUMN IF NOT EXISTS ecuacion_normalizada VARCHAR(255);

-- Agregar columna para representación LaTeX
ALTER TABLE ejercicios ADD COLUMN IF NOT EXISTS latex VARCHAR(500);
```

---

## Licencia

Este proyecto es parte del Programa Avanzado de IA para Programar - Entregable 5.
