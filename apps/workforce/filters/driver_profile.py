from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DriverProfile

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "licence_number": "licence_number",
    "licence_expiry": "licence_expiry",
    "experience_years": "experience_years",
    "hazmat_certified": "hazmat_certified",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "licence_number",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DriverProfile.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DriverProfile.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    hazmat_certified = params.get("hazmat_certified", "")
    if hazmat_certified in ("yes", "no"):
        queryset = queryset.filter(hazmat_certified=hazmat_certified == "yes")
    licence_expiry_from = parse_day(params.get("licence_expiry_from", ""))
    if licence_expiry_from is not None:
        queryset = queryset.filter(licence_expiry__gte=licence_expiry_from)
    licence_expiry_to = parse_day(params.get("licence_expiry_to", ""))
    if licence_expiry_to is not None:
        queryset = queryset.filter(licence_expiry__lte=licence_expiry_to)
    experience_years_from = parse_whole(params.get("experience_years_from", ""))
    if experience_years_from is not None:
        queryset = queryset.filter(experience_years__gte=experience_years_from)
    experience_years_to = parse_whole(params.get("experience_years_to", ""))
    if experience_years_to is not None:
        queryset = queryset.filter(experience_years__lte=experience_years_to)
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
