from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Manifest

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "vehicle_ref": "vehicle_ref",
    "package_count": "package_count",
    "total_kg": "total_kg",
    "dispatch_date": "dispatch_date",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "vehicle_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = Manifest.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Manifest.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    package_count_from = parse_whole(params.get("package_count_from", ""))
    if package_count_from is not None:
        queryset = queryset.filter(package_count__gte=package_count_from)
    package_count_to = parse_whole(params.get("package_count_to", ""))
    if package_count_to is not None:
        queryset = queryset.filter(package_count__lte=package_count_to)
    total_kg_from = parse_number(params.get("total_kg_from", ""))
    if total_kg_from is not None:
        queryset = queryset.filter(total_kg__gte=total_kg_from)
    total_kg_to = parse_number(params.get("total_kg_to", ""))
    if total_kg_to is not None:
        queryset = queryset.filter(total_kg__lte=total_kg_to)
    dispatch_date_from = parse_day(params.get("dispatch_date_from", ""))
    if dispatch_date_from is not None:
        queryset = queryset.filter(dispatch_date__gte=dispatch_date_from)
    dispatch_date_to = parse_day(params.get("dispatch_date_to", ""))
    if dispatch_date_to is not None:
        queryset = queryset.filter(dispatch_date__lte=dispatch_date_to)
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
