from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ContainerBooking

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "container_number": "container_number",
    "vessel_name": "vessel_name",
    "sail_date": "sail_date",
    "reefer_setpoint_c": "reefer_setpoint_c",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "container_number",
    "vessel_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ContainerBooking.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ContainerBooking.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    sail_date_from = parse_day(params.get("sail_date_from", ""))
    if sail_date_from is not None:
        queryset = queryset.filter(sail_date__gte=sail_date_from)
    sail_date_to = parse_day(params.get("sail_date_to", ""))
    if sail_date_to is not None:
        queryset = queryset.filter(sail_date__lte=sail_date_to)
    reefer_setpoint_c_from = parse_number(params.get("reefer_setpoint_c_from", ""))
    if reefer_setpoint_c_from is not None:
        queryset = queryset.filter(reefer_setpoint_c__gte=reefer_setpoint_c_from)
    reefer_setpoint_c_to = parse_number(params.get("reefer_setpoint_c_to", ""))
    if reefer_setpoint_c_to is not None:
        queryset = queryset.filter(reefer_setpoint_c__lte=reefer_setpoint_c_to)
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
