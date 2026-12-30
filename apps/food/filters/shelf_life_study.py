from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ShelfLifeStudy

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "product_ref": "product_ref",
    "study_days": "study_days",
    "storage_temp_c": "storage_temp_c",
    "passed": "passed",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "product_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ShelfLifeStudy.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ShelfLifeStudy.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    passed = params.get("passed", "")
    if passed in ("yes", "no"):
        queryset = queryset.filter(passed=passed == "yes")
    study_days_from = parse_whole(params.get("study_days_from", ""))
    if study_days_from is not None:
        queryset = queryset.filter(study_days__gte=study_days_from)
    study_days_to = parse_whole(params.get("study_days_to", ""))
    if study_days_to is not None:
        queryset = queryset.filter(study_days__lte=study_days_to)
    storage_temp_c_from = parse_number(params.get("storage_temp_c_from", ""))
    if storage_temp_c_from is not None:
        queryset = queryset.filter(storage_temp_c__gte=storage_temp_c_from)
    storage_temp_c_to = parse_number(params.get("storage_temp_c_to", ""))
    if storage_temp_c_to is not None:
        queryset = queryset.filter(storage_temp_c__lte=storage_temp_c_to)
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
