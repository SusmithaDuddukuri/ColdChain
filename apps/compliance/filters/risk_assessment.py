from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import RiskAssessment

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "likelihood_score": "likelihood_score",
    "impact_score": "impact_score",
    "detection_score": "detection_score",
    "mitigation_text": "mitigation_text",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "mitigation_text",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = RiskAssessment.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in RiskAssessment.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    likelihood_score_from = parse_whole(params.get("likelihood_score_from", ""))
    if likelihood_score_from is not None:
        queryset = queryset.filter(likelihood_score__gte=likelihood_score_from)
    likelihood_score_to = parse_whole(params.get("likelihood_score_to", ""))
    if likelihood_score_to is not None:
        queryset = queryset.filter(likelihood_score__lte=likelihood_score_to)
    impact_score_from = parse_whole(params.get("impact_score_from", ""))
    if impact_score_from is not None:
        queryset = queryset.filter(impact_score__gte=impact_score_from)
    impact_score_to = parse_whole(params.get("impact_score_to", ""))
    if impact_score_to is not None:
        queryset = queryset.filter(impact_score__lte=impact_score_to)
    detection_score_from = parse_whole(params.get("detection_score_from", ""))
    if detection_score_from is not None:
        queryset = queryset.filter(detection_score__gte=detection_score_from)
    detection_score_to = parse_whole(params.get("detection_score_to", ""))
    if detection_score_to is not None:
        queryset = queryset.filter(detection_score__lte=detection_score_to)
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
