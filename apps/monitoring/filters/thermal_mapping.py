from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ThermalMapping

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "probe_count": "probe_count",
    "hottest_c": "hottest_c",
    "coldest_c": "coldest_c",
    "study_days": "study_days",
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
    queryset = ThermalMapping.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ThermalMapping.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    probe_count_from = parse_whole(params.get("probe_count_from", ""))
    if probe_count_from is not None:
        queryset = queryset.filter(probe_count__gte=probe_count_from)
    probe_count_to = parse_whole(params.get("probe_count_to", ""))
    if probe_count_to is not None:
        queryset = queryset.filter(probe_count__lte=probe_count_to)
    hottest_c_from = parse_number(params.get("hottest_c_from", ""))
    if hottest_c_from is not None:
        queryset = queryset.filter(hottest_c__gte=hottest_c_from)
    hottest_c_to = parse_number(params.get("hottest_c_to", ""))
    if hottest_c_to is not None:
        queryset = queryset.filter(hottest_c__lte=hottest_c_to)
    coldest_c_from = parse_number(params.get("coldest_c_from", ""))
    if coldest_c_from is not None:
        queryset = queryset.filter(coldest_c__gte=coldest_c_from)
    coldest_c_to = parse_number(params.get("coldest_c_to", ""))
    if coldest_c_to is not None:
        queryset = queryset.filter(coldest_c__lte=coldest_c_to)
    study_days_from = parse_whole(params.get("study_days_from", ""))
    if study_days_from is not None:
        queryset = queryset.filter(study_days__gte=study_days_from)
    study_days_to = parse_whole(params.get("study_days_to", ""))
    if study_days_to is not None:
        queryset = queryset.filter(study_days__lte=study_days_to)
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
