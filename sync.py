import json
import os

from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator

HOW_MANY = 50  # how many recent activities to keep

key = os.environ["GARMIN_PERSONAL_API_KEY"]

with PersonalApiAuthenticator() as auth:
    token = auth.obtain_token(key)

with GarminPersonalApiClient(token.access_token) as client:
    result = client.search_activities(start=0, limit=HOW_MANY)

if isinstance(result, dict):
    result = result.get("activityList") or result.get("activities") or []

activities = []
for a in result:
    activity_type = a.get("activityType") or {}
    distance_m = a.get("distance") or 0
    duration_s = a.get("duration") or 0
    # Only safe summary numbers are kept: no GPS points or start location.
    activities.append({
        "name": a.get("activityName") or "Activity",
        "type": (activity_type.get("typeKey") or "other").replace("_", " "),
        "date": (a.get("startTimeLocal") or "")[:16],
        "distance_km": round(distance_m / 1000, 2),
        "duration_min": round(duration_s / 60, 1),
        "avg_hr": a.get("averageHR"),
        "elevation_m": round(a["elevationGain"]) if a.get("elevationGain") else None,
        "calories": round(a["calories"]) if a.get("calories") else None,
    })

with open("activities.json", "w", encoding="utf-8") as f:
    json.dump(activities, f, indent=2)

print(f"Saved {len(activities)} activities")
