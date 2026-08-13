from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DestinationTripTypes(Base):
    __tablename__ = "destination_trip_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    destination_id = Column(Integer)
    trip_type_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Destinations(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    state_id = Column(Integer)
    name = Column(String)
    slug = Column(String, nullable=True)
    description = Column(String, nullable=True)
    hero_image_url = Column(String, nullable=True)
    photo_gallery_data = Column(String, nullable=True)
    best_time_to_visit = Column(String, nullable=True)
    budget_category = Column(String, nullable=True)
    estimated_budget_min = Column(Float, nullable=True)
    estimated_budget_max = Column(Float, nullable=True)
    recommended_days = Column(Integer, nullable=True)
    attractions_list = Column(String, nullable=True)
    things_to_do_list = Column(String, nullable=True)
    food_recommendations_list = Column(String, nullable=True)
    how_to_reach_data = Column(String, nullable=True)
    is_featured = Column(Integer, nullable=True)
    popularity_rank = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class States(Base):
    __tablename__ = "states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String, nullable=True)
    state_type = Column(String)
    region = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    overview = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TripTypes(Base):
    __tablename__ = "trip_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String, nullable=True)
    icon_name = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


