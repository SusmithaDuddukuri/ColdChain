from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import RefrigerantLog

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "gas_name": "gas_name",
    "added_kg": "added_kg",
    "recovered_kg": "recovered_kg",
    "leak_found": "leak_found",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "gas_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = RefrigerantLog.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in RefrigerantLog.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    leak_found = params.get("leak_found", "")
    if leak_found in ("yes", "no"):
        queryset = queryset.filter(leak_found=leak_found == "yes")
    added_kg_from = parse_number(params.get("added_kg_from", ""))
    if added_kg_from is not None:
        queryset = queryset.filter(added_kg__gte=added_kg_from)
    added_kg_to = parse_number(params.get("added_kg_to", ""))
    if added_kg_to is not None:
        queryset = queryset.filter(added_kg__lte=added_kg_to)
    recovered_kg_from = parse_number(params.get("recovered_kg_from", ""))
    if recovered_kg_from is not None:
        queryset = queryset.filter(recovered_kg__gte=recovered_kg_from)
    recovered_kg_to = parse_number(params.get("recovered_kg_to", ""))
    if recovered_kg_to is not None:
        queryset = queryset.filter(recovered_kg__lte=recovered_kg_to)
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
