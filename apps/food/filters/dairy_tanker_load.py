from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DairyTankerLoad

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "litres": "litres",
    "fat_percent": "fat_percent",
    "receipt_temp_c": "receipt_temp_c",
    "antibiotic_free": "antibiotic_free",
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
    queryset = DairyTankerLoad.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DairyTankerLoad.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    antibiotic_free = params.get("antibiotic_free", "")
    if antibiotic_free in ("yes", "no"):
        queryset = queryset.filter(antibiotic_free=antibiotic_free == "yes")
    litres_from = parse_number(params.get("litres_from", ""))
    if litres_from is not None:
        queryset = queryset.filter(litres__gte=litres_from)
    litres_to = parse_number(params.get("litres_to", ""))
    if litres_to is not None:
        queryset = queryset.filter(litres__lte=litres_to)
    fat_percent_from = parse_number(params.get("fat_percent_from", ""))
    if fat_percent_from is not None:
        queryset = queryset.filter(fat_percent__gte=fat_percent_from)
    fat_percent_to = parse_number(params.get("fat_percent_to", ""))
    if fat_percent_to is not None:
        queryset = queryset.filter(fat_percent__lte=fat_percent_to)
    receipt_temp_c_from = parse_number(params.get("receipt_temp_c_from", ""))
    if receipt_temp_c_from is not None:
        queryset = queryset.filter(receipt_temp_c__gte=receipt_temp_c_from)
    receipt_temp_c_to = parse_number(params.get("receipt_temp_c_to", ""))
    if receipt_temp_c_to is not None:
        queryset = queryset.filter(receipt_temp_c__lte=receipt_temp_c_to)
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
