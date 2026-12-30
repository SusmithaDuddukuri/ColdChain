from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import BreakdownTicket

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "downtime_hours": "downtime_hours",
    "asset_ref": "asset_ref",
    "roadside": "roadside",
    "repair_cost_inr": "repair_cost_inr",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "asset_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = BreakdownTicket.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in BreakdownTicket.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    roadside = params.get("roadside", "")
    if roadside in ("yes", "no"):
        queryset = queryset.filter(roadside=roadside == "yes")
    downtime_hours_from = parse_number(params.get("downtime_hours_from", ""))
    if downtime_hours_from is not None:
        queryset = queryset.filter(downtime_hours__gte=downtime_hours_from)
    downtime_hours_to = parse_number(params.get("downtime_hours_to", ""))
    if downtime_hours_to is not None:
        queryset = queryset.filter(downtime_hours__lte=downtime_hours_to)
    repair_cost_inr_from = parse_number(params.get("repair_cost_inr_from", ""))
    if repair_cost_inr_from is not None:
        queryset = queryset.filter(repair_cost_inr__gte=repair_cost_inr_from)
    repair_cost_inr_to = parse_number(params.get("repair_cost_inr_to", ""))
    if repair_cost_inr_to is not None:
        queryset = queryset.filter(repair_cost_inr__lte=repair_cost_inr_to)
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
