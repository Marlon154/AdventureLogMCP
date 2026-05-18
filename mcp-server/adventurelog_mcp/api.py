"""OpenAPI / REST interface for AdventureLog — for Open WebUI and other OpenAPI tool clients."""

import json
import os
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from adventurelog_mcp import client

app = FastAPI(
    title="AdventureLog",
    description="Travel data tools: locations, trips, visits, checklists, activities, and more.",
    version="1.0.0",
)

# ALLOWED_ORIGINS: comma-separated list of origins that may call this API.
# Set to your Open WebUI URL, e.g. "http://192.168.1.10:3000".
# Defaults to localhost only.
_origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


def _j(data: Any) -> Any:
    """Return parsed JSON if data is a string, otherwise pass through."""
    return json.loads(data) if isinstance(data, str) else data


# ---------------------------------------------------------------------------
# Locations
# ---------------------------------------------------------------------------

class ListLocationsRequest(BaseModel):
    include_public: bool = False
    collection_id: str | None = None
    category_id: str | None = None
    tag: str | None = None
    visited: bool | None = None
    order_by: str = "-updated_at"
    limit: int = Field(50, ge=1, le=200)

@app.post("/list_locations", summary="List locations")
def list_locations(req: ListLocationsRequest) -> Any:
    params: dict = {"order_by": req.order_by, "limit": req.limit}
    if req.include_public:
        params["include_public"] = "true"
    if req.collection_id:
        params["collection"] = req.collection_id
    if req.category_id:
        params["category"] = req.category_id
    if req.tag:
        params["tag"] = req.tag
    if req.visited is not None:
        params["visited"] = "true" if req.visited else "false"
    data = client.get("/api/locations/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class GetLocationRequest(BaseModel):
    location_id: str

@app.post("/get_location", summary="Get a location by ID")
def get_location(req: GetLocationRequest) -> Any:
    return client.get(f"/api/locations/{req.location_id}/")


class CreateLocationRequest(BaseModel):
    name: str
    description: str = ""
    latitude: float | None = None
    longitude: float | None = None
    rating: float | None = None
    link: str = ""
    is_public: bool = False
    tags: list[str] | None = None
    collection_ids: list[str] | None = None
    category_id: str | None = None
    cost: float | None = None
    currency: str = "USD"

@app.post("/create_location", summary="Create a location")
def create_location(req: CreateLocationRequest) -> Any:
    payload: dict = {"name": req.name, "description": req.description,
                     "is_public": req.is_public, "link": req.link}
    if req.latitude is not None: payload["latitude"] = req.latitude
    if req.longitude is not None: payload["longitude"] = req.longitude
    if req.rating is not None: payload["rating"] = req.rating
    if req.tags: payload["tags"] = req.tags
    if req.collection_ids: payload["collections"] = req.collection_ids
    if req.category_id: payload["category"] = req.category_id
    if req.cost is not None:
        payload["cost"] = req.cost
        payload["currency"] = req.currency
    return client.post("/api/locations/", payload)


class UpdateLocationRequest(BaseModel):
    location_id: str
    name: str | None = None
    description: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    rating: float | None = None
    link: str | None = None
    is_public: bool | None = None
    tags: list[str] | None = None
    category_id: str | None = None
    cost: float | None = None
    currency: str | None = None

@app.post("/update_location", summary="Update a location")
def update_location(req: UpdateLocationRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.description is not None: payload["description"] = req.description
    if req.latitude is not None: payload["latitude"] = req.latitude
    if req.longitude is not None: payload["longitude"] = req.longitude
    if req.rating is not None: payload["rating"] = req.rating
    if req.link is not None: payload["link"] = req.link
    if req.is_public is not None: payload["is_public"] = req.is_public
    if req.tags is not None: payload["tags"] = req.tags
    if req.category_id is not None: payload["category"] = req.category_id
    if req.cost is not None: payload["cost"] = req.cost
    if req.currency is not None: payload["currency"] = req.currency
    return client.patch(f"/api/locations/{req.location_id}/", payload)


class DeleteRequest(BaseModel):
    id: str

@app.post("/delete_location", summary="Delete a location")
def delete_location(req: DeleteRequest) -> Any:
    client.delete(f"/api/locations/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Visits
# ---------------------------------------------------------------------------

class ListVisitsRequest(BaseModel):
    location_id: str | None = None

@app.post("/list_visits", summary="List visits")
def list_visits(req: ListVisitsRequest) -> Any:
    params = {}
    if req.location_id: params["location"] = req.location_id
    data = client.get("/api/visits/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class AddVisitRequest(BaseModel):
    location_id: str
    start_date: str | None = None
    end_date: str | None = None
    timezone: str = "UTC"
    notes: str = ""

@app.post("/add_visit", summary="Record a visit")
def add_visit(req: AddVisitRequest) -> Any:
    payload: dict = {"location": req.location_id, "timezone": req.timezone, "notes": req.notes}
    if req.start_date:
        payload["start_date"] = req.start_date
        payload["end_date"] = req.end_date or req.start_date
    return client.post("/api/visits/", payload)


class UpdateVisitRequest(BaseModel):
    visit_id: str
    start_date: str | None = None
    end_date: str | None = None
    timezone: str | None = None
    notes: str | None = None

@app.post("/update_visit", summary="Update a visit")
def update_visit(req: UpdateVisitRequest) -> Any:
    payload: dict = {}
    if req.start_date is not None: payload["start_date"] = req.start_date
    if req.end_date is not None: payload["end_date"] = req.end_date
    if req.timezone is not None: payload["timezone"] = req.timezone
    if req.notes is not None: payload["notes"] = req.notes
    return client.patch(f"/api/visits/{req.visit_id}/", payload)


@app.post("/delete_visit", summary="Delete a visit")
def delete_visit(req: DeleteRequest) -> Any:
    client.delete(f"/api/visits/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Collections
# ---------------------------------------------------------------------------

class ListCollectionsRequest(BaseModel):
    limit: int = Field(50, ge=1, le=200)

@app.post("/list_collections", summary="List collections / trips")
def list_collections(req: ListCollectionsRequest) -> Any:
    data = client.get("/api/collections/", {"limit": req.limit})
    return data.get("results", data) if isinstance(data, dict) else data


class GetCollectionRequest(BaseModel):
    collection_id: str

@app.post("/get_collection", summary="Get a collection by ID")
def get_collection(req: GetCollectionRequest) -> Any:
    return client.get(f"/api/collections/{req.collection_id}/")


class CreateCollectionRequest(BaseModel):
    name: str
    description: str = ""
    start_date: str | None = None
    end_date: str | None = None
    is_public: bool = False
    status: str | None = None

@app.post("/create_collection", summary="Create a collection / trip")
def create_collection(req: CreateCollectionRequest) -> Any:
    payload: dict = {"name": req.name, "description": req.description, "is_public": req.is_public}
    if req.start_date: payload["start_date"] = req.start_date
    if req.end_date: payload["end_date"] = req.end_date
    if req.status: payload["status"] = req.status
    return client.post("/api/collections/", payload)


class UpdateCollectionRequest(BaseModel):
    collection_id: str
    name: str | None = None
    description: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    is_public: bool | None = None
    status: str | None = None

@app.post("/update_collection", summary="Update a collection")
def update_collection(req: UpdateCollectionRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.description is not None: payload["description"] = req.description
    if req.start_date is not None: payload["start_date"] = req.start_date
    if req.end_date is not None: payload["end_date"] = req.end_date
    if req.is_public is not None: payload["is_public"] = req.is_public
    if req.status is not None: payload["status"] = req.status
    return client.patch(f"/api/collections/{req.collection_id}/", payload)


@app.post("/delete_collection", summary="Delete a collection")
def delete_collection(req: DeleteRequest) -> Any:
    client.delete(f"/api/collections/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Search & Stats
# ---------------------------------------------------------------------------

class SearchRequest(BaseModel):
    query: str

@app.post("/search", summary="Full-text search")
def search(req: SearchRequest) -> Any:
    return client.get("/api/search/", {"query": req.query})


@app.get("/travel_stats", summary="Travel statistics")
def get_travel_stats() -> Any:
    return client.get("/api/stats/")


# ---------------------------------------------------------------------------
# World travel
# ---------------------------------------------------------------------------

class CountriesRequest(BaseModel):
    visited_only: bool = False

@app.post("/list_countries", summary="List countries")
def list_countries(req: CountriesRequest) -> Any:
    params = {"visited": "true"} if req.visited_only else {}
    data = client.get("/api/countries/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class RegionsRequest(BaseModel):
    country_code: str | None = None

@app.post("/list_visited_regions", summary="List visited regions")
def list_visited_regions(req: RegionsRequest) -> Any:
    params = {}
    if req.country_code: params["country"] = req.country_code
    data = client.get("/api/visitedregion/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class MarkRegionRequest(BaseModel):
    region_id: str

@app.post("/mark_region_visited", summary="Mark a region as visited")
def mark_region_visited(req: MarkRegionRequest) -> Any:
    return client.post("/api/visitedregion/", {"region": req.region_id})


@app.post("/unmark_region_visited", summary="Unmark a region as visited")
def unmark_region_visited(req: DeleteRequest) -> Any:
    client.delete(f"/api/visitedregion/{req.id}/")
    return {"deleted": req.id}


class CitiesRequest(BaseModel):
    region_id: str | None = None

@app.post("/list_visited_cities", summary="List visited cities")
def list_visited_cities(req: CitiesRequest) -> Any:
    params = {}
    if req.region_id: params["region"] = req.region_id
    data = client.get("/api/visitedcity/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class MarkCityRequest(BaseModel):
    city_id: str

@app.post("/mark_city_visited", summary="Mark a city as visited")
def mark_city_visited(req: MarkCityRequest) -> Any:
    return client.post("/api/visitedcity/", {"city": req.city_id})


@app.post("/unmark_city_visited", summary="Unmark a city as visited")
def unmark_city_visited(req: DeleteRequest) -> Any:
    client.delete(f"/api/visitedcity/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

class ListNotesRequest(BaseModel):
    collection_id: str | None = None

@app.post("/list_notes", summary="List notes")
def list_notes(req: ListNotesRequest) -> Any:
    params = {}
    if req.collection_id: params["collection"] = req.collection_id
    data = client.get("/api/notes/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class GetNoteRequest(BaseModel):
    note_id: str

@app.post("/get_note", summary="Get a note by ID")
def get_note(req: GetNoteRequest) -> Any:
    return client.get(f"/api/notes/{req.note_id}/")


class CreateNoteRequest(BaseModel):
    collection_id: str
    name: str
    content: str = ""
    date: str | None = None
    links: list[str] | None = None

@app.post("/create_note", summary="Create a note")
def create_note(req: CreateNoteRequest) -> Any:
    payload: dict = {"collection": req.collection_id, "name": req.name, "content": req.content}
    if req.date: payload["date"] = req.date
    if req.links: payload["links"] = req.links
    return client.post("/api/notes/", payload)


class UpdateNoteRequest(BaseModel):
    note_id: str
    name: str | None = None
    content: str | None = None
    date: str | None = None
    links: list[str] | None = None

@app.post("/update_note", summary="Update a note")
def update_note(req: UpdateNoteRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.content is not None: payload["content"] = req.content
    if req.date is not None: payload["date"] = req.date
    if req.links is not None: payload["links"] = req.links
    return client.patch(f"/api/notes/{req.note_id}/", payload)


@app.post("/delete_note", summary="Delete a note")
def delete_note(req: DeleteRequest) -> Any:
    client.delete(f"/api/notes/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Lodging
# ---------------------------------------------------------------------------

class ListLodgingRequest(BaseModel):
    collection_id: str | None = None

@app.post("/list_lodging", summary="List lodging records")
def list_lodging(req: ListLodgingRequest) -> Any:
    params = {}
    if req.collection_id: params["collection"] = req.collection_id
    data = client.get("/api/lodging/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class CreateLodgingRequest(BaseModel):
    name: str
    collection_id: str | None = None
    lodging_type: str = "hotel"
    check_in: str | None = None
    check_out: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    reservation_number: str = ""
    link: str = ""
    cost: float | None = None
    currency: str = "USD"

@app.post("/create_lodging", summary="Create a lodging record")
def create_lodging(req: CreateLodgingRequest) -> Any:
    payload: dict = {"name": req.name, "type": req.lodging_type,
                     "reservation_number": req.reservation_number, "link": req.link}
    if req.collection_id: payload["collection"] = req.collection_id
    if req.check_in: payload["check_in"] = req.check_in
    if req.check_out: payload["check_out"] = req.check_out
    if req.latitude is not None: payload["latitude"] = req.latitude
    if req.longitude is not None: payload["longitude"] = req.longitude
    if req.cost is not None:
        payload["cost"] = req.cost
        payload["currency"] = req.currency
    return client.post("/api/lodging/", payload)


class UpdateLodgingRequest(BaseModel):
    lodging_id: str
    name: str | None = None
    lodging_type: str | None = None
    check_in: str | None = None
    check_out: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    reservation_number: str | None = None
    link: str | None = None
    cost: float | None = None
    currency: str | None = None

@app.post("/update_lodging", summary="Update a lodging record")
def update_lodging(req: UpdateLodgingRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.lodging_type is not None: payload["type"] = req.lodging_type
    if req.check_in is not None: payload["check_in"] = req.check_in
    if req.check_out is not None: payload["check_out"] = req.check_out
    if req.latitude is not None: payload["latitude"] = req.latitude
    if req.longitude is not None: payload["longitude"] = req.longitude
    if req.reservation_number is not None: payload["reservation_number"] = req.reservation_number
    if req.link is not None: payload["link"] = req.link
    if req.cost is not None: payload["cost"] = req.cost
    if req.currency is not None: payload["currency"] = req.currency
    return client.patch(f"/api/lodging/{req.lodging_id}/", payload)


@app.post("/delete_lodging", summary="Delete a lodging record")
def delete_lodging(req: DeleteRequest) -> Any:
    client.delete(f"/api/lodging/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Transportation
# ---------------------------------------------------------------------------

class ListTransportationRequest(BaseModel):
    collection_id: str | None = None

@app.post("/list_transportation", summary="List transportation records")
def list_transportation(req: ListTransportationRequest) -> Any:
    params = {}
    if req.collection_id: params["collection"] = req.collection_id
    data = client.get("/api/transportations/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class CreateTransportationRequest(BaseModel):
    name: str
    transport_type: str
    collection_id: str | None = None
    departure_location: str = ""
    arrival_location: str = ""
    departure_time: str | None = None
    arrival_time: str | None = None
    flight_number: str = ""
    is_public: bool = False
    cost: float | None = None
    currency: str = "USD"

@app.post("/create_transportation", summary="Create a transportation record")
def create_transportation(req: CreateTransportationRequest) -> Any:
    payload: dict = {"name": req.name, "type": req.transport_type,
                     "from_location": req.departure_location, "to_location": req.arrival_location,
                     "flight_number": req.flight_number, "is_public": req.is_public}
    if req.collection_id: payload["collection"] = req.collection_id
    if req.departure_time: payload["date"] = req.departure_time
    if req.arrival_time: payload["end_date"] = req.arrival_time
    if req.cost is not None:
        payload["cost"] = req.cost
        payload["currency"] = req.currency
    return client.post("/api/transportations/", payload)


class UpdateTransportationRequest(BaseModel):
    transportation_id: str
    name: str | None = None
    transport_type: str | None = None
    departure_location: str | None = None
    arrival_location: str | None = None
    departure_time: str | None = None
    arrival_time: str | None = None
    flight_number: str | None = None
    is_public: bool | None = None
    cost: float | None = None
    currency: str | None = None

@app.post("/update_transportation", summary="Update a transportation record")
def update_transportation(req: UpdateTransportationRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.transport_type is not None: payload["type"] = req.transport_type
    if req.departure_location is not None: payload["from_location"] = req.departure_location
    if req.arrival_location is not None: payload["to_location"] = req.arrival_location
    if req.departure_time is not None: payload["date"] = req.departure_time
    if req.arrival_time is not None: payload["end_date"] = req.arrival_time
    if req.flight_number is not None: payload["flight_number"] = req.flight_number
    if req.is_public is not None: payload["is_public"] = req.is_public
    if req.cost is not None: payload["cost"] = req.cost
    if req.currency is not None: payload["currency"] = req.currency
    return client.patch(f"/api/transportations/{req.transportation_id}/", payload)


@app.post("/delete_transportation", summary="Delete a transportation record")
def delete_transportation(req: DeleteRequest) -> Any:
    client.delete(f"/api/transportations/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Checklists & items
# ---------------------------------------------------------------------------

class ListChecklistsRequest(BaseModel):
    collection_id: str | None = None

@app.post("/list_checklists", summary="List checklists")
def list_checklists(req: ListChecklistsRequest) -> Any:
    params = {}
    if req.collection_id: params["collection"] = req.collection_id
    data = client.get("/api/checklists/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class CreateChecklistRequest(BaseModel):
    name: str
    collection_id: str | None = None

@app.post("/create_checklist", summary="Create a checklist")
def create_checklist(req: CreateChecklistRequest) -> Any:
    payload: dict = {"name": req.name}
    if req.collection_id: payload["collection"] = req.collection_id
    return client.post("/api/checklists/", payload)


class UpdateChecklistRequest(BaseModel):
    checklist_id: str
    name: str

@app.post("/update_checklist", summary="Rename a checklist")
def update_checklist(req: UpdateChecklistRequest) -> Any:
    return client.patch(f"/api/checklists/{req.checklist_id}/", {"name": req.name})


@app.post("/delete_checklist", summary="Delete a checklist")
def delete_checklist(req: DeleteRequest) -> Any:
    client.delete(f"/api/checklists/{req.id}/")
    return {"deleted": req.id}


class ListChecklistItemsRequest(BaseModel):
    checklist_id: str

@app.post("/list_checklist_items", summary="List items in a checklist")
def list_checklist_items(req: ListChecklistItemsRequest) -> Any:
    data = client.get("/api/checklistitems/", {"checklist": req.checklist_id})
    return data.get("results", data) if isinstance(data, dict) else data


class CreateChecklistItemRequest(BaseModel):
    checklist_id: str
    name: str
    is_checked: bool = False

@app.post("/create_checklist_item", summary="Add a checklist item")
def create_checklist_item(req: CreateChecklistItemRequest) -> Any:
    return client.post("/api/checklistitems/",
                       {"checklist": req.checklist_id, "name": req.name, "is_checked": req.is_checked})


class UpdateChecklistItemRequest(BaseModel):
    item_id: str
    name: str | None = None
    is_checked: bool | None = None

@app.post("/update_checklist_item", summary="Update a checklist item")
def update_checklist_item(req: UpdateChecklistItemRequest) -> Any:
    payload: dict = {}
    if req.name is not None: payload["name"] = req.name
    if req.is_checked is not None: payload["is_checked"] = req.is_checked
    return client.patch(f"/api/checklistitems/{req.item_id}/", payload)


@app.post("/delete_checklist_item", summary="Delete a checklist item")
def delete_checklist_item(req: DeleteRequest) -> Any:
    client.delete(f"/api/checklistitems/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------

@app.get("/list_categories", summary="List categories")
def list_categories() -> Any:
    data = client.get("/api/categories/")
    return data.get("results", data) if isinstance(data, dict) else data


class CreateCategoryRequest(BaseModel):
    name: str
    display_name: str = ""
    icon: str = ""

@app.post("/create_category", summary="Create a category")
def create_category(req: CreateCategoryRequest) -> Any:
    payload: dict = {"name": req.name}
    if req.display_name: payload["display_name"] = req.display_name
    if req.icon: payload["icon"] = req.icon
    return client.post("/api/categories/", payload)


@app.post("/delete_category", summary="Delete a category")
def delete_category(req: DeleteRequest) -> Any:
    client.delete(f"/api/categories/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Activities
# ---------------------------------------------------------------------------

class ListActivitiesRequest(BaseModel):
    location_id: str | None = None

@app.post("/list_activities", summary="List activities")
def list_activities(req: ListActivitiesRequest) -> Any:
    params = {}
    if req.location_id: params["location"] = req.location_id
    data = client.get("/api/activities/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class CreateActivityRequest(BaseModel):
    location_id: str
    name: str
    activity_type: str = "hiking"
    date: str | None = None
    duration: int | None = None
    distance: float | None = None
    elevation_gain: float | None = None
    notes: str = ""

@app.post("/create_activity", summary="Record an activity")
def create_activity(req: CreateActivityRequest) -> Any:
    payload: dict = {"location": req.location_id, "name": req.name,
                     "activity_type": req.activity_type, "notes": req.notes}
    if req.date: payload["date"] = req.date
    if req.duration is not None: payload["duration"] = req.duration
    if req.distance is not None: payload["distance"] = req.distance
    if req.elevation_gain is not None: payload["elevation_gain"] = req.elevation_gain
    return client.post("/api/activities/", payload)


@app.post("/delete_activity", summary="Delete an activity")
def delete_activity(req: DeleteRequest) -> Any:
    client.delete(f"/api/activities/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Trails
# ---------------------------------------------------------------------------

class ListTrailsRequest(BaseModel):
    location_id: str | None = None

@app.post("/list_trails", summary="List trails")
def list_trails(req: ListTrailsRequest) -> Any:
    params = {}
    if req.location_id: params["location"] = req.location_id
    data = client.get("/api/trails/", params)
    return data.get("results", data) if isinstance(data, dict) else data


class CreateTrailRequest(BaseModel):
    location_id: str
    name: str
    description: str = ""
    link: str = ""
    difficulty: str | None = None
    distance: float | None = None
    elevation_gain: float | None = None

@app.post("/create_trail", summary="Add a trail")
def create_trail(req: CreateTrailRequest) -> Any:
    payload: dict = {"location": req.location_id, "name": req.name,
                     "description": req.description, "link": req.link}
    if req.difficulty: payload["difficulty"] = req.difficulty
    if req.distance is not None: payload["distance"] = req.distance
    if req.elevation_gain is not None: payload["elevation_gain"] = req.elevation_gain
    return client.post("/api/trails/", payload)


@app.post("/delete_trail", summary="Delete a trail")
def delete_trail(req: DeleteRequest) -> Any:
    client.delete(f"/api/trails/{req.id}/")
    return {"deleted": req.id}


# ---------------------------------------------------------------------------
# Reverse geocode
# ---------------------------------------------------------------------------

class ReverseGeocodeRequest(BaseModel):
    latitude: float
    longitude: float

@app.post("/reverse_geocode", summary="Reverse geocode coordinates")
def reverse_geocode(req: ReverseGeocodeRequest) -> Any:
    return client.get("/api/reverse-geocode/", {"lat": req.latitude, "lon": req.longitude})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    port = int(os.environ.get("MCP_PORT", "3001"))
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
