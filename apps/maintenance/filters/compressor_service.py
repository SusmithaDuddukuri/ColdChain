from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CompressorService

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "oil_level_percent": "oil_level_percent",
    "pressure_bar": "pressure_bar",
    "leak_found": "leak_found",
    "next_due_date": "next_due_date",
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
    queryset = CompressorService.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CompressorService.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    leak_found = params.get("leak_found", "")
    if leak_found in ("yes", "no"):
        queryset = queryset.filter(leak_found=leak_found == "yes")
    oil_level_percent_from = parse_whole(params.get("oil_level_percent_from", ""))
    if oil_level_percent_from is not None:
        queryset = queryset.filter(oil_level_percent__gte=oil_level_percent_from)
    oil_level_percent_to = parse_whole(params.get("oil_level_percent_to", ""))
    if oil_level_percent_to is not None:
        queryset = queryset.filter(oil_level_percent__lte=oil_level_percent_to)
    pressure_bar_from = parse_number(params.get("pressure_bar_from", ""))
    if pressure_bar_from is not None:
        queryset = queryset.filter(pressure_bar__gte=pressure_bar_from)
    pressure_bar_to = parse_number(params.get("pressure_bar_to", ""))
    if pressure_bar_to is not None:
        queryset = queryset.filter(pressure_bar__lte=pressure_bar_to)
    next_due_date_from = parse_day(params.get("next_due_date_from", ""))
    if next_due_date_from is not None:
        queryset = queryset.filter(next_due_date__gte=next_due_date_from)
    next_due_date_to = parse_day(params.get("next_due_date_to", ""))
    if next_due_date_to is not None:
        queryset = queryset.filter(next_due_date__lte=next_due_date_to)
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
