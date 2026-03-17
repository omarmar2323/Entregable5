FROM python:3.12-slim

# Crear grupo y usuario no-root
RUN groupadd --gid 1000 entregable \
    && useradd --uid 1000 --gid entregable --shell /bin/bash --create-home entregable

WORKDIR /app

# Instalar dependencias como root
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar archivos y asignar permisos al usuario entregable
COPY --chown=entregable:entregable . .

# Cambiar al usuario no-root
USER entregable

EXPOSE 5000

ENV FLASK_APP=app/main.py

CMD ["python", "app/main.py"]
