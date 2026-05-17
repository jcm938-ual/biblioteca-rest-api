# API REST básica con FastAPI y MySQL

API REST desarrollada con FastAPI y MySQL para la gestión de una biblioteca.  
La API permite consultar libros, crear libros, actualizar información, eliminar libros y gestionar préstamos y devoluciones de ejemplares.
También proporciona endpoints base como `health` para verificar el estado de la API y documentación automática mediante Swagger UI.

## Arquitectura

```mermaid
flowchart LR

fastapi["🐍 FastAPI (8000)<br/>Uvicorn"]
mysql["🗄️ MySQL 8"]

fastapi -->|SQL| mysql
```

Dos servicios Docker:
| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| `mysql`  | 3306   | Base de datos MySQL 8.0 con persistencia local |
| `python` | 8000   | API FastAPI + Uvicorn |

## Estructura del proyecto

```
api/
├── main.py              # Punto de entrada FastAPI
├── database.py          # Pool de conexiones MySQL
├── models.py            # Modelos Pydantic
└── routes/
    └──  base.py          # GET / y GET /health
    └── books.py          # Endpoints de libros y préstamos
setup-environment/
├── docker-compose.yml
├── .env.example          # Ejemplo de variables de entorno
├── Dockerfile           # Imagen para la API
├── requirements.txt     # Dependencias de la API
data/
└── mysql-data/          # Volumen local MySQL (persistencia)
```

## Endpoints de la API

### Base
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Bienvenida con enlaces HATEOAS |
| GET | `/health` | Health check |
| GET | `/docs` | Documentación Swagger UI |
| GET | `/redoc` | Documentación ReDoc |

## Gestión de libros

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/books` | Obtener lista de libros |
| GET | `/books/{book_id}` | Obtener un libro concreto |
| POST | `/books` | Crear un nuevo libro |
| PUT | `/books/{book_id}` | Actualizar un libro |
| DELETE | `/books/{book_id}` | Eliminar un libro |

## Gestión de préstamos

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/books/loans` | Crear un préstamo |
| POST | `/books/loans/return` | Registrar devolución |



## Puesta en marcha
```json
[
  {
    "titulo": "El Quijote",
    "autor": "Miguel de Cervantes",
    "editorial": "Editorial A",
    "publicadoEn": 1605,
    "categoria": "Ficción",
    "id": 1
  }
]
```

---

## GET /books/{book_id}

### Petición

```http
GET /books/1
```

### Respuesta

```json
{
  "titulo": "El Quijote",
  "autor": "Miguel de Cervantes",
  "editorial": "Editorial A",
  "publicadoEn": 1605,
  "categoria": "Ficción",
  "id": 1
}
```

---

## POST /books

### Petición

```json
{
  "titulo": "Rootkits & Bootkits",
  "autor": "Alex Matrosov",
  "editorial": "No Starch Press",
  "publicadoEn": 2019,
  "categoria": "Tecnología"
}
```

### Respuesta

```json
{
  "titulo": "Rootkits & Bootkits",
  "autor": "Alex Matrosov",
  "editorial": "No Starch Press",
  "publicadoEn": 2019,
  "categoria": "Tecnología",
  "id": 12
}
```

---

## PUT /books/{book_id}

### Petición

```http
PUT /books/12
```

```json
{
  "titulo": "Rootkits & Bootkits Updated",
  "autor": "Alex Matrosov",
  "editorial": "No Starch Press",
  "publicadoEn": 2020,
  "categoria": "Tecnología"
}
```

### Respuesta

```json
{
  "titulo": "Rootkits & Bootkits Updated",
  "autor": "Alex Matrosov",
  "editorial": "No Starch Press",
  "publicadoEn": 2020,
  "categoria": "Tecnología",
  "id": 12
}
```

---

## DELETE /books/{book_id}

### Petición

```http
DELETE /books/12
```

### Respuesta

```text
204 No Content
```

---

## POST /books/loans

### Petición

```json
{
  "idUsuario": 1,
  "numeroInventario": "INV011"
}
```

### Respuesta

```json
{
  "message": "Préstamo creado correctamente."
}
```

---

## POST /books/loans/return

### Petición

```json
{
  "idUsuario": 1,
  "numeroInventario": "INV011"
}
```

### Respuesta

```json
{
  "message": "Libro devuelto correctamente."
}
```


### Requisitos previos
- Docker y Docker Compose

### 1. Variables de entorno

Crea el archivo `setup-environment/.env` (toma como base `setup-environment/.env.example`):

```env
MYSQL_ROOT_PASSWORD=<rootpassword>
MYSQL_DATABASE=<PrestamosBiblioteca>
MYSQL_USER=<biblioteca>
MYSQL_PASSWORD=<biblioteca123>
```

### 2. Arrancar los servicios

```bash
cd setup-environment
docker-compose up --build -d
```

### 3. Verificar estado

```bash
docker-compose ps
docker-compose logs -f python   # logs de la API
```

**NOTA**

> Puedes usar Docker Desktop para gestionar los contenedores y volúmenes de forma visual.
> 
> El contenedor `python` contiene un servidor Uvicorn en modo de desarrollo, por lo que se reiniciará automáticamente al detectar cambios en el código fuente. Esto facilita el desarrollo iterativo sin necesidad de reconstruir la imagen cada vez.

### 4. Acceder a los servicios

| Servicio | URL |
|----------|-----|
| API | http://localhost:8000 |
| Documentación Swagger | http://localhost:8000/docs |
| Documentación ReDoc | http://localhost:8000/redoc |

## Comandos útiles

```bash
# Parar servicios
docker-compose down

# Reiniciar solo la API
docker-compose restart python

# Entrar al contenedor de la API
docker exec -it $(docker-compose ps -q python) /bin/sh

# Acceder a MySQL
docker exec -it mysql mysql -u root -p
```

## Dependencias principales

**API** (`requirements.txt`):
- `fastapi` — framework web
- `uvicorn` — servidor ASGI
- `mysql-connector-python` — driver MySQL
- `dotenv` — carga de variables de entorno
- `pydantic` — validación de datos
- `pytz` — manejo de zonas horarias

# Funcionamiento general

La API recibe peticiones HTTP desde Swagger UI o cualquier cliente REST.

Cada endpoint ejecuta consultas SQL sobre MySQL y devuelve respuestas en formato JSON.

FastAPI se encarga de:
- validar datos
- gestionar rutas
- generar documentación automática
- serializar respuestas JSON

Docker Compose permite ejecutar la API y MySQL de forma conjunta.

## Licencia

Este proyecto está licenciado bajo la Licencia CC BY-NC-ND 4.0. Esto significa que puedes compartir el proyecto siempre que cites al autor, no lo uses para fines comerciales y no realices obras derivadas.
