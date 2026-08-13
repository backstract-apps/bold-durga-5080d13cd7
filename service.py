from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """12eFPn6ecnnfEnjfYYGius9iKJ09GCmcw3jETF---GE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_states(
    request: Request,
    db: Session,
):

    query = db.query(models.States)

    states_all = query.all()
    states_all = (
        [new_data.to_dict() for new_data in states_all] if states_all else states_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"states_all": states_all},
    }
    return res


async def get_destinations(
    request: Request,
    db: Session,
):

    query = db.query(models.Destinations)

    destinations_all = query.all()
    destinations_all = (
        [new_data.to_dict() for new_data in destinations_all]
        if destinations_all
        else destinations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_all": destinations_all},
    }
    return res


async def get_destinations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.id == id))

    destinations_one = query.first()

    destinations_one = (
        (
            destinations_one.to_dict()
            if hasattr(destinations_one, "to_dict")
            else vars(destinations_one)
        )
        if destinations_one
        else destinations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_one": destinations_one},
    }
    return res


async def post_destinations(
    request: Request,
    db: Session,
    raw_data: schemas.PostDestinations,
):
    state_id: Union[int, float] = raw_data.state_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    hero_image_url: str = raw_data.hero_image_url
    photo_gallery_data: str = raw_data.photo_gallery_data
    best_time_to_visit: str = convert_to_datetime(raw_data.best_time_to_visit)
    budget_category: str = raw_data.budget_category
    estimated_budget_min: float = raw_data.estimated_budget_min
    estimated_budget_max: float = raw_data.estimated_budget_max
    recommended_days: Union[int, float] = raw_data.recommended_days
    attractions_list: str = raw_data.attractions_list
    things_to_do_list: str = raw_data.things_to_do_list
    food_recommendations_list: str = raw_data.food_recommendations_list
    how_to_reach_data: str = raw_data.how_to_reach_data
    is_featured: Union[int, float] = raw_data.is_featured
    popularity_rank: Union[int, float] = raw_data.popularity_rank
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "state_id": state_id,
        "description": description,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "hero_image_url": hero_image_url,
        "budget_category": budget_category,
        "popularity_rank": popularity_rank,
        "attractions_list": attractions_list,
        "recommended_days": recommended_days,
        "how_to_reach_data": how_to_reach_data,
        "things_to_do_list": things_to_do_list,
        "best_time_to_visit": best_time_to_visit,
        "photo_gallery_data": photo_gallery_data,
        "estimated_budget_max": estimated_budget_max,
        "estimated_budget_min": estimated_budget_min,
        "food_recommendations_list": food_recommendations_list,
    }
    new_destinations = models.Destinations(**record_to_be_added)
    db.add(new_destinations)
    db.commit()
    db.refresh(new_destinations)
    destinations_inserted_record = new_destinations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_inserted_record": destinations_inserted_record},
    }
    return res


async def put_destinations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDestinationsId,
):
    id: str = raw_data.id
    state_id: Union[int, float] = raw_data.state_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    hero_image_url: str = raw_data.hero_image_url
    photo_gallery_data: str = raw_data.photo_gallery_data
    best_time_to_visit: str = convert_to_datetime(raw_data.best_time_to_visit)
    budget_category: str = raw_data.budget_category
    estimated_budget_min: float = raw_data.estimated_budget_min
    estimated_budget_max: float = raw_data.estimated_budget_max
    recommended_days: Union[int, float] = raw_data.recommended_days
    attractions_list: str = raw_data.attractions_list
    things_to_do_list: str = raw_data.things_to_do_list
    food_recommendations_list: str = raw_data.food_recommendations_list
    how_to_reach_data: str = raw_data.how_to_reach_data
    is_featured: Union[int, float] = raw_data.is_featured
    popularity_rank: Union[int, float] = raw_data.popularity_rank
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.id == id))
    destinations_edited_record = query.first()

    if destinations_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "state_id": state_id,
            "description": description,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "hero_image_url": hero_image_url,
            "budget_category": budget_category,
            "popularity_rank": popularity_rank,
            "attractions_list": attractions_list,
            "recommended_days": recommended_days,
            "how_to_reach_data": how_to_reach_data,
            "things_to_do_list": things_to_do_list,
            "best_time_to_visit": best_time_to_visit,
            "photo_gallery_data": photo_gallery_data,
            "estimated_budget_max": estimated_budget_max,
            "estimated_budget_min": estimated_budget_min,
            "food_recommendations_list": food_recommendations_list,
        }.items():
            setattr(destinations_edited_record, key, value)

        db.commit()

        db.refresh(destinations_edited_record)

        destinations_edited_record = (
            destinations_edited_record.to_dict()
            if hasattr(destinations_edited_record, "to_dict")
            else vars(destinations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_edited_record": destinations_edited_record},
    }
    return res


async def delete_destinations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        destinations_deleted = record_to_delete.to_dict()
    else:
        destinations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_deleted": destinations_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.States)
    query = query.filter(and_(models.States.id == id))

    states_one = query.first()

    states_one = (
        (states_one.to_dict() if hasattr(states_one, "to_dict") else vars(states_one))
        if states_one
        else states_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"states_one": states_one},
    }
    return res


async def post_states(
    request: Request,
    db: Session,
    raw_data: schemas.PostStates,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    state_type: str = raw_data.state_type
    region: str = raw_data.region
    cover_image_url: str = raw_data.cover_image_url
    overview: str = raw_data.overview
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "region": region,
        "overview": overview,
        "state_type": state_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_states = models.States(**record_to_be_added)
    db.add(new_states)
    db.commit()
    db.refresh(new_states)
    states_inserted_record = new_states.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"states_inserted_record": states_inserted_record},
    }
    return res


async def put_states_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStatesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    state_type: str = raw_data.state_type
    region: str = raw_data.region
    cover_image_url: str = raw_data.cover_image_url
    overview: str = raw_data.overview
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.States)
    query = query.filter(and_(models.States.id == id))
    states_edited_record = query.first()

    if states_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "region": region,
            "overview": overview,
            "state_type": state_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(states_edited_record, key, value)

        db.commit()

        db.refresh(states_edited_record)

        states_edited_record = (
            states_edited_record.to_dict()
            if hasattr(states_edited_record, "to_dict")
            else vars(states_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"states_edited_record": states_edited_record},
    }
    return res


async def delete_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.States)
    query = query.filter(and_(models.States.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        states_deleted = record_to_delete.to_dict()
    else:
        states_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"states_deleted": states_deleted},
    }
    return res


async def get_trip_types(
    request: Request,
    db: Session,
):

    query = db.query(models.TripTypes)

    trip_types_all = query.all()
    trip_types_all = (
        [new_data.to_dict() for new_data in trip_types_all]
        if trip_types_all
        else trip_types_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_types_all": trip_types_all},
    }
    return res


async def get_trip_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripTypes)
    query = query.filter(and_(models.TripTypes.id == id))

    trip_types_one = query.first()

    trip_types_one = (
        (
            trip_types_one.to_dict()
            if hasattr(trip_types_one, "to_dict")
            else vars(trip_types_one)
        )
        if trip_types_one
        else trip_types_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_types_one": trip_types_one},
    }
    return res


async def post_trip_types(
    request: Request,
    db: Session,
    raw_data: schemas.PostTripTypes,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    cover_image_url: str = raw_data.cover_image_url
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "icon_name": icon_name,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_trip_types = models.TripTypes(**record_to_be_added)
    db.add(new_trip_types)
    db.commit()
    db.refresh(new_trip_types)
    trip_types_inserted_record = new_trip_types.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_types_inserted_record": trip_types_inserted_record},
    }
    return res


async def put_trip_types_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripTypesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    cover_image_url: str = raw_data.cover_image_url
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.TripTypes)
    query = query.filter(and_(models.TripTypes.id == id))
    trip_types_edited_record = query.first()

    if trip_types_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "icon_name": icon_name,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(trip_types_edited_record, key, value)

        db.commit()

        db.refresh(trip_types_edited_record)

        trip_types_edited_record = (
            trip_types_edited_record.to_dict()
            if hasattr(trip_types_edited_record, "to_dict")
            else vars(trip_types_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_types_edited_record": trip_types_edited_record},
    }
    return res


async def delete_trip_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripTypes)
    query = query.filter(and_(models.TripTypes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trip_types_deleted = record_to_delete.to_dict()
    else:
        trip_types_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_types_deleted": trip_types_deleted},
    }
    return res


async def delete_destination_trip_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DestinationTripTypes)
    query = query.filter(and_(models.DestinationTripTypes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        destination_trip_types_deleted = record_to_delete.to_dict()
    else:
        destination_trip_types_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destination_trip_types_deleted": destination_trip_types_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """12eFPn6ecnnfEnjfYYGius9iKJ09GCmcw3jETF---GE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYW50aGl5YS5qYXlha2FudGhhbkBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIwOGQ1MzUyNmMzOGQ0MTkxYWQ5MmU0ZDdhZGRiNGEzNiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTYW50aGl5YSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NzIyNDcwMCwgImV4cGlyeV90aW1lIjogMTc4NzIyNDcwMH3h9Kb_UpTjF090Z1VeMIg-MjDGCJ1T-N_o0MgwybsLcb6cLdzSDjKeTX49ZbXItxyA5V8oKXFHr_Ng_ObxkqcI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_05578548256f445fa4968a73d78e3de3",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_destination_trip_types(
    request: Request,
    db: Session,
):

    query = db.query(models.DestinationTripTypes)

    destination_trip_types_all = query.all()
    destination_trip_types_all = (
        [new_data.to_dict() for new_data in destination_trip_types_all]
        if destination_trip_types_all
        else destination_trip_types_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destination_trip_types_all": destination_trip_types_all},
    }
    return res


