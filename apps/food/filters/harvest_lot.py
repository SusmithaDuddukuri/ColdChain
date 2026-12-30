from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import HarvestLot

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "crop_name": "crop_name",
    "weight_kg": "weight_kg",
    "harvest_date": "harvest_date",
    "field_temp_c": "field_temp_c",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "crop_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = HarvestLot.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in HarvestLot.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    weight_kg_from = parse_number(params.get("weight_kg_from", ""))
    if weight_kg_from is not None:
        queryset = queryset.filter(weight_kg__gte=weight_kg_from)
    weight_kg_to = parse_number(params.get("weight_kg_to", ""))
    if weight_kg_to is not None:
        queryset = queryset.filter(weight_kg__lte=weight_kg_to)
    harvest_date_from = parse_day(params.get("harvest_date_from", ""))
    if harvest_date_from is not None:
        queryset = queryset.filter(harvest_date__gte=harvest_date_from)
    harvest_date_to = parse_day(params.get("harvest_date_to", ""))
    if harvest_date_to is not None:
        queryset = queryset.filter(harvest_date__lte=harvest_date_to)
    field_temp_c_from = parse_number(params.get("field_temp_c_from", ""))
    if field_temp_c_from is not None:
        queryset = queryset.filter(field_temp_c__gte=field_temp_c_from)
    field_temp_c_to = parse_number(params.get("field_temp_c_to", ""))
    if field_temp_c_to is not None:
        queryset = queryset.filter(field_temp_c__lte=field_temp_c_to)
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
