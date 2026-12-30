from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CorrectiveAction

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "assigned_to": "assigned_to",
    "due_date": "due_date",
    "effectiveness_percent": "effectiveness_percent",
    "verified": "verified",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "assigned_to",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = CorrectiveAction.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CorrectiveAction.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    verified = params.get("verified", "")
    if verified in ("yes", "no"):
        queryset = queryset.filter(verified=verified == "yes")
    due_date_from = parse_day(params.get("due_date_from", ""))
    if due_date_from is not None:
        queryset = queryset.filter(due_date__gte=due_date_from)
    due_date_to = parse_day(params.get("due_date_to", ""))
    if due_date_to is not None:
        queryset = queryset.filter(due_date__lte=due_date_to)
    effectiveness_percent_from = parse_whole(params.get("effectiveness_percent_from", ""))
    if effectiveness_percent_from is not None:
        queryset = queryset.filter(effectiveness_percent__gte=effectiveness_percent_from)
    effectiveness_percent_to = parse_whole(params.get("effectiveness_percent_to", ""))
    if effectiveness_percent_to is not None:
        queryset = queryset.filter(effectiveness_percent__lte=effectiveness_percent_to)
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
