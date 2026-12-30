from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CarbonEntry

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "source_name": "source_name",
    "co2_kg": "co2_kg",
    "activity_value": "activity_value",
    "verified": "verified",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "source_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = CarbonEntry.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CarbonEntry.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    verified = params.get("verified", "")
    if verified in ("yes", "no"):
        queryset = queryset.filter(verified=verified == "yes")
    co2_kg_from = parse_number(params.get("co2_kg_from", ""))
    if co2_kg_from is not None:
        queryset = queryset.filter(co2_kg__gte=co2_kg_from)
    co2_kg_to = parse_number(params.get("co2_kg_to", ""))
    if co2_kg_to is not None:
        queryset = queryset.filter(co2_kg__lte=co2_kg_to)
    activity_value_from = parse_number(params.get("activity_value_from", ""))
    if activity_value_from is not None:
        queryset = queryset.filter(activity_value__gte=activity_value_from)
    activity_value_to = parse_number(params.get("activity_value_to", ""))
    if activity_value_to is not None:
        queryset = queryset.filter(activity_value__lte=activity_value_to)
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
