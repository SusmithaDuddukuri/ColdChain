from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import AccidentReport

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "damage_estimate_inr": "damage_estimate_inr",
    "injuries_count": "injuries_count",
    "location_text": "location_text",
    "cargo_affected": "cargo_affected",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "location_text",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = AccidentReport.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in AccidentReport.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    cargo_affected = params.get("cargo_affected", "")
    if cargo_affected in ("yes", "no"):
        queryset = queryset.filter(cargo_affected=cargo_affected == "yes")
    damage_estimate_inr_from = parse_number(params.get("damage_estimate_inr_from", ""))
    if damage_estimate_inr_from is not None:
        queryset = queryset.filter(damage_estimate_inr__gte=damage_estimate_inr_from)
    damage_estimate_inr_to = parse_number(params.get("damage_estimate_inr_to", ""))
    if damage_estimate_inr_to is not None:
        queryset = queryset.filter(damage_estimate_inr__lte=damage_estimate_inr_to)
    injuries_count_from = parse_whole(params.get("injuries_count_from", ""))
    if injuries_count_from is not None:
        queryset = queryset.filter(injuries_count__gte=injuries_count_from)
    injuries_count_to = parse_whole(params.get("injuries_count_to", ""))
    if injuries_count_to is not None:
        queryset = queryset.filter(injuries_count__lte=injuries_count_to)
    priority_rank_from = parse_whole(params.get("priority_rank_from", ""))
    if priority_rank_from is not None:
        queryset = queryset.filter(priority_rank__gte=priority_rank_from)
    priority_rank_to = parse_whole(params.get("priority_rank_to", ""))
    if priority_rank_to is not None:
        queryset = queryset.filter(priority_rank__lte=priority_rank_to)
    review_on_from = parse_day(params.get("review_on_from", ""))
    if review_on_from is not None:
        queryset = queryset.filter(review_on__gte=review_on_from)
    review_on_to = parse_day(params.get("review_on_to", ""))
    if review_on_to is not None:
        queryset = queryset.filter(review_on__lte=review_on_to)
    sort = params.get("sort", "")
    descending = sort.startswith("-")
    column = SORT_FIELDS.get(sort.lstrip("-"))
    if column:
        queryset = queryset.order_by(f"-{column}" if descending else column, "-id")
    return queryset
