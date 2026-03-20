# Guía de Despliegue en Azure

Esta guía documenta el proceso completo para desplegar la aplicación **Entregable 5** en Microsoft Azure, utilizando Azure Container Registry (ACR), Azure Database for PostgreSQL y Azure Container Apps.

---

## Índice

1. [Configuración Inicial](#1-configuración-inicial)
2. [Creación del Azure Container Registry (ACR)](#2-creación-del-azure-container-registry-acr)
3. [Subir Imagen Docker a ACR](#3-subir-imagen-docker-a-acr)
4. [Configuración del Proveedor PostgreSQL](#4-configuración-del-proveedor-postgresql)
5. [Creación de la Base de Datos PostgreSQL](#5-creación-de-la-base-de-datos-postgresql)
6. [Creación de Azure Container Apps](#6-creación-de-azure-container-apps)
7. [Despliegue de la Imagen](#7-despliegue-de-la-imagen)
8. [Configuración de Variables de Entorno](#8-configuración-de-variables-de-entorno)

---

## 1. Configuración Inicial

### Parámetros del Proyecto

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `resource-group` | `rg-entregable4` | Grupo de recursos de Azure |
| `acr-name` | `acrentregable5op` | Nombre del Container Registry |
| `location` | `eastus2` | Región principal de despliegue |
| `db-server-name` | `entregable5db` | Nombre del servidor PostgreSQL |
| `db-name` | `entregable5_db` | Nombre de la base de datos |

---

## 2. Creación del Azure Container Registry (ACR)

El ACR es un registro privado de Docker para almacenar y administrar las imágenes de contenedor.

### Comando

```bash
az acr create \
  --resource-group rg-entregable4 \
  --name acrentregable5op \
  --sku Basic \
  --location eastus2 \
  --admin-enabled true
```

### Parámetros del Comando

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `--resource-group` | `rg-entregable4` | Grupo de recursos donde se creará el ACR |
| `--name` | `acrentregable5op` | Nombre único del registro (solo letras minúsculas y números) |
| `--sku` | `Basic` | Nivel de servicio (Basic, Standard, Premium) |
| `--location` | `eastus2` | Región de Azure |
| `--admin-enabled` | `true` | Habilita el usuario administrador para autenticación |

### Resultado Esperado

| Propiedad | Valor |
|-----------|-------|
| Login Server | `acrentregable5op.azurecr.io` |
| SKU | Basic |
| Estado | Succeeded |
| Acceso Público | Enabled |

---

## 3. Subir Imagen Docker a ACR

### 3.1 Autenticación en ACR

Inicia sesión en el registro de contenedores para poder subir imágenes.

```bash
az acr login --name acrentregable5op
```

> **Nota:** Este comando configura Docker para autenticarse con el ACR usando las credenciales de Azure CLI.

### 3.2 Etiquetar la Imagen

Prepara la imagen local con el nombre completo del registro.

```bash
docker tag entregable5-app acrentregable5op.azurecr.io/entregable5-app:v1
```

| Componente | Valor | Descripción |
|------------|-------|-------------|
| Imagen local | `entregable5-app` | Nombre de la imagen construida localmente |
| Registry | `acrentregable5op.azurecr.io` | URL del ACR |
| Repositorio | `entregable5-app` | Nombre del repositorio en ACR |
| Tag | `v1` | Versión de la imagen |

### 3.3 Subir la Imagen

Carga la imagen etiquetada al registro de Azure.

```bash
docker push acrentregable5op.azurecr.io/entregable5-app:v1
```

### Resultado de la Imagen Subida

| Propiedad | Valor |
|-----------|-------|
| Registry | `acrentregable5op.azurecr.io` |
| Repositorio | `entregable5-app` |
| Tag | `v1` |
| Digest | `sha256:a8136810ed85d4644a3e0bec991a8a9e1e05f351fe9f87711d21186fd4736bc8` |

---

## 4. Configuración del Proveedor PostgreSQL

Antes de crear recursos de PostgreSQL, es necesario registrar el proveedor en la suscripción.

### 4.1 Verificar Estado del Proveedor

```bash
az provider show --namespace Microsoft.DBforPostgreSQL --query registrationState -o tsv
```

> **Salida esperada:** `Registered` o `NotRegistered`

### 4.2 Registrar el Proveedor

Si no está registrado, ejecutar:

```bash
az provider register --namespace Microsoft.DBforPostgreSQL
```

> **Nota:** El registro puede tardar varios minutos en completarse.

---

## 5. Creación de la Base de Datos PostgreSQL

### 5.1 Crear el Servidor Flexible

```bash
az postgres flexible-server create \
  --name entregable5db \
  --resource-group rg-entregable4 \
  --location westus3 \
  --admin-user entregable5_user \
  --admin-password "entregable5_pass" \
  --sku-name Standard_B1ms \
  --tier Burstable
```

### Parámetros del Servidor

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `--name` | `entregable5db` | Nombre del servidor PostgreSQL |
| `--resource-group` | `rg-entregable4` | Grupo de recursos |
| `--location` | `westus3` | Región del servidor |
| `--admin-user` | `entregable5_user` | Usuario administrador |
| `--admin-password` | `entregable5_pass` | Contraseña del administrador |
| `--sku-name` | `Standard_B1ms` | Tamaño de la instancia |
| `--tier` | `Burstable` | Nivel de rendimiento (económico) |

### Información de Conexión

| Propiedad | Valor |
|-----------|-------|
| Host | `entregable5db.postgres.database.azure.com` |
| Puerto | `5432` |
| Usuario | `entregable5_user` |
| Versión | `18` |
| Connection String | `postgresql://entregable5_user:entregable5_pass@entregable5db.postgres.database.azure.com/postgres?sslmode=require` |

### 5.2 Configurar Reglas de Firewall

Permite el acceso desde una IP específica.

```bash
az postgres flexible-server firewall-rule create \
  --resource-group rg-entregable4 \
  --name entregable5db \
  --rule-name permitir-mi-ip \
  --start-ip-address X.X.X.X \
  --end-ip-address X.X.X.X
```

> **Importante:** Reemplazar `X.X.X.X` con tu dirección IP pública.

### 5.3 Crear la Base de Datos

#### Opción A: Usando psql

1. Conectar al servidor:

```bash
psql "host=entregable5db.postgres.database.azure.com port=5432 dbname=postgres user=entregable5_user password=entregable5_pass sslmode=require"
```

2. Crear la base de datos:

```sql
CREATE DATABASE entregable5_db;
```

#### Opción B: Usando Azure CLI

```bash
az postgres flexible-server db create \
  --server-name entregable5db \
  --resource-group rg-entregable4 \
  --database-name entregable5_db
```

### Resultado de la Base de Datos

| Propiedad | Valor |
|-----------|-------|
| Nombre | `entregable5_db` |
| Charset | `UTF8` |
| Collation | `en_US.utf8` |

---

## 6. Creación de Azure Container Apps

### 6.1 Registrar el Proveedor de Log Analytics

```bash
az provider register --namespace Microsoft.OperationalInsights --wait
```

### 6.2 Verificar el Registro

```bash
az provider show --namespace Microsoft.OperationalInsights --query registrationState -o tsv
```

> **Salida esperada:** `Registered`

### 6.3 Crear el Entorno de Container Apps

El entorno proporciona un contexto seguro para ejecutar las aplicaciones.

```bash
az containerapp env create \
  --name my-envuno \
  --resource-group rg-entregable4 \
  --location eastus2
```

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `--name` | `my-envuno` | Nombre del entorno |
| `--resource-group` | `rg-entregable4` | Grupo de recursos |
| `--location` | `eastus2` | Región de despliegue |

### 6.4 Obtener Credenciales del ACR

```bash
az acr credential show -n acrentregable5op
```

| Credencial | Valor |
|------------|-------|
| Username | `acrentregable5op` |
| Password | *(generado automáticamente)* |

---

## 7. Despliegue de la Imagen

Crea la aplicación de contenedor con la imagen del ACR.

```bash
az containerapp create \
  --name entregable5-app \
  --resource-group rg-entregable4 \
  --environment my-envuno \
  --image acrentregable5op.azurecr.io/entregable5:v1 \
  --target-port 5000 \
  --ingress external \
  --registry-server acrentregable5op.azurecr.io \
  --registry-username acrentregable5op \
  --registry-password $(az acr credential show -n acrentregable5op --query "passwords[0].value" -o tsv)
```

### Parámetros del Despliegue

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `--name` | `entregable5-app` | Nombre de la aplicación |
| `--environment` | `my-envuno` | Entorno de Container Apps |
| `--image` | `acrentregable5op.azurecr.io/entregable5:v1` | Imagen a desplegar |
| `--target-port` | `5000` | Puerto interno de la aplicación |
| `--ingress` | `external` | Permite acceso público |
| `--registry-server` | `acrentregable5op.azurecr.io` | URL del registro |

---

## 8. Configuración de Variables de Entorno

### 8.1 Actualizar Variables de la Aplicación

```bash
az containerapp update \
  --name entregable5-app \
  --resource-group rg-entregable4 \
  --image acrentregable5op.azurecr.io/entregable5-app:v1 \
  --set-env-vars \
    INLOCAL=entregable5 \
    DB_HOST=entregable5db.postgres.database.azure.com \
    DB_USER=entregable5_user \
    DB_PASSWORD=entregable5_pass \
    DB_NAME=entregable5_db \
    DB_PORT=5432 \
    DB_SSLMODE=require
```

### Variables de Entorno Configuradas

| Variable | Valor | Descripción |
|----------|-------|-------------|
| `INLOCAL` | `entregable5` | Identificador del entorno |
| `DB_HOST` | `entregable5db.postgres.database.azure.com` | Host de la base de datos |
| `DB_USER` | `entregable5_user` | Usuario de la base de datos |
| `DB_PASSWORD` | `entregable5_pass` | Contraseña de la base de datos |
| `DB_NAME` | `entregable5_db` | Nombre de la base de datos |
| `DB_PORT` | `5432` | Puerto de PostgreSQL |
| `DB_SSLMODE` | `require` | Modo SSL (requerido en Azure) |

### 8.2 Permitir Acceso desde Servicios de Azure

Para que Container Apps pueda conectarse a PostgreSQL:

```bash
az postgres flexible-server firewall-rule create \
  --resource-group rg-entregable4 \
  --name entregable5db \
  --rule-name AllowAzureServices \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 0.0.0.0
```

> **Nota:** Esta regla permite el acceso desde cualquier servicio de Azure.

---

## Resumen de Recursos Creados

| Recurso | Nombre | Tipo |
|---------|--------|------|
| Container Registry | `acrentregable5op` | Azure Container Registry |
| Servidor PostgreSQL | `entregable5db` | Azure Database for PostgreSQL |
| Base de Datos | `entregable5_db` | PostgreSQL Database |
| Entorno | `my-envuno` | Container Apps Environment |
| Aplicación | `entregable5-app` | Azure Container App |

---

## URLs de Acceso

| Servicio | URL |
|----------|-----|
| ACR Login Server | `acrentregable5op.azurecr.io` |
| PostgreSQL Host | `entregable5db.postgres.database.azure.com` |
| Aplicación | *(generada al crear el Container App)* |