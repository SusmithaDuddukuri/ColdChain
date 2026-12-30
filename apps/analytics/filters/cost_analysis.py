from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CostAnalysis

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "lane_name": "lane_name",
    "cost_per_kg_inr": "cost_per_kg_inr",
    "volume_kg": "volume_kg",
    "margin_percent": "margin_percent",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "lane_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = CostAnalysis.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CostAnalysis.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    cost_per_kg_inr_from = parse_number(params.get("cost_per_kg_inr_from", ""))
    if cost_per_kg_inr_from is not None:
        queryset = queryset.filter(cost_per_kg_inr__gte=cost_per_kg_inr_from)
    cost_per_kg_inr_to = parse_number(params.get("cost_per_kg_inr_to", ""))
    if cost_per_kg_inr_to is not None:
        queryset = queryset.filter(cost_per_kg_inr__lte=cost_per_kg_inr_to)
    volume_kg_from = parse_number(params.get("volume_kg_from", ""))
    if volume_kg_from is not None:
        queryset = queryset.filter(volume_kg__gte=volume_kg_from)
    volume_kg_to = parse_number(params.get("volume_kg_to", ""))
    if volume_kg_to is not None:
        queryset = queryset.filter(volume_kg__lte=volume_kg_to)
    margin_percent_from = parse_number(params.get("margin_percent_from", ""))
    if margin_percent_from is not None:
        queryset = queryset.filter(margin_percent__gte=margin_percent_from)
    margin_percent_to = parse_number(params.get("margin_percent_to", ""))
    if margin_percent_to is not None:
        queryset = queryset.filter(margin_percent__lte=margin_percent_to)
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
