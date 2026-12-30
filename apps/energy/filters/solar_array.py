from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SolarArray

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "capacity_kwp": "capacity_kwp",
    "panel_count": "panel_count",
    "tilt_degrees": "tilt_degrees",
    "net_metered": "net_metered",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SolarArray.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SolarArray.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    net_metered = params.get("net_metered", "")
    if net_metered in ("yes", "no"):
        queryset = queryset.filter(net_metered=net_metered == "yes")
    capacity_kwp_from = parse_number(params.get("capacity_kwp_from", ""))
    if capacity_kwp_from is not None:
        queryset = queryset.filter(capacity_kwp__gte=capacity_kwp_from)
    capacity_kwp_to = parse_number(params.get("capacity_kwp_to", ""))
    if capacity_kwp_to is not None:
        queryset = queryset.filter(capacity_kwp__lte=capacity_kwp_to)
    panel_count_from = parse_whole(params.get("panel_count_from", ""))
    if panel_count_from is not None:
        queryset = queryset.filter(panel_count__gte=panel_count_from)
    panel_count_to = parse_whole(params.get("panel_count_to", ""))
    if panel_count_to is not None:
        queryset = queryset.filter(panel_count__lte=panel_count_to)
    tilt_degrees_from = parse_number(params.get("tilt_degrees_from", ""))
    if tilt_degrees_from is not None:
        queryset = queryset.filter(tilt_degrees__gte=tilt_degrees_from)
    tilt_degrees_to = parse_number(params.get("tilt_degrees_to", ""))
    if tilt_degrees_to is not None:
        queryset = queryset.filter(tilt_degrees__lte=tilt_degrees_to)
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
