from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import JobRole

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "grade_level": "grade_level",
    "permission_summary": "permission_summary",
    "approval_limit_inr": "approval_limit_inr",
    "managerial": "managerial",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "permission_summary",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = JobRole.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in JobRole.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    managerial = params.get("managerial", "")
    if managerial in ("yes", "no"):
        queryset = queryset.filter(managerial=managerial == "yes")
    grade_level_from = parse_whole(params.get("grade_level_from", ""))
    if grade_level_from is not None:
        queryset = queryset.filter(grade_level__gte=grade_level_from)
    grade_level_to = parse_whole(params.get("grade_level_to", ""))
    if grade_level_to is not None:
        queryset = queryset.filter(grade_level__lte=grade_level_to)
    approval_limit_inr_from = parse_number(params.get("approval_limit_inr_from", ""))
    if approval_limit_inr_from is not None:
        queryset = queryset.filter(approval_limit_inr__gte=approval_limit_inr_from)
    approval_limit_inr_to = parse_number(params.get("approval_limit_inr_to", ""))
    if approval_limit_inr_to is not None:
        queryset = queryset.filter(approval_limit_inr__lte=approval_limit_inr_to)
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
