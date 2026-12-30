from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PreventiveSchedule

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "interval_days": "interval_days",
    "next_due_date": "next_due_date",
    "asset_ref": "asset_ref",
    "checklist_items": "checklist_items",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "asset_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = PreventiveSchedule.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PreventiveSchedule.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    interval_days_from = parse_whole(params.get("interval_days_from", ""))
    if interval_days_from is not None:
        queryset = queryset.filter(interval_days__gte=interval_days_from)
    interval_days_to = parse_whole(params.get("interval_days_to", ""))
    if interval_days_to is not None:
        queryset = queryset.filter(interval_days__lte=interval_days_to)
    next_due_date_from = parse_day(params.get("next_due_date_from", ""))
    if next_due_date_from is not None:
        queryset = queryset.filter(next_due_date__gte=next_due_date_from)
    next_due_date_to = parse_day(params.get("next_due_date_to", ""))
    if next_due_date_to is not None:
        queryset = queryset.filter(next_due_date__lte=next_due_date_to)
    checklist_items_from = parse_whole(params.get("checklist_items_from", ""))
    if checklist_items_from is not None:
        queryset = queryset.filter(checklist_items__gte=checklist_items_from)
    checklist_items_to = parse_whole(params.get("checklist_items_to", ""))
    if checklist_items_to is not None:
        queryset = queryset.filter(checklist_items__lte=checklist_items_to)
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
