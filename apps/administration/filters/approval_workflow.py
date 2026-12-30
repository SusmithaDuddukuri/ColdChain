from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ApprovalWorkflow

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "step_count": "step_count",
    "approver_role": "approver_role",
    "limit_inr": "limit_inr",
    "parallel": "parallel",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "approver_role",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ApprovalWorkflow.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ApprovalWorkflow.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    parallel = params.get("parallel", "")
    if parallel in ("yes", "no"):
        queryset = queryset.filter(parallel=parallel == "yes")
    step_count_from = parse_whole(params.get("step_count_from", ""))
    if step_count_from is not None:
        queryset = queryset.filter(step_count__gte=step_count_from)
    step_count_to = parse_whole(params.get("step_count_to", ""))
    if step_count_to is not None:
        queryset = queryset.filter(step_count__lte=step_count_to)
    limit_inr_from = parse_number(params.get("limit_inr_from", ""))
    if limit_inr_from is not None:
        queryset = queryset.filter(limit_inr__gte=limit_inr_from)
    limit_inr_to = parse_number(params.get("limit_inr_to", ""))
    if limit_inr_to is not None:
        queryset = queryset.filter(limit_inr__lte=limit_inr_to)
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
