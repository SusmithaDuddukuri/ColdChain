from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import HolidayCalendar

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "holiday_date": "holiday_date",
    "region_name": "region_name",
    "optional_holiday": "optional_holiday",
    "working_hours": "working_hours",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "region_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = HolidayCalendar.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in HolidayCalendar.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    optional_holiday = params.get("optional_holiday", "")
    if optional_holiday in ("yes", "no"):
        queryset = queryset.filter(optional_holiday=optional_holiday == "yes")
    holiday_date_from = parse_day(params.get("holiday_date_from", ""))
    if holiday_date_from is not None:
        queryset = queryset.filter(holiday_date__gte=holiday_date_from)
    holiday_date_to = parse_day(params.get("holiday_date_to", ""))
    if holiday_date_to is not None:
        queryset = queryset.filter(holiday_date__lte=holiday_date_to)
    working_hours_from = parse_whole(params.get("working_hours_from", ""))
    if working_hours_from is not None:
        queryset = queryset.filter(working_hours__gte=working_hours_from)
    working_hours_to = parse_whole(params.get("working_hours_to", ""))
    if working_hours_to is not None:
        queryset = queryset.filter(working_hours__lte=working_hours_to)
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
