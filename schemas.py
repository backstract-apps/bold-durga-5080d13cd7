from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DestinationTripTypes(BaseModel):
    destination_id: int
    trip_type_id: int
    created_at_dt: Optional[Any]=None


class ReadDestinationTripTypes(BaseModel):
    destination_id: int
    trip_type_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Destinations(BaseModel):
    state_id: int
    name: str
    slug: Optional[str]=None
    description: Optional[str]=None
    hero_image_url: Optional[str]=None
    photo_gallery_data: Optional[str]=None
    best_time_to_visit: Optional[str]=None
    budget_category: Optional[str]=None
    estimated_budget_min: Optional[float]=None
    estimated_budget_max: Optional[float]=None
    recommended_days: Optional[Union[int, float]]=None
    attractions_list: Optional[str]=None
    things_to_do_list: Optional[str]=None
    food_recommendations_list: Optional[str]=None
    how_to_reach_data: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    popularity_rank: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDestinations(BaseModel):
    state_id: int
    name: str
    slug: Optional[str]=None
    description: Optional[str]=None
    hero_image_url: Optional[str]=None
    photo_gallery_data: Optional[str]=None
    best_time_to_visit: Optional[str]=None
    budget_category: Optional[str]=None
    estimated_budget_min: Optional[float]=None
    estimated_budget_max: Optional[float]=None
    recommended_days: Optional[Union[int, float]]=None
    attractions_list: Optional[str]=None
    things_to_do_list: Optional[str]=None
    food_recommendations_list: Optional[str]=None
    how_to_reach_data: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    popularity_rank: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class States(BaseModel):
    name: str
    slug: Optional[str]=None
    state_type: str
    region: Optional[str]=None
    cover_image_url: Optional[str]=None
    overview: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStates(BaseModel):
    name: str
    slug: Optional[str]=None
    state_type: str
    region: Optional[str]=None
    cover_image_url: Optional[str]=None
    overview: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TripTypes(BaseModel):
    name: str
    slug: Optional[str]=None
    icon_name: Optional[str]=None
    cover_image_url: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTripTypes(BaseModel):
    name: str
    slug: Optional[str]=None
    icon_name: Optional[str]=None
    cover_image_url: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDestinations(BaseModel):
    state_id: int = Field(...)
    name: str = Field(..., max_length=255)
    slug: Optional[str]=None
    description: Optional[str]=None
    hero_image_url: Optional[str]=None
    photo_gallery_data: Optional[str]=None
    best_time_to_visit: Optional[str]=None
    budget_category: Optional[str]=None
    estimated_budget_min: Optional[Any]=None
    estimated_budget_max: Optional[Any]=None
    recommended_days: Optional[int]=None
    attractions_list: Optional[str]=None
    things_to_do_list: Optional[str]=None
    food_recommendations_list: Optional[str]=None
    how_to_reach_data: Optional[str]=None
    is_featured: Optional[int]=None
    popularity_rank: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDestinationsId(BaseModel):
    id: str = Field(..., max_length=100)
    state_id: int = Field(...)
    name: str = Field(..., max_length=255)
    slug: Optional[str]=None
    description: Optional[str]=None
    hero_image_url: Optional[str]=None
    photo_gallery_data: Optional[str]=None
    best_time_to_visit: Optional[str]=None
    budget_category: Optional[str]=None
    estimated_budget_min: Optional[Any]=None
    estimated_budget_max: Optional[Any]=None
    recommended_days: Optional[int]=None
    attractions_list: Optional[str]=None
    things_to_do_list: Optional[str]=None
    food_recommendations_list: Optional[str]=None
    how_to_reach_data: Optional[str]=None
    is_featured: Optional[int]=None
    popularity_rank: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStates(BaseModel):
    name: str = Field(..., max_length=100)
    slug: Optional[str]=None
    state_type: str = Field(..., max_length=20)
    region: Optional[str]=None
    cover_image_url: Optional[str]=None
    overview: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStatesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: Optional[str]=None
    state_type: str = Field(..., max_length=20)
    region: Optional[str]=None
    cover_image_url: Optional[str]=None
    overview: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTripTypes(BaseModel):
    name: str = Field(..., max_length=50)
    slug: Optional[str]=None
    icon_name: Optional[str]=None
    cover_image_url: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripTypesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    slug: Optional[str]=None
    icon_name: Optional[str]=None
    cover_image_url: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDestinationTripTypes(BaseModel):
    destination_id: int = Field(...)
    trip_type_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDestinationTripTypesId(BaseModel):
    id: str = Field(..., max_length=100)
    destination_id: Union[int, float] = Field(...)
    trip_type_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDestinationsIdQueryParams(BaseModel):
    """Query parameter validation for get_destinations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDestinationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_destinations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStatesIdQueryParams(BaseModel):
    """Query parameter validation for get_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripTypesIdQueryParams(BaseModel):
    """Query parameter validation for get_trip_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripTypesIdQueryParams(BaseModel):
    """Query parameter validation for delete_trip_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDestinationTripTypesIdQueryParams(BaseModel):
    """Query parameter validation for delete_destination_trip_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDestinationTripTypesIdQueryParams(BaseModel):
    """Query parameter validation for get_destination_trip_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