async def get_destination_trip_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DestinationTripTypes)
    query = query.filter(and_(models.DestinationTripTypes.id == id))

    destination_trip_types_one = query.first()

    destination_trip_types_one = (
        (
            destination_trip_types_one.to_dict()
            if hasattr(destination_trip_types_one, "to_dict")
            else vars(destination_trip_types_one)
        )
        if destination_trip_types_one
        else destination_trip_types_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destination_trip_types_one": destination_trip_types_one},
    }
    return res


async def post_destination_trip_types(
    request: Request,
    db: Session,
    raw_data: schemas.PostDestinationTripTypes,
):
    destination_id: Union[int, float] = raw_data.destination_id
    trip_type_id: Union[int, float] = raw_data.trip_type_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "trip_type_id": trip_type_id,
        "created_at_dt": created_at_dt,
        "destination_id": destination_id,
    }
    new_destination_trip_types = models.DestinationTripTypes(**record_to_be_added)
    db.add(new_destination_trip_types)
    db.commit()
    db.refresh(new_destination_trip_types)
    destination_trip_types_inserted_record = new_destination_trip_types.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "destination_trip_types_inserted_record": destination_trip_types_inserted_record
        },
    }
    return res


async def put_destination_trip_types_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDestinationTripTypesId,
):
    id: str = raw_data.id
    destination_id: Union[int, float] = raw_data.destination_id
    trip_type_id: Union[int, float] = raw_data.trip_type_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DestinationTripTypes)
    query = query.filter(and_(models.DestinationTripTypes.id == id))
    destination_trip_types_edited_record = query.first()

    if destination_trip_types_edited_record:
        for key, value in {
            "id": id,
            "trip_type_id": trip_type_id,
            "created_at_dt": created_at_dt,
            "destination_id": destination_id,
        }.items():
            setattr(destination_trip_types_edited_record, key, value)

        db.commit()

        db.refresh(destination_trip_types_edited_record)

        destination_trip_types_edited_record = (
            destination_trip_types_edited_record.to_dict()
            if hasattr(destination_trip_types_edited_record, "to_dict")
            else vars(destination_trip_types_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "destination_trip_types_edited_record": destination_trip_types_edited_record
        },
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """12eFPn6ecnnfEnjfYYGius9iKJ09GCmcw3jETF---GE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
