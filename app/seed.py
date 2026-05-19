from app.database import get_db

# Datos de los fondos segun especificacion
FUNDS_DATA = [
    {"_id": "1", "nombre": "FPV_BTG_PACTUAL_RECAUDADORA", "monto_minimo": 75000, "categoria": "FPV"},
    {"_id": "2", "nombre": "FPV_BTG_PACTUAL_ECOPETROL", "monto_minimo": 125000, "categoria": "FPV"},
    {"_id": "3", "nombre": "DEUDAPRIVADA", "monto_minimo": 50000, "categoria": "FIC"},
    {"_id": "4", "nombre": "FDO-ACCIONES", "monto_minimo": 250000, "categoria": "FIC"},
    {"_id": "5", "nombre": "FPV_BTG_PACTUAL_DINAMICA", "monto_minimo": 100000, "categoria": "FPV"},
]


async def seed_funds():
    """Inserta los fondos si la coleccion esta vacia. Idempotente."""
    db = get_db()
    count = await db.funds.count_documents({})
    if count == 0:
        await db.funds.insert_many(FUNDS_DATA)
