from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import EnergyMeter

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "meter_number": "meter_number",
    "phase_count": "phase_count",
    "max_load_kw": "max_load_kw",
    "smart_meter": "smart_meter",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "meter_number",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = EnergyMeter.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in EnergyMeter.Status.values:
        queryset = queryset.filter(status=status)
    smart_meter = params.get("smart_meter", "")
    if smart_meter in ("yes", "no"):
        queryset = queryset.filter(smart_meter=smart_meter == "yes")
    phase_count_from = parse_whole(params.get("phase_count_from", ""))
    if phase_count_from is not None:
        queryset = queryset.filter(phase_count__gte=phase_count_from)
    phase_count_to = parse_whole(params.get("phase_count_to", ""))
    if phase_count_to is not None:
        queryset = queryset.filter(phase_count__lte=phase_count_to)
    max_load_kw_from = parse_number(params.get("max_load_kw_from", ""))
    if max_load_kw_from is not None:
        queryset = queryset.filter(max_load_kw__gte=max_load_kw_from)
    max_load_kw_to = parse_number(params.get("max_load_kw_to", ""))
    if max_load_kw_to is not None:
        queryset = queryset.filter(max_load_kw__lte=max_load_kw_to)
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
