from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import StorageRack

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "level_count": "level_count",
    "max_load_kg": "max_load_kg",
    "aisle_code": "aisle_code",
    "mobile": "mobile",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "aisle_code",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = StorageRack.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in StorageRack.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    mobile = params.get("mobile", "")
    if mobile in ("yes", "no"):
        queryset = queryset.filter(mobile=mobile == "yes")
    level_count_from = parse_whole(params.get("level_count_from", ""))
    if level_count_from is not None:
        queryset = queryset.filter(level_count__gte=level_count_from)
    level_count_to = parse_whole(params.get("level_count_to", ""))
    if level_count_to is not None:
        queryset = queryset.filter(level_count__lte=level_count_to)
    max_load_kg_from = parse_whole(params.get("max_load_kg_from", ""))
    if max_load_kg_from is not None:
        queryset = queryset.filter(max_load_kg__gte=max_load_kg_from)
    max_load_kg_to = parse_whole(params.get("max_load_kg_to", ""))
    if max_load_kg_to is not None:
        queryset = queryset.filter(max_load_kg__lte=max_load_kg_to)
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
