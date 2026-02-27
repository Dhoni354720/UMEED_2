from fastapi import APIRouter
from app.config.supabase_client import supabase

router = APIRouter()

@router.get("/{asha_id}")
def get_dashboard(asha_id: str):

    asha = supabase.table("asha_profile").select("*").eq("worker_id", asha_id).execute()
    asha_data = asha.data[0] if asha.data else {"name": "Unknown", "village": "Unknown"}
    # 2️⃣ Get Visits
    visits = supabase.table("visits") \
        .select("*") \
        .eq("asha_id", asha_id) \
        .execute()

    visit_data = visits.data if visits.data else []

    # Risk counts
    high = len([v for v in visit_data if v.get("risk_class") == 2])
    moderate = len([v for v in visit_data if v.get("risk_class") == 1])
    low = len([v for v in visit_data if v.get("risk_class") == 0])

    # Top 5 priority cases
    priority_cases = sorted(
        visit_data,
        key=lambda x: x.get("priority_score", 0),
        reverse=True
    )[:5]

    return {
        "asha_profile": asha.data,
        "priority_summary": {
            "high": high,
            "moderate": moderate,
            "low": low
        },
        "active_cases": priority_cases,
        "total_visits": len(visit_data),
        # ADD THIS SECTION:
        "performance": {
            "activePregnancies": len([v for v in visit_data if v.get("category") == "pregnant"]),
            "childrenUnder3": len([v for v in visit_data if v.get("category") == "child"]),
            "highRiskCases": high
        },
        "total_families": 42 # Or fetch this count from your 'families' table
    }