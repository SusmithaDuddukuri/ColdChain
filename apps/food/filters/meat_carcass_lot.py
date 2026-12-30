from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import MeatCarcassLot

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "carcass_count": "carcass_count",
    "core_temp_c": "core_temp_c",
    "slaughter_date": "slaughter_date",
    "vet_approved": "vet_approved",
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
    queryset = MeatCarcassLot.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in MeatCarcassLot.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    vet_approved = params.get("vet_approved", "")
    if vet_approved in ("yes", "no"):
        queryset = queryset.filter(vet_approved=vet_approved == "yes")
    carcass_count_from = parse_whole(params.get("carcass_count_from", ""))
    if carcass_count_from is not None:
        queryset = queryset.filter(carcass_count__gte=carcass_count_from)
    carcass_count_to = parse_whole(params.get("carcass_count_to", ""))
    if carcass_count_to is not None:
        queryset = queryset.filter(carcass_count__lte=carcass_count_to)
    core_temp_c_from = parse_number(params.get("core_temp_c_from", ""))
    if core_temp_c_from is not None:
        queryset = queryset.filter(core_temp_c__gte=core_temp_c_from)
    core_temp_c_to = parse_number(params.get("core_temp_c_to", ""))
    if core_temp_c_to is not None:
        queryset = queryset.filter(core_temp_c__lte=core_temp_c_to)
    slaughter_date_from = parse_day(params.get("slaughter_date_from", ""))
    if slaughter_date_from is not None:
        queryset = queryset.filter(slaughter_date__gte=slaughter_date_from)
    slaughter_date_to = parse_day(params.get("slaughter_date_to", ""))
    if slaughter_date_to is not None:
        queryset = queryset.filter(slaughter_date__lte=slaughter_date_to)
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
