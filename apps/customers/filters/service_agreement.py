from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ServiceAgreement

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "start_date": "start_date",
    "end_date": "end_date",
    "on_time_target_percent": "on_time_target_percent",
    "penalty_inr": "penalty_inr",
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
    queryset = ServiceAgreement.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ServiceAgreement.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    start_date_from = parse_day(params.get("start_date_from", ""))
    if start_date_from is not None:
        queryset = queryset.filter(start_date__gte=start_date_from)
    start_date_to = parse_day(params.get("start_date_to", ""))
    if start_date_to is not None:
        queryset = queryset.filter(start_date__lte=start_date_to)
    end_date_from = parse_day(params.get("end_date_from", ""))
    if end_date_from is not None:
        queryset = queryset.filter(end_date__gte=end_date_from)
    end_date_to = parse_day(params.get("end_date_to", ""))
    if end_date_to is not None:
        queryset = queryset.filter(end_date__lte=end_date_to)
    on_time_target_percent_from = parse_whole(params.get("on_time_target_percent_from", ""))
    if on_time_target_percent_from is not None:
        queryset = queryset.filter(on_time_target_percent__gte=on_time_target_percent_from)
    on_time_target_percent_to = parse_whole(params.get("on_time_target_percent_to", ""))
    if on_time_target_percent_to is not None:
        queryset = queryset.filter(on_time_target_percent__lte=on_time_target_percent_to)
    penalty_inr_from = parse_number(params.get("penalty_inr_from", ""))
    if penalty_inr_from is not None:
        queryset = queryset.filter(penalty_inr__gte=penalty_inr_from)
    penalty_inr_to = parse_number(params.get("penalty_inr_to", ""))
    if penalty_inr_to is not None:
        queryset = queryset.filter(penalty_inr__lte=penalty_inr_to)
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
