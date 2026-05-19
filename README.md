# Fondos App - API de Gestión de Inversiones

API REST para que los clientes gestionen sus fondos de inversión de forma autónoma. Permite suscribirse a fondos, cancelar suscripciones y consultar el historial de transacciones.

## Stack

- **Python 3.12** + **FastAPI**
- **MongoDB Atlas** (NoSQL)
- **Motor** (driver async para MongoDB)
- **JWT** para autenticación
- **AWS** (ECS Fargate, SES, SNS, Secrets Manager)

## Requisitos previos

- Python 3.12+
- Cuenta en MongoDB Atlas (cluster creado, usuario configurado)
- AWS CLI configurado (solo para notificaciones y despliegue)

## Setup local

```bash
# Clonar y entrar al proyecto
cd funds-api

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu URI de Atlas y un JWT secret
```


## Ejecutar

```bash
uvicorn app.main:app --reload --port 8000
```

La API queda disponible en `http://localhost:8000`

Documentación interactiva (Swagger): `http://localhost:8000/docs`

## Endpoints

### Auth
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/register` | Registrar cliente (saldo inicial COP $500.000) |
| POST | `/api/auth/login` | Login, retorna JWT |

### Fondos (requieren token)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/funds/` | Listar fondos disponibles |
| POST | `/api/funds/{fund_id}/subscribe` | Suscribirse a un fondo |
| POST | `/api/funds/{fund_id}/cancel` | Cancelar suscripción |

### Transacciones (requieren token)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/transactions/` | Historial de transacciones |

### Health
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/health` | Health check |

## Ejemplo de uso

```bash
# Registrar
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Juan Perez",
    "email": "juan@email.com",
    "telefono": "+573001234567",
    "password": "miPassword123",
    "preferencia_notificacion": "email"
  }'

# Respuesta: {"access_token": "eyJ...", "token_type": "bearer"}

# Suscribirse a un fondo (usar el token obtenido)
curl -X POST http://localhost:8000/api/funds/1/subscribe \
  -H "Authorization: Bearer eyJ..."

# Ver historial
curl http://localhost:8000/api/transactions/ \
  -H "Authorization: Bearer eyJ..."
```

## Tests

```bash
pytest -v
```

## Modelo de datos (MongoDB)

### Colección `funds`
```json
{
  "_id": "1",
  "nombre": "FPV_BTG_PACTUAL_RECAUDADORA",
  "monto_minimo": 75000,
  "categoria": "FPV"
}
```

### Colección `clients`
```json
{
  "_id": "ObjectId",
  "nombre": "Juan Perez",
  "email": "juan@email.com",
  "telefono": "+573001234567",
  "password_hash": "$2b$12...",
  "saldo": 500000.0,
  "preferencia_notificacion": "email",
  "role": "client",
  "fondos_suscritos": ["1", "3"]
}
```

### Colección `transactions`
```json
{
  "_id": "uuid-v4",
  "client_id": "ObjectId",
  "fund_id": "1",
  "fund_name": "FPV_BTG_PACTUAL_RECAUDADORA",
  "tipo": "apertura",
  "monto": 75000,
  "fecha": "2025-06-20T10:30:00Z"
}
```

## Reglas de negocio

- Saldo inicial de cada cliente: **COP $500.000**
- No se puede suscribir si el saldo es menor al monto mínimo del fondo
- Al cancelar, el monto mínimo se devuelve al saldo
- No se permite doble suscripción al mismo fondo
- Se envía notificación (email o SMS) al suscribirse

## Seguridad

- **Autenticación:** JWT con bcrypt para passwords
- **Autorización:** Middleware que valida token en cada request protegido
- **Roles:** `client` y `admin` (extensible)
- **Encriptación:** TLS obligatorio en Atlas, passwords hasheados con bcrypt
- **Secretos:** Variables de entorno (nunca en código). En producción van en AWS Secrets Manager

## Despliegue en AWS

### Pre-requisitos
- AWS CLI configurado
- Docker instalado
- Repositorio ECR creado

### Pasos

```bash
# 1. Build de la imagen
docker build -t funds-api .

# 2. Push a ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
docker tag funds-api:latest <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/funds-api:latest
docker push <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/funds-api:latest

# 3. Desplegar con CloudFormation
aws cloudformation deploy \
  --template-file infrastructure/cloudformation.yaml \
  --stack-name funds-api \
  --parameter-overrides \
    MongoDBUri="mongodb+srv://user:pass@cluster.mongodb.net/funds_db" \
    JWTSecret="un-secret-seguro" \
    DockerImage="<ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/funds-api:latest" \
  --capabilities CAPABILITY_IAM
```

### Qué despliega el template

- VPC con 2 subnets públicas
- Application Load Balancer
- ECS Fargate (2 tasks)
- Secrets Manager (MongoDB URI + JWT secret)
- CloudWatch Logs
- IAM roles con permisos para SES y SNS

## Estructura del proyecto

```
funds-api/
├── app/
│   ├── main.py              # Entrypoint FastAPI
│   ├── config.py            # Settings desde .env
│   ├── database.py          # Conexión a MongoDB Atlas
│   ├── seed.py              # Datos iniciales de fondos
│   ├── auth/
│   │   ├── jwt_handler.py   # Creación y validación de tokens
│   │   └── dependencies.py  # Dependencias de auth para rutas
│   ├── models/              # Entidades de dominio
│   ├── schemas/             # DTOs (request/response)
│   ├── repositories/        # Acceso a datos (MongoDB)
│   ├── services/            # Lógica de negocio
│   ├── routes/              # Endpoints HTTP
│   └── exceptions/          # Errores custom + handlers
├── tests/
├── infrastructure/
│   └── cloudformation.yaml
├── Dockerfile
├── requirements.txt
└── .env.example
```
