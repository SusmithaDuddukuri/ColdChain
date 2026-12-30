from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ServiceWorkshop

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "city": "city",
    "bay_count": "bay_count",
    "contact_phone": "contact_phone",
    "emergency_service": "emergency_service",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "city",
    "contact_phone",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ServiceWorkshop.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ServiceWorkshop.Status.values:
        queryset = queryset.filter(status=status)
    emergency_service = params.get("emergency_service", "")
    if emergency_service in ("yes", "no"):
        queryset = queryset.filter(emergency_service=emergency_service == "yes")
    bay_count_from = parse_whole(params.get("bay_count_from", ""))
    if bay_count_from is not None:
        queryset = queryset.filter(bay_count__gte=bay_count_from)
    bay_count_to = parse_whole(params.get("bay_count_to", ""))
    if bay_count_to is not None:
        queryset = queryset.filter(bay_count__lte=bay_count_to)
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
