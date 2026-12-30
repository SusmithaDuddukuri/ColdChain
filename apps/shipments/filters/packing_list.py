from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PackingList

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "box_count": "box_count",
    "gross_kg": "gross_kg",
    "net_kg": "net_kg",
    "dry_ice_kg": "dry_ice_kg",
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
    queryset = PackingList.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PackingList.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    box_count_from = parse_whole(params.get("box_count_from", ""))
    if box_count_from is not None:
        queryset = queryset.filter(box_count__gte=box_count_from)
    box_count_to = parse_whole(params.get("box_count_to", ""))
    if box_count_to is not None:
        queryset = queryset.filter(box_count__lte=box_count_to)
    gross_kg_from = parse_number(params.get("gross_kg_from", ""))
    if gross_kg_from is not None:
        queryset = queryset.filter(gross_kg__gte=gross_kg_from)
    gross_kg_to = parse_number(params.get("gross_kg_to", ""))
    if gross_kg_to is not None:
        queryset = queryset.filter(gross_kg__lte=gross_kg_to)
    net_kg_from = parse_number(params.get("net_kg_from", ""))
    if net_kg_from is not None:
        queryset = queryset.filter(net_kg__gte=net_kg_from)
    net_kg_to = parse_number(params.get("net_kg_to", ""))
    if net_kg_to is not None:
        queryset = queryset.filter(net_kg__lte=net_kg_to)
    dry_ice_kg_from = parse_number(params.get("dry_ice_kg_from", ""))
    if dry_ice_kg_from is not None:
        queryset = queryset.filter(dry_ice_kg__gte=dry_ice_kg_from)
    dry_ice_kg_to = parse_number(params.get("dry_ice_kg_to", ""))
    if dry_ice_kg_to is not None:
        queryset = queryset.filter(dry_ice_kg__lte=dry_ice_kg_to)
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
