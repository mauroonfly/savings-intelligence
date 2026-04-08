from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import bigquery
from google.oauth2.credentials import Credentials
import subprocess
import time

app = FastAPI(title="Hackathon Savings API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_client = None

def get_gcloud_token():
    result = subprocess.run(
        ["gcloud", "auth", "print-access-token"],
        capture_output=True, text=True
    )
    return result.stdout.strip()

def get_client():
    global _client
    if _client is None:
        token = get_gcloud_token()
        credentials = Credentials(token=token)
        _client = bigquery.Client(project="dw-onfly-dev", credentials=credentials)
    return _client

# Simple in-memory cache with TTL
_cache = {}
CACHE_TTL = 600  # 10 minutes


def cache_get(key):
    if key in _cache:
        value, ts = _cache[key]
        if time.time() - ts < CACHE_TTL:
            return value
    return None


def cache_set(key, value):
    _cache[key] = (value, time.time())


DIAS_SEMANA = {
    "Domingo": {
        "geral":    {"ticket_medio": 1603, "media_antec": 27, "pct_mais_barato": 68.2, "saving_pct": 11.8, "total_voos": 27135},
        "menos_8":  {"ticket_medio": 2166, "media_antec": 4,  "pct_mais_barato": 75.3, "saving_pct": 12.4, "total_voos": 5795},
        "8_a_15":   {"ticket_medio": 1739, "media_antec": 11, "pct_mais_barato": 75.6, "saving_pct": 12.1, "total_voos": 4542},
        "15_a_30":  {"ticket_medio": 1499, "media_antec": 22, "pct_mais_barato": 74.2, "saving_pct": 11.8, "total_voos": 8047},
        "mais_30":  {"ticket_medio": 1255, "media_antec": 55, "pct_mais_barato": 54.3, "saving_pct": 11.1, "total_voos": 8751},
    },
    "Segunda": {
        "geral":    {"ticket_medio": 1497, "media_antec": 26, "pct_mais_barato": 70.3, "saving_pct": 12.4, "total_voos": 46360},
        "menos_8":  {"ticket_medio": 2049, "media_antec": 5,  "pct_mais_barato": 78.0, "saving_pct": 12.8, "total_voos": 10235},
        "8_a_15":   {"ticket_medio": 1644, "media_antec": 12, "pct_mais_barato": 76.0, "saving_pct": 12.6, "total_voos": 8079},
        "15_a_30":  {"ticket_medio": 1376, "media_antec": 22, "pct_mais_barato": 73.9, "saving_pct": 12.5, "total_voos": 13487},
        "mais_30":  {"ticket_medio": 1141, "media_antec": 53, "pct_mais_barato": 59.0, "saving_pct": 11.8, "total_voos": 14558},
    },
    "Terça": {
        "geral":    {"ticket_medio": 1398, "media_antec": 23, "pct_mais_barato": 73.1, "saving_pct": 12.7, "total_voos": 32326},
        "menos_8":  {"ticket_medio": 1914, "media_antec": 4,  "pct_mais_barato": 78.7, "saving_pct": 12.9, "total_voos": 8226},
        "8_a_15":   {"ticket_medio": 1494, "media_antec": 11, "pct_mais_barato": 78.0, "saving_pct": 12.9, "total_voos": 5665},
        "15_a_30":  {"ticket_medio": 1199, "media_antec": 22, "pct_mais_barato": 76.2, "saving_pct": 12.8, "total_voos": 10058},
        "mais_30":  {"ticket_medio": 1064, "media_antec": 53, "pct_mais_barato": 60.5, "saving_pct": 12.0, "total_voos": 8378},
    },
    "Quarta": {
        "geral":    {"ticket_medio": 1424, "media_antec": 23, "pct_mais_barato": 71.9, "saving_pct": 12.5, "total_voos": 31940},
        "menos_8":  {"ticket_medio": 1950, "media_antec": 4,  "pct_mais_barato": 77.7, "saving_pct": 12.5, "total_voos": 8090},
        "8_a_15":   {"ticket_medio": 1549, "media_antec": 11, "pct_mais_barato": 76.7, "saving_pct": 12.8, "total_voos": 5492},
        "15_a_30":  {"ticket_medio": 1242, "media_antec": 22, "pct_mais_barato": 74.0, "saving_pct": 12.7, "total_voos": 10565},
        "mais_30":  {"ticket_medio": 1038, "media_antec": 54, "pct_mais_barato": 59.7, "saving_pct": 12.0, "total_voos": 7792},
    },
    "Quinta": {
        "geral":    {"ticket_medio": 1443, "media_antec": 25, "pct_mais_barato": 71.4, "saving_pct": 12.3, "total_voos": 32654},
        "menos_8":  {"ticket_medio": 2045, "media_antec": 4,  "pct_mais_barato": 77.8, "saving_pct": 12.4, "total_voos": 6341},
        "8_a_15":   {"ticket_medio": 1638, "media_antec": 11, "pct_mais_barato": 75.9, "saving_pct": 12.9, "total_voos": 5795},
        "15_a_30":  {"ticket_medio": 1311, "media_antec": 22, "pct_mais_barato": 74.3, "saving_pct": 12.3, "total_voos": 11283},
        "mais_30":  {"ticket_medio": 1068, "media_antec": 54, "pct_mais_barato": 60.5, "saving_pct": 11.7, "total_voos": 9236},
    },
    "Sexta": {
        "geral":    {"ticket_medio": 1459, "media_antec": 28, "pct_mais_barato": 69.9, "saving_pct": 12.4, "total_voos": 47885},
        "menos_8":  {"ticket_medio": 2060, "media_antec": 3,  "pct_mais_barato": 76.7, "saving_pct": 12.9, "total_voos": 6456},
        "8_a_15":   {"ticket_medio": 1763, "media_antec": 10, "pct_mais_barato": 77.6, "saving_pct": 12.6, "total_voos": 7893},
        "15_a_30":  {"ticket_medio": 1411, "media_antec": 22, "pct_mais_barato": 75.2, "saving_pct": 12.7, "total_voos": 17572},
        "mais_30":  {"ticket_medio": 1120, "media_antec": 53, "pct_mais_barato": 57.9, "saving_pct": 11.4, "total_voos": 15965},
    },
    "Sábado": {
        "geral":    {"ticket_medio": 1487, "media_antec": 28, "pct_mais_barato": 69.9, "saving_pct": 11.9, "total_voos": 23163},
        "menos_8":  {"ticket_medio": 1967, "media_antec": 3,  "pct_mais_barato": 78.2, "saving_pct": 12.4, "total_voos": 4188},
        "8_a_15":   {"ticket_medio": 1731, "media_antec": 10, "pct_mais_barato": 74.0, "saving_pct": 12.2, "total_voos": 3520},
        "15_a_30":  {"ticket_medio": 1408, "media_antec": 22, "pct_mais_barato": 75.6, "saving_pct": 12.0, "total_voos": 7943},
        "mais_30":  {"ticket_medio": 1189, "media_antec": 55, "pct_mais_barato": 57.3, "saving_pct": 11.3, "total_voos": 7512},
    },
}


@app.get("/saving-total")
def saving_total():
    cached = cache_get("saving_total")
    if cached:
        return cached

    try:
        query_voo = """
            SELECT ROUND(SUM(
              CASE WHEN ff.adult_reference_price > 0 AND ff.adult_price < ff.adult_reference_price
              THEN (ff.adult_reference_price - ff.adult_price) END
            ) / 100.0, 0) AS saving_voo
            FROM `dw-onfly-dev.v3_booking.bookings` b
            JOIN `dw-onfly-dev.v3_booking.flights` f ON f.booking_id = b.id
            JOIN `dw-onfly-dev.v3_booking.flight_segments` fs ON fs.flight_id = f.id
            JOIN `dw-onfly-dev.v3_booking.flight_fares` ff ON ff.id = fs.flight_fare_id
            JOIN `dw-onfly-dev.v3_booking.flight_segment_legs` fsl ON fsl.flight_segment_id = fs.id
            WHERE b.created_at BETWEEN '2025-03-01' AND '2026-03-31'
              AND ff.adult_price > 0 AND fsl.step = 1
              AND DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) >= 0
        """
        query_hotel = """
            SELECT ROUND(SUM(
              CASE WHEN hf.reference_price > 0 AND hf.price < hf.reference_price
              THEN (hf.reference_price - hf.price) END
            ) / 100.0, 0) AS saving_hotel
            FROM `dw-onfly-dev.v3_booking.bookings` b
            JOIN `dw-onfly-dev.v3_booking.hotels` h ON h.booking_id = b.id
            JOIN `dw-onfly-dev.v3_booking.hotel_rooms` hr ON hr.hotel_id = h.id
            JOIN `dw-onfly-dev.v3_booking.hotel_fares` hf ON hf.hotel_room_id = hr.id
            WHERE b.created_at BETWEEN '2025-03-01' AND '2026-03-31'
        """

        row_voo = list(get_client().query(query_voo).result())[0]
        row_hotel = list(get_client().query(query_hotel).result())[0]

        saving_voo = float(row_voo["saving_voo"] or 0)
        saving_hotel = float(row_hotel["saving_hotel"] or 0)

        result = {
            "saving_voo": saving_voo,
            "saving_hotel": saving_hotel,
            "saving_total": saving_voo + saving_hotel,
        }
        cache_set("saving_total", result)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/empresas")
def empresas():
    cached = cache_get("empresas")
    if cached:
        return cached

    try:
        query = """
            WITH saving_voo AS (
              SELECT
                b.organization_id AS company_id,
                COUNT(DISTINCT b.id) AS bookings_voo,
                ROUND(AVG(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY)), 0) AS media_antec,
                ROUND(COUNTIF(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) < 8) * 100.0 / COUNT(*), 1) AS pct_menos_8,
                ROUND(COUNTIF(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) BETWEEN 8 AND 15) * 100.0 / COUNT(*), 1) AS pct_8_15,
                ROUND(COUNTIF(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) BETWEEN 15 AND 30) * 100.0 / COUNT(*), 1) AS pct_15_30,
                ROUND(COUNTIF(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) > 30) * 100.0 / COUNT(*), 1) AS pct_mais_30,
                ROUND(SUM(CASE WHEN ff.adult_reference_price > 0 AND ff.adult_price < ff.adult_reference_price
                  THEN (ff.adult_reference_price - ff.adult_price) END) / 100.0, 0) AS saving_voo_brl
              FROM `dw-onfly-dev.v3_booking.bookings` b
              JOIN `dw-onfly-dev.v3_booking.flights` f ON f.booking_id = b.id
              JOIN `dw-onfly-dev.v3_booking.flight_segments` fs ON fs.flight_id = f.id
              JOIN `dw-onfly-dev.v3_booking.flight_fares` ff ON ff.id = fs.flight_fare_id
              JOIN `dw-onfly-dev.v3_booking.flight_segment_legs` fsl ON fsl.flight_segment_id = fs.id
              WHERE b.created_at BETWEEN '2025-03-01' AND '2026-03-31'
                AND ff.adult_price > 0 AND fsl.step = 1
                AND DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) >= 0
              GROUP BY company_id
            ),
            saving_hotel AS (
              SELECT
                b.organization_id AS company_id,
                COUNT(DISTINCT b.id) AS bookings_hotel,
                ROUND(SUM(CASE WHEN hf.reference_price > 0 AND hf.price < hf.reference_price
                  THEN (hf.reference_price - hf.price) END) / 100.0, 0) AS saving_hotel_brl
              FROM `dw-onfly-dev.v3_booking.bookings` b
              JOIN `dw-onfly-dev.v3_booking.hotels` h ON h.booking_id = b.id
              JOIN `dw-onfly-dev.v3_booking.hotel_rooms` hr ON hr.hotel_id = h.id
              JOIN `dw-onfly-dev.v3_booking.hotel_fares` hf ON hf.hotel_room_id = hr.id
              WHERE b.created_at BETWEEN '2025-03-01' AND '2026-03-31'
              GROUP BY company_id
            )
            SELECT
              v.company_id,
              c.name AS company_name,
              c.city, c.uf, c.sector,
              v.bookings_voo,
              COALESCE(h.bookings_hotel, 0) AS bookings_hotel,
              v.media_antec, v.pct_menos_8, v.pct_8_15, v.pct_15_30, v.pct_mais_30,
              COALESCE(v.saving_voo_brl, 0) AS saving_voo,
              COALESCE(h.saving_hotel_brl, 0) AS saving_hotel,
              COALESCE(v.saving_voo_brl, 0) + COALESCE(h.saving_hotel_brl, 0) AS saving_total
            FROM saving_voo v
            LEFT JOIN saving_hotel h USING (company_id)
            LEFT JOIN `dw-onfly-prd.platform_onfly.silver_onfly_old_companies` c
              ON CAST(c.id AS STRING) = v.company_id
            WHERE COALESCE(v.saving_voo_brl, 0) + COALESCE(h.saving_hotel_brl, 0) > 0
            ORDER BY saving_total DESC
            LIMIT 100
        """

        rows = list(get_client().query(query).result())
        result = [
            {
                "company_id": row["company_id"],
                "company_name": row["company_name"],
                "city": row["city"],
                "uf": row["uf"],
                "sector": row["sector"],
                "bookings_voo": int(row["bookings_voo"] or 0),
                "bookings_hotel": int(row["bookings_hotel"] or 0),
                "media_antec": float(row["media_antec"] or 0),
                "pct_menos_8": float(row["pct_menos_8"] or 0),
                "pct_8_15": float(row["pct_8_15"] or 0),
                "pct_15_30": float(row["pct_15_30"] or 0),
                "pct_mais_30": float(row["pct_mais_30"] or 0),
                "saving_voo": float(row["saving_voo"] or 0),
                "saving_hotel": float(row["saving_hotel"] or 0),
                "saving_total": float(row["saving_total"] or 0),
            }
            for row in rows
        ]
        cache_set("empresas", result)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/empresa/{company_id}/trechos")
def trechos(company_id: str):
    cache_key = f"trechos_{company_id}"
    cached = cache_get(cache_key)
    if cached:
        return cached

    try:
        query = f"""
            WITH ranked AS (
              SELECT
                CONCAT(fsl.departure_airport, ' → ', fsl.arrival_airport) AS trecho,
                COUNT(*) AS total_voos,
                ROUND(AVG(ff.adult_price) / 100.0, 0) AS ticket_medio,
                ROUND(AVG(DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY)), 0) AS media_antec,
                ROUND(COUNTIF(ff.adult_reference_price > 0 AND ff.adult_price < ff.adult_reference_price)
                  * 100.0 / NULLIF(COUNTIF(ff.adult_reference_price > 0), 0), 1) AS pct_mais_barato,
                ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC) AS rank
              FROM `dw-onfly-dev.v3_booking.bookings` b
              JOIN `dw-onfly-dev.v3_booking.flights` f ON f.booking_id = b.id
              JOIN `dw-onfly-dev.v3_booking.flight_segments` fs ON fs.flight_id = f.id
              JOIN `dw-onfly-dev.v3_booking.flight_fares` ff ON ff.id = fs.flight_fare_id
              JOIN `dw-onfly-dev.v3_booking.flight_segment_legs` fsl ON fsl.flight_segment_id = fs.id
              WHERE b.created_at BETWEEN '2025-03-01' AND '2026-03-31'
                AND b.organization_id = '{company_id}'
                AND ff.adult_price > 0 AND fsl.step = 1
                AND DATE_DIFF(DATE(fsl.departure_date), DATE(b.created_at), DAY) >= 0
              GROUP BY trecho
              HAVING COUNT(*) >= 3
            )
            SELECT trecho, total_voos, ticket_medio, media_antec, pct_mais_barato
            FROM ranked WHERE rank <= 5
            ORDER BY rank
        """

        rows = list(get_client().query(query).result())
        result = [
            {
                "trecho": row["trecho"],
                "total_voos": int(row["total_voos"] or 0),
                "ticket_medio": float(row["ticket_medio"] or 0),
                "media_antec": float(row["media_antec"] or 0),
                "pct_mais_barato": float(row["pct_mais_barato"] or 0),
            }
            for row in rows
        ]
        cache_set(cache_key, result)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/empresa/{company_id}/centros-de-custo")
def centros_de_custo(company_id: str):
    cache_key = f"cc_{company_id}"
    cached = cache_get(cache_key)
    if cached:
        return cached

    try:
        query = f"""
            SELECT
              o.cost_center_name AS cc,
              COUNT(*) AS reservas,
              ROUND(SUM(s.savings), 2) AS saving
            FROM `dw-onfly-prd.platform_onfly.silver_onfly_old_flight_orders` o
            JOIN `dw-onfly-prd.platform_onfly.silver_onfly_old_flight_savings` s
              ON s.protocol = o.protocol
            WHERE o.purchase_date BETWEEN '2025-03-01' AND '2026-03-31'
              AND CAST(o.company_id AS STRING) = '{company_id}'
              AND o.cost_center_name IS NOT NULL
              AND o.cost_center_name != ''
              AND TRIM(o.cost_center_name) NOT LIKE '(Excluído)%'
              AND s.savings > 0
            GROUP BY cc
            ORDER BY saving DESC
            LIMIT 5
        """

        rows = list(get_client().query(query).result())
        result = [
            {
                "cc": row["cc"],
                "reservas": int(row["reservas"] or 0),
                "saving": float(row["saving"] or 0),
            }
            for row in rows
        ]
        cache_set(cache_key, result)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dias-semana")
def dias_semana():
    return DIAS_SEMANA
