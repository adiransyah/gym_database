from fastapi import FastAPI, HTTPException, status
from db import get_db_connection
from schemas import (
    MembershipPlanCreate,
    MembershipPlanResponse,
    MembershipPlanUpdate,
)

app = FastAPI(
    title="Gym Membership & Subscription API",
    description="API CRUD & JOIN PostgreSQL untuk Tugas Kelompok (debug_body_gym.sql)",
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Gym API is running"}


# =========================================================
# 1. CRUD UNTUK SALAH SATU TABEL (membership_plans)
# =========================================================

@app.post(
    "/plans",
    response_model=MembershipPlanResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["CRUD - Membership Plans"],
)
def create_plan(payload: MembershipPlanCreate):
    query = """
        INSERT INTO membership_plans (plan_name, duration_months, price, description)
        VALUES (%s, %s, %s, %s)
        RETURNING plan_id, plan_name, duration_months, price, description
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    payload.plan_name,
                    payload.duration_months,
                    payload.price,
                    payload.description,
                ),
            )
            row = cur.fetchone()
            return row


@app.put(
    "/plans/{plan_id}",
    response_model=MembershipPlanResponse,
    tags=["CRUD - Membership Plans"],
)
def update_plan(plan_id: int, payload: MembershipPlanUpdate):
    fields = []
    values = []
    if payload.plan_name is not None:
        fields.append("plan_name = %s")
        values.append(payload.plan_name)
    if payload.duration_months is not None:
        fields.append("duration_months = %s")
        values.append(payload.duration_months)
    if payload.price is not None:
        fields.append("price = %s")
        values.append(payload.price)
    if payload.description is not None:
        fields.append("description = %s")
        values.append(payload.description)

    if not fields:
        raise HTTPException(status_code=400, detail="Tidak ada field yang diupdate")

    values.append(plan_id)
    query = f"""
        UPDATE membership_plans
        SET {", ".join(fields)}
        WHERE plan_id = %s
        RETURNING plan_id, plan_name, duration_months, price, description
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Plan tidak ditemukan")
            return row


@app.delete("/plans/{plan_id}", tags=["CRUD - Membership Plans"])
def delete_plan(plan_id: int):
    query = "DELETE FROM membership_plans WHERE plan_id = %s RETURNING plan_id"
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (plan_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Plan tidak ditemukan")
            return {"message": "Plan berhasil dihapus", "plan_id": row["plan_id"]}


# =========================================================
# 2. MENAMPILKAN DATA SALAH SATU TABEL (membership_plans)
# =========================================================

@app.get("/plans", tags=["Read - Membership Plans"])
def get_all_plans():
    query = """
        SELECT plan_id, plan_name, duration_months, price, description
        FROM membership_plans
        ORDER BY plan_id ASC
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            return {"total": len(rows), "data": rows}


@app.get("/plans/{plan_id}", tags=["Read - Membership Plans"])
def get_plan_by_id(plan_id: int):
    query = """
        SELECT plan_id, plan_name, duration_months, price, description
        FROM membership_plans
        WHERE plan_id = %s
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (plan_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Plan tidak ditemukan")
            return row


# =========================================================
# 3. MENAMPILKAN DATA MEMBER BESERTA SUBSCRIPTION-NYA
# =========================================================

@app.get("/members/subscriptions", tags=["Members & Subscriptions"])
def get_all_members_subscriptions():
    query = """
        SELECT
            m.member_id,
            m.full_name,
            m.email,
            m.phone,
            m.join_date,
            t.full_name AS trainer_name,
            s.subscription_id,
            s.plan_id,
            mp.plan_name,
            mp.price,
            s.start_date,
            s.end_date,
            s.status
        FROM members m
        LEFT JOIN trainers t ON m.trainer_id = t.trainer_id
        LEFT JOIN subscriptions s ON m.member_id = s.member_id
        LEFT JOIN membership_plans mp ON s.plan_id = mp.plan_id
        ORDER BY m.member_id ASC, s.subscription_id ASC
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            return {"total": len(rows), "data": rows}


@app.get("/members/{member_id}/subscriptions", tags=["Members & Subscriptions"])
def get_member_subscriptions_by_id(member_id: int):
    member_query = """
        SELECT
            m.member_id,
            m.full_name,
            m.email,
            m.phone,
            m.join_date,
            t.full_name AS trainer_name
        FROM members m
        LEFT JOIN trainers t ON m.trainer_id = t.trainer_id
        WHERE m.member_id = %s
    """
    sub_query = """
        SELECT
            s.subscription_id,
            s.plan_id,
            mp.plan_name,
            mp.duration_months,
            mp.price,
            s.start_date,
            s.end_date,
            s.status
        FROM subscriptions s
        JOIN membership_plans mp ON s.plan_id = mp.plan_id
        WHERE s.member_id = %s
        ORDER BY s.subscription_id ASC
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(member_query, (member_id,))
            member = cur.fetchone()
            if not member:
                raise HTTPException(status_code=404, detail="Member tidak ditemukan")

            cur.execute(sub_query, (member_id,))
            subscriptions = cur.fetchall()

            return {
                "member": member,
                "total_subscriptions": len(subscriptions),
                "subscriptions": subscriptions,
            }
