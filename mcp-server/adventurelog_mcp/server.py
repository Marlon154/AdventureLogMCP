"""MCP server for AdventureLog — exposes travel data as tools for LLM agents."""

import json
import os
from mcp.server.fastmcp import FastMCP
from adventurelog_mcp import client

mcp = FastMCP("AdventureLog")


# ---------------------------------------------------------------------------
# Locations (adventures)
# ---------------------------------------------------------------------------

@mcp.tool()
def list_locations(
    include_public: bool = False,
    collection_id: str | None = None,
    category_id: str | None = None,
    tag: str | None = None,
    visited: bool | None = None,
    order_by: str = "-updated_at",
    limit: int = 50,
) -> str:
    """List locations (adventures). Returns up to `limit` results.

    Args:
        include_public: When True, include public locations from other users.
        collection_id: Filter to locations in a specific collection UUID.
        category_id: Filter by category ID.
        tag: Filter by tag string.
        visited: True = visited only, False = unvisited only, None = all.
        order_by: Sort field. Prefix with '-' for descending. Options: name, updated_at, rating.
        limit: Max number of results (1-200).
    """
    params: dict = {"order_by": order_by, "limit": min(limit, 200)}
    if include_public:
        params["include_public"] = "true"
    if collection_id:
        params["collection"] = collection_id
    if category_id:
        params["category"] = category_id
    if tag:
        params["tag"] = tag
    if visited is not None:
        params["visited"] = "true" if visited else "false"

    data = client.get("/api/locations/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def get_location(location_id: str) -> str:
    """Get full details of a single location by its UUID.

    Args:
        location_id: UUID of the location.
    """
    data = client.get(f"/api/locations/{location_id}/")
    return json.dumps(data, indent=2)


@mcp.tool()
def create_location(
    name: str,
    description: str = "",
    latitude: float | None = None,
    longitude: float | None = None,
    rating: float | None = None,
    link: str = "",
    is_public: bool = False,
    tags: list[str] | None = None,
    collection_ids: list[str] | None = None,
    category_id: str | None = None,
    cost: float | None = None,
    currency: str = "USD",
) -> str:
    """Create a new location / adventure.

    Args:
        name: Location name (required).
        description: Free-text description.
        latitude: Decimal latitude (-90 to 90).
        longitude: Decimal longitude (-180 to 180).
        rating: Rating from 0 to 5.
        link: URL related to the location.
        is_public: Whether visible to other users.
        tags: List of tag strings.
        collection_ids: List of collection UUIDs to add the location to.
        category_id: UUID of the category to assign.
        cost: Cost associated with the location.
        currency: ISO 4217 currency code, e.g. "USD", "EUR".
    """
    payload: dict = {
        "name": name,
        "description": description,
        "is_public": is_public,
        "link": link,
    }
    if latitude is not None:
        payload["latitude"] = latitude
    if longitude is not None:
        payload["longitude"] = longitude
    if rating is not None:
        payload["rating"] = rating
    if tags:
        payload["tags"] = tags
    if collection_ids:
        payload["collections"] = collection_ids
    if category_id:
        payload["category"] = category_id
    if cost is not None:
        payload["cost"] = cost
        payload["currency"] = currency

    data = client.post("/api/locations/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_location(
    location_id: str,
    name: str | None = None,
    description: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    rating: float | None = None,
    link: str | None = None,
    is_public: bool | None = None,
    tags: list[str] | None = None,
    category_id: str | None = None,
    cost: float | None = None,
    currency: str | None = None,
) -> str:
    """Update fields on an existing location.

    Args:
        location_id: UUID of the location to update.
        name: New name.
        description: New description.
        latitude: New latitude.
        longitude: New longitude.
        rating: New rating (0–5).
        link: New URL.
        is_public: Change visibility.
        tags: Replace tag list.
        category_id: UUID of the new category.
        cost: Updated cost.
        currency: ISO 4217 currency code.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if description is not None:
        payload["description"] = description
    if latitude is not None:
        payload["latitude"] = latitude
    if longitude is not None:
        payload["longitude"] = longitude
    if rating is not None:
        payload["rating"] = rating
    if link is not None:
        payload["link"] = link
    if is_public is not None:
        payload["is_public"] = is_public
    if tags is not None:
        payload["tags"] = tags
    if category_id is not None:
        payload["category"] = category_id
    if cost is not None:
        payload["cost"] = cost
    if currency is not None:
        payload["currency"] = currency

    data = client.patch(f"/api/locations/{location_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_location(location_id: str) -> str:
    """Permanently delete a location.

    Args:
        location_id: UUID of the location to delete.
    """
    client.delete(f"/api/locations/{location_id}/")
    return json.dumps({"deleted": location_id})


# ---------------------------------------------------------------------------
# Visits
# ---------------------------------------------------------------------------

@mcp.tool()
def list_visits(location_id: str | None = None) -> str:
    """List visits, optionally filtered to a specific location.

    Args:
        location_id: UUID of the location to filter visits by. Omit for all visits.
    """
    params = {}
    if location_id:
        params["location"] = location_id
    data = client.get("/api/visits/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def add_visit(
    location_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    timezone: str = "UTC",
    notes: str = "",
) -> str:
    """Record a visit to a location.

    Args:
        location_id: UUID of the location visited.
        start_date: ISO 8601 date string (YYYY-MM-DD). Omit for undated visit.
        end_date: ISO 8601 date string. Defaults to start_date if omitted.
        timezone: Timezone name, e.g. "Europe/Berlin". Defaults to "UTC".
        notes: Optional notes about the visit.
    """
    payload: dict = {"location": location_id, "timezone": timezone, "notes": notes}
    if start_date:
        payload["start_date"] = start_date
        payload["end_date"] = end_date or start_date
    data = client.post("/api/visits/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_visit(
    visit_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    timezone: str | None = None,
    notes: str | None = None,
) -> str:
    """Update an existing visit record.

    Args:
        visit_id: UUID of the visit to update.
        start_date: ISO 8601 date string (YYYY-MM-DD).
        end_date: ISO 8601 date string.
        timezone: Timezone name, e.g. "Europe/Berlin".
        notes: Notes about the visit.
    """
    payload: dict = {}
    if start_date is not None:
        payload["start_date"] = start_date
    if end_date is not None:
        payload["end_date"] = end_date
    if timezone is not None:
        payload["timezone"] = timezone
    if notes is not None:
        payload["notes"] = notes
    data = client.patch(f"/api/visits/{visit_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_visit(visit_id: str) -> str:
    """Delete a visit record.

    Args:
        visit_id: UUID of the visit to delete.
    """
    client.delete(f"/api/visits/{visit_id}/")
    return json.dumps({"deleted": visit_id})


# ---------------------------------------------------------------------------
# Collections (trips / itineraries)
# ---------------------------------------------------------------------------

@mcp.tool()
def list_collections(limit: int = 50) -> str:
    """List trip collections / itineraries.

    Args:
        limit: Max results to return (1–200).
    """
    data = client.get("/api/collections/", {"limit": min(limit, 200)})
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def get_collection(collection_id: str) -> str:
    """Get full details of a collection including its locations and itinerary items.

    Args:
        collection_id: UUID of the collection.
    """
    data = client.get(f"/api/collections/{collection_id}/")
    return json.dumps(data, indent=2)


@mcp.tool()
def create_collection(
    name: str,
    description: str = "",
    start_date: str | None = None,
    end_date: str | None = None,
    is_public: bool = False,
    status: str | None = None,
) -> str:
    """Create a new trip collection / itinerary.

    Args:
        name: Collection name.
        description: Optional description.
        start_date: ISO 8601 date (YYYY-MM-DD).
        end_date: ISO 8601 date (YYYY-MM-DD).
        is_public: Whether the collection is publicly visible.
        status: Collection status label, e.g. "planned", "active", "completed".
    """
    payload: dict = {"name": name, "description": description, "is_public": is_public}
    if start_date:
        payload["start_date"] = start_date
    if end_date:
        payload["end_date"] = end_date
    if status:
        payload["status"] = status
    data = client.post("/api/collections/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_collection(
    collection_id: str,
    name: str | None = None,
    description: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    is_public: bool | None = None,
    status: str | None = None,
) -> str:
    """Update fields on an existing collection.

    Args:
        collection_id: UUID of the collection to update.
        name: New name.
        description: New description.
        start_date: ISO 8601 date (YYYY-MM-DD).
        end_date: ISO 8601 date (YYYY-MM-DD).
        is_public: Change visibility.
        status: New status label.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if description is not None:
        payload["description"] = description
    if start_date is not None:
        payload["start_date"] = start_date
    if end_date is not None:
        payload["end_date"] = end_date
    if is_public is not None:
        payload["is_public"] = is_public
    if status is not None:
        payload["status"] = status
    data = client.patch(f"/api/collections/{collection_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_collection(collection_id: str) -> str:
    """Permanently delete a collection.

    Args:
        collection_id: UUID of the collection to delete.
    """
    client.delete(f"/api/collections/{collection_id}/")
    return json.dumps({"deleted": collection_id})


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

@mcp.tool()
def search(query: str) -> str:
    """Full-text search across locations, collections, notes, and more.

    Args:
        query: Search term.
    """
    data = client.get("/api/search/", {"query": query})
    return json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

@mcp.tool()
def get_travel_stats() -> str:
    """Return travel statistics: total locations, visited countries, km travelled, etc."""
    data = client.get("/api/stats/")
    return json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# World travel (countries / regions)
# ---------------------------------------------------------------------------

@mcp.tool()
def list_countries(visited_only: bool = False) -> str:
    """List countries, optionally filtered to visited ones.

    Args:
        visited_only: When True, return only countries the user has visited.
    """
    params = {}
    if visited_only:
        params["visited"] = "true"
    data = client.get("/api/countries/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def list_visited_regions(country_code: str | None = None) -> str:
    """List regions (states/provinces) the user has visited.

    Args:
        country_code: ISO2 country code to filter by, e.g. "DE". Omit for all.
    """
    params = {}
    if country_code:
        params["country"] = country_code
    data = client.get("/api/visitedregion/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def mark_region_visited(region_id: str) -> str:
    """Mark a region (state/province) as visited in the world travel book.

    Args:
        region_id: ID of the region. Use list_visited_regions or list_countries to find region IDs.
    """
    data = client.post("/api/visitedregion/", {"region": region_id})
    return json.dumps(data, indent=2)


@mcp.tool()
def unmark_region_visited(visited_region_id: str) -> str:
    """Remove a region from the visited list.

    Args:
        visited_region_id: UUID of the visited-region record (from list_visited_regions).
    """
    client.delete(f"/api/visitedregion/{visited_region_id}/")
    return json.dumps({"deleted": visited_region_id})


@mcp.tool()
def list_visited_cities(region_id: str | None = None) -> str:
    """List cities the user has marked as visited.

    Args:
        region_id: Filter to cities in a specific region. Omit for all.
    """
    params = {}
    if region_id:
        params["region"] = region_id
    data = client.get("/api/visitedcity/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def mark_city_visited(city_id: str) -> str:
    """Mark a city as visited in the world travel book.

    Args:
        city_id: ID of the city.
    """
    data = client.post("/api/visitedcity/", {"city": city_id})
    return json.dumps(data, indent=2)


@mcp.tool()
def unmark_city_visited(visited_city_id: str) -> str:
    """Remove a city from the visited list.

    Args:
        visited_city_id: UUID of the visited-city record (from list_visited_cities).
    """
    client.delete(f"/api/visitedcity/{visited_city_id}/")
    return json.dumps({"deleted": visited_city_id})


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

@mcp.tool()
def list_notes(collection_id: str | None = None) -> str:
    """List trip notes, optionally filtered to a collection.

    Args:
        collection_id: UUID of the collection to filter notes by.
    """
    params = {}
    if collection_id:
        params["collection"] = collection_id
    data = client.get("/api/notes/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def get_note(note_id: str) -> str:
    """Get full details of a single note.

    Args:
        note_id: UUID of the note.
    """
    data = client.get(f"/api/notes/{note_id}/")
    return json.dumps(data, indent=2)


@mcp.tool()
def create_note(
    collection_id: str,
    name: str,
    content: str = "",
    date: str | None = None,
    links: list[str] | None = None,
) -> str:
    """Create a note inside a collection.

    Args:
        collection_id: UUID of the parent collection.
        name: Note title.
        content: Note body text.
        date: ISO 8601 date (YYYY-MM-DD) to associate with the note.
        links: List of URLs to attach.
    """
    payload: dict = {
        "collection": collection_id,
        "name": name,
        "content": content,
    }
    if date:
        payload["date"] = date
    if links:
        payload["links"] = links
    data = client.post("/api/notes/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_note(
    note_id: str,
    name: str | None = None,
    content: str | None = None,
    date: str | None = None,
    links: list[str] | None = None,
) -> str:
    """Update an existing note.

    Args:
        note_id: UUID of the note to update.
        name: New title.
        content: New body text.
        date: ISO 8601 date (YYYY-MM-DD).
        links: Replace list of URLs.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if content is not None:
        payload["content"] = content
    if date is not None:
        payload["date"] = date
    if links is not None:
        payload["links"] = links
    data = client.patch(f"/api/notes/{note_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_note(note_id: str) -> str:
    """Delete a note.

    Args:
        note_id: UUID of the note to delete.
    """
    client.delete(f"/api/notes/{note_id}/")
    return json.dumps({"deleted": note_id})


# ---------------------------------------------------------------------------
# Lodging
# ---------------------------------------------------------------------------

@mcp.tool()
def list_lodging(collection_id: str | None = None) -> str:
    """List lodging records, optionally filtered to a collection.

    Args:
        collection_id: UUID of the collection to filter by.
    """
    params = {}
    if collection_id:
        params["collection"] = collection_id
    data = client.get("/api/lodging/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_lodging(
    name: str,
    collection_id: str | None = None,
    lodging_type: str = "hotel",
    check_in: str | None = None,
    check_out: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    reservation_number: str = "",
    link: str = "",
    cost: float | None = None,
    currency: str = "USD",
) -> str:
    """Record a lodging / accommodation.

    Args:
        name: Name of the accommodation.
        collection_id: UUID of the parent collection.
        lodging_type: One of: hotel, hostel, motel, bnb, campground, cabin, resort, other.
        check_in: ISO 8601 datetime (YYYY-MM-DDTHH:MM:SS).
        check_out: ISO 8601 datetime.
        latitude: Decimal latitude.
        longitude: Decimal longitude.
        reservation_number: Booking reference.
        link: Booking URL.
        cost: Price for the stay.
        currency: ISO 4217 currency code, e.g. "USD", "EUR".
    """
    payload: dict = {
        "name": name,
        "type": lodging_type,
        "reservation_number": reservation_number,
        "link": link,
    }
    if collection_id:
        payload["collection"] = collection_id
    if check_in:
        payload["check_in"] = check_in
    if check_out:
        payload["check_out"] = check_out
    if latitude is not None:
        payload["latitude"] = latitude
    if longitude is not None:
        payload["longitude"] = longitude
    if cost is not None:
        payload["cost"] = cost
        payload["currency"] = currency
    data = client.post("/api/lodging/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_lodging(
    lodging_id: str,
    name: str | None = None,
    lodging_type: str | None = None,
    check_in: str | None = None,
    check_out: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    reservation_number: str | None = None,
    link: str | None = None,
    cost: float | None = None,
    currency: str | None = None,
) -> str:
    """Update an existing lodging record.

    Args:
        lodging_id: UUID of the lodging to update.
        name: New name.
        lodging_type: New type (hotel, hostel, motel, bnb, campground, cabin, resort, other).
        check_in: ISO 8601 datetime.
        check_out: ISO 8601 datetime.
        latitude: New latitude.
        longitude: New longitude.
        reservation_number: New booking reference.
        link: New booking URL.
        cost: Updated price.
        currency: ISO 4217 currency code.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if lodging_type is not None:
        payload["type"] = lodging_type
    if check_in is not None:
        payload["check_in"] = check_in
    if check_out is not None:
        payload["check_out"] = check_out
    if latitude is not None:
        payload["latitude"] = latitude
    if longitude is not None:
        payload["longitude"] = longitude
    if reservation_number is not None:
        payload["reservation_number"] = reservation_number
    if link is not None:
        payload["link"] = link
    if cost is not None:
        payload["cost"] = cost
    if currency is not None:
        payload["currency"] = currency
    data = client.patch(f"/api/lodging/{lodging_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_lodging(lodging_id: str) -> str:
    """Delete a lodging record.

    Args:
        lodging_id: UUID of the lodging to delete.
    """
    client.delete(f"/api/lodging/{lodging_id}/")
    return json.dumps({"deleted": lodging_id})


# ---------------------------------------------------------------------------
# Transportation
# ---------------------------------------------------------------------------

@mcp.tool()
def list_transportation(collection_id: str | None = None) -> str:
    """List transportation records, optionally filtered to a collection.

    Args:
        collection_id: UUID of the collection to filter by.
    """
    params = {}
    if collection_id:
        params["collection"] = collection_id
    data = client.get("/api/transportations/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_transportation(
    name: str,
    transport_type: str,
    collection_id: str | None = None,
    departure_location: str = "",
    arrival_location: str = "",
    departure_time: str | None = None,
    arrival_time: str | None = None,
    flight_number: str = "",
    is_public: bool = False,
    cost: float | None = None,
    currency: str = "USD",
) -> str:
    """Record a transportation leg (flight, train, bus, etc.).

    Args:
        name: Descriptive name, e.g. "Berlin → Paris".
        transport_type: One of: car, plane, train, bus, boat, bike, walking, other.
        collection_id: UUID of the parent collection.
        departure_location: Departure city / airport code.
        arrival_location: Arrival city / airport code.
        departure_time: ISO 8601 datetime.
        arrival_time: ISO 8601 datetime.
        flight_number: Flight or booking reference.
        is_public: Visibility.
        cost: Price of the journey.
        currency: ISO 4217 currency code.
    """
    payload: dict = {
        "name": name,
        "type": transport_type,
        "from_location": departure_location,
        "to_location": arrival_location,
        "flight_number": flight_number,
        "is_public": is_public,
    }
    if collection_id:
        payload["collection"] = collection_id
    if departure_time:
        payload["date"] = departure_time
    if arrival_time:
        payload["end_date"] = arrival_time
    if cost is not None:
        payload["cost"] = cost
        payload["currency"] = currency
    data = client.post("/api/transportations/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_transportation(
    transportation_id: str,
    name: str | None = None,
    transport_type: str | None = None,
    departure_location: str | None = None,
    arrival_location: str | None = None,
    departure_time: str | None = None,
    arrival_time: str | None = None,
    flight_number: str | None = None,
    is_public: bool | None = None,
    cost: float | None = None,
    currency: str | None = None,
) -> str:
    """Update an existing transportation record.

    Args:
        transportation_id: UUID of the transportation to update.
        name: New name.
        transport_type: New type (car, plane, train, bus, boat, bike, walking, other).
        departure_location: New departure city / airport.
        arrival_location: New arrival city / airport.
        departure_time: ISO 8601 datetime.
        arrival_time: ISO 8601 datetime.
        flight_number: New flight or booking reference.
        is_public: Change visibility.
        cost: Updated price.
        currency: ISO 4217 currency code.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if transport_type is not None:
        payload["type"] = transport_type
    if departure_location is not None:
        payload["from_location"] = departure_location
    if arrival_location is not None:
        payload["to_location"] = arrival_location
    if departure_time is not None:
        payload["date"] = departure_time
    if arrival_time is not None:
        payload["end_date"] = arrival_time
    if flight_number is not None:
        payload["flight_number"] = flight_number
    if is_public is not None:
        payload["is_public"] = is_public
    if cost is not None:
        payload["cost"] = cost
    if currency is not None:
        payload["currency"] = currency
    data = client.patch(f"/api/transportations/{transportation_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_transportation(transportation_id: str) -> str:
    """Delete a transportation record.

    Args:
        transportation_id: UUID of the transportation to delete.
    """
    client.delete(f"/api/transportations/{transportation_id}/")
    return json.dumps({"deleted": transportation_id})


# ---------------------------------------------------------------------------
# Checklists
# ---------------------------------------------------------------------------

@mcp.tool()
def list_checklists(collection_id: str | None = None) -> str:
    """List checklists, optionally filtered to a collection.

    Args:
        collection_id: UUID of the collection.
    """
    params = {}
    if collection_id:
        params["collection"] = collection_id
    data = client.get("/api/checklists/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_checklist(name: str, collection_id: str | None = None) -> str:
    """Create a new checklist.

    Args:
        name: Checklist name.
        collection_id: UUID of the parent collection.
    """
    payload: dict = {"name": name}
    if collection_id:
        payload["collection"] = collection_id
    data = client.post("/api/checklists/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def update_checklist(checklist_id: str, name: str) -> str:
    """Rename a checklist.

    Args:
        checklist_id: UUID of the checklist to update.
        name: New checklist name.
    """
    data = client.patch(f"/api/checklists/{checklist_id}/", {"name": name})
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_checklist(checklist_id: str) -> str:
    """Delete a checklist and all its items.

    Args:
        checklist_id: UUID of the checklist to delete.
    """
    client.delete(f"/api/checklists/{checklist_id}/")
    return json.dumps({"deleted": checklist_id})


# ---------------------------------------------------------------------------
# Checklist items
# ---------------------------------------------------------------------------

@mcp.tool()
def list_checklist_items(checklist_id: str) -> str:
    """List all items in a checklist.

    Args:
        checklist_id: UUID of the checklist.
    """
    data = client.get("/api/checklistitems/", {"checklist": checklist_id})
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_checklist_item(checklist_id: str, name: str, is_checked: bool = False) -> str:
    """Add an item to a checklist.

    Args:
        checklist_id: UUID of the checklist.
        name: Item text.
        is_checked: Initial checked state. Defaults to False.
    """
    data = client.post("/api/checklistitems/", {
        "checklist": checklist_id,
        "name": name,
        "is_checked": is_checked,
    })
    return json.dumps(data, indent=2)


@mcp.tool()
def toggle_checklist_item(item_id: str, is_checked: bool) -> str:
    """Check or uncheck a checklist item.

    Args:
        item_id: UUID of the checklist item.
        is_checked: True to check, False to uncheck.
    """
    data = client.patch(f"/api/checklistitems/{item_id}/", {"is_checked": is_checked})
    return json.dumps(data, indent=2)


@mcp.tool()
def update_checklist_item(item_id: str, name: str | None = None, is_checked: bool | None = None) -> str:
    """Update the name and/or checked state of a checklist item.

    Args:
        item_id: UUID of the checklist item.
        name: New item text.
        is_checked: New checked state.
    """
    payload: dict = {}
    if name is not None:
        payload["name"] = name
    if is_checked is not None:
        payload["is_checked"] = is_checked
    data = client.patch(f"/api/checklistitems/{item_id}/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_checklist_item(item_id: str) -> str:
    """Delete a checklist item.

    Args:
        item_id: UUID of the checklist item to delete.
    """
    client.delete(f"/api/checklistitems/{item_id}/")
    return json.dumps({"deleted": item_id})


# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------

@mcp.tool()
def list_categories() -> str:
    """List location categories defined by the user."""
    data = client.get("/api/categories/")
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_category(name: str, display_name: str = "", icon: str = "") -> str:
    """Create a new location category.

    Args:
        name: Internal name (slug-style, no spaces).
        display_name: Human-readable label shown in the UI.
        icon: Icon identifier used in the UI (emoji or icon name).
    """
    payload: dict = {"name": name}
    if display_name:
        payload["display_name"] = display_name
    if icon:
        payload["icon"] = icon
    data = client.post("/api/categories/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_category(category_id: str) -> str:
    """Delete a category.

    Args:
        category_id: UUID of the category to delete.
    """
    client.delete(f"/api/categories/{category_id}/")
    return json.dumps({"deleted": category_id})


# ---------------------------------------------------------------------------
# Activities
# ---------------------------------------------------------------------------

@mcp.tool()
def list_activities(location_id: str | None = None) -> str:
    """List activities, optionally filtered to a specific location.

    Args:
        location_id: UUID of the location. Omit for all activities.
    """
    params = {}
    if location_id:
        params["location"] = location_id
    data = client.get("/api/activities/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_activity(
    location_id: str,
    name: str,
    activity_type: str = "hiking",
    date: str | None = None,
    duration: int | None = None,
    distance: float | None = None,
    elevation_gain: float | None = None,
    notes: str = "",
) -> str:
    """Record an activity at a location.

    Args:
        location_id: UUID of the location where the activity took place.
        name: Activity name.
        activity_type: Type of activity, e.g. hiking, biking, skiing, kayaking, running, other.
        date: ISO 8601 datetime of the activity.
        duration: Duration in seconds.
        distance: Distance in metres.
        elevation_gain: Elevation gain in metres.
        notes: Free-text notes.
    """
    payload: dict = {
        "location": location_id,
        "name": name,
        "activity_type": activity_type,
        "notes": notes,
    }
    if date:
        payload["date"] = date
    if duration is not None:
        payload["duration"] = duration
    if distance is not None:
        payload["distance"] = distance
    if elevation_gain is not None:
        payload["elevation_gain"] = elevation_gain
    data = client.post("/api/activities/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_activity(activity_id: str) -> str:
    """Delete an activity record.

    Args:
        activity_id: UUID of the activity to delete.
    """
    client.delete(f"/api/activities/{activity_id}/")
    return json.dumps({"deleted": activity_id})


# ---------------------------------------------------------------------------
# Trails
# ---------------------------------------------------------------------------

@mcp.tool()
def list_trails(location_id: str | None = None) -> str:
    """List trails, optionally filtered to a specific location.

    Args:
        location_id: UUID of the location. Omit for all trails.
    """
    params = {}
    if location_id:
        params["location"] = location_id
    data = client.get("/api/trails/", params)
    results = data.get("results", data) if isinstance(data, dict) else data
    return json.dumps(results, indent=2)


@mcp.tool()
def create_trail(
    location_id: str,
    name: str,
    description: str = "",
    link: str = "",
    difficulty: str | None = None,
    distance: float | None = None,
    elevation_gain: float | None = None,
) -> str:
    """Add a trail to a location.

    Args:
        location_id: UUID of the location this trail belongs to.
        name: Trail name.
        description: Free-text description.
        link: URL to external trail resource (e.g. AllTrails).
        difficulty: Trail difficulty, e.g. easy, moderate, hard.
        distance: Distance in metres.
        elevation_gain: Elevation gain in metres.
    """
    payload: dict = {
        "location": location_id,
        "name": name,
        "description": description,
        "link": link,
    }
    if difficulty:
        payload["difficulty"] = difficulty
    if distance is not None:
        payload["distance"] = distance
    if elevation_gain is not None:
        payload["elevation_gain"] = elevation_gain
    data = client.post("/api/trails/", payload)
    return json.dumps(data, indent=2)


@mcp.tool()
def delete_trail(trail_id: str) -> str:
    """Delete a trail.

    Args:
        trail_id: UUID of the trail to delete.
    """
    client.delete(f"/api/trails/{trail_id}/")
    return json.dumps({"deleted": trail_id})


# ---------------------------------------------------------------------------
# Reverse geocode
# ---------------------------------------------------------------------------

@mcp.tool()
def reverse_geocode(latitude: float, longitude: float) -> str:
    """Look up city, region, and country for a coordinate pair.

    Args:
        latitude: Decimal latitude.
        longitude: Decimal longitude.
    """
    data = client.get("/api/reverse-geocode/", {"lat": latitude, "lon": longitude})
    return json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport in ("sse", "streamable-http"):
        port = int(os.environ.get("MCP_PORT", "3001"))
        mcp.run(transport=transport, host="0.0.0.0", port=port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
