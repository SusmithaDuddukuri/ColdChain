import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Count, Max, Min, Sum
from django.db.models import ProtectedError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.audit import history_for, log
from core.utils import clean_cell, read_csv, read_json, status_value
from ..filters.kpi_definition import filtered_queryset
from ..forms.kpi_definition import KpiDefinitionForm
from ..models import KpiDefinition

PAGE_SIZE = 10


@require_GET
def kpi_definition_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": KpiDefinition.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "analytics/kpi_definition/list.html", context)


@require_http_methods(["GET", "POST"])
def kpi_definition_create(request):
    if request.method == "POST":
        form = KpiDefinitionForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Kpi Definition {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = KpiDefinitionForm(initial=request.GET.dict())
    return render(request, "analytics/kpi_definition/form.html", {"form": form, "record": None})


@require_GET
def kpi_definition_detail(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Kpi Snapshots",
                "count": record.kpi_snapshot_items.count(),
                "list_url": "analytics:kpi_snapshot_list",
                "create_url": "analytics:kpi_snapshot_create",
            },
            {
                "title": "Scheduled Reports",
                "count": record.scheduled_report_items.count(),
                "list_url": "analytics:scheduled_report_list",
                "create_url": "analytics:scheduled_report_create",
            },
            {
                "title": "Dashboard Widgets",
                "count": record.dashboard_widget_items.count(),
                "list_url": "analytics:dashboard_widget_list",
                "create_url": "analytics:dashboard_widget_create",
            },
            {
                "title": "Demand Forecasts",
                "count": record.demand_forecast_items.count(),
                "list_url": "analytics:demand_forecast_list",
                "create_url": "analytics:demand_forecast_create",
            },
            {
                "title": "Capacity Plans",
                "count": record.capacity_plan_items.count(),
                "list_url": "analytics:capacity_plan_list",
                "create_url": "analytics:capacity_plan_create",
            },
            {
                "title": "Cost Analysises",
                "count": record.cost_analysis_items.count(),
                "list_url": "analytics:cost_analysis_list",
                "create_url": "analytics:cost_analysis_create",
            },
            {
                "title": "Service Level Reports",
                "count": record.service_level_report_items.count(),
                "list_url": "analytics:service_level_report_list",
                "create_url": "analytics:service_level_report_create",
            },
            {
                "title": "Model Runs",
                "count": record.model_run_items.count(),
                "list_url": "analytics:model_run_list",
                "create_url": "analytics:model_run_create",
            },
            {
                "title": "Anomaly Signals",
                "count": record.anomaly_signal_items.count(),
                "list_url": "analytics:anomaly_signal_list",
                "create_url": "analytics:anomaly_signal_create",
            },
            {
                "title": "Benchmark Entries",
                "count": record.benchmark_entry_items.count(),
                "list_url": "analytics:benchmark_entry_list",
                "create_url": "analytics:benchmark_entry_create",
            },
            {
                "title": "Export Jobs",
                "count": record.export_job_items.count(),
                "list_url": "analytics:export_job_list",
                "create_url": "analytics:export_job_create",
            },
        ],
    }
    return render(request, "analytics/kpi_definition/detail.html", context)


@require_http_methods(["GET", "POST"])
def kpi_definition_update(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = KpiDefinitionForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Kpi Definition {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = KpiDefinitionForm(instance=record)
    original = KpiDefinition.objects.get(pk=pk)
    return render(request, "analytics/kpi_definition/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def kpi_definition_delete(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Kpi Definition {code} was deleted.")
        return redirect("analytics:kpi_definition_list")
    return render(request, "analytics/kpi_definition/delete.html", {"record": record})


@require_POST
def kpi_definition_advance(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    following = record.next_status()
    if following is None:
        messages.info(request, "This record is already at its final status.")
    else:
        before = record.as_dict()
        record.status = following
        record.save(update_fields=["status", "updated_at"])
        log(request, record, "status changed", before)
        messages.success(request, f"Status changed to {record.get_status_display()}.")
    return redirect(record)


@require_GET
def kpi_definition_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="kpi_definition.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Unit label",
        "Target value",
        "Warning value",
        "Higher is better",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.unit_label,
            record.target_value,
            record.warning_value,
            record.higher_is_better,
            record.owner_name,
            record.priority_rank,
            record.review_on,
            record.reference_url,
            record.notes,
        ]
        # Stop spreadsheet programs from running cell text as a formula.
        writer.writerow([
            "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value
            for value in row
        ])
    return response


@require_GET
def kpi_definition_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def kpi_definition_print(request):
    return render(request, "analytics/kpi_definition/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def kpi_definition_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in KpiDefinition.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    target_value_stats = queryset.aggregate(
        filled=Count("target_value"),
        total=Sum("target_value"),
        average=Avg("target_value"),
        lowest=Min("target_value"),
        highest=Max("target_value"),
    )
    warning_value_stats = queryset.aggregate(
        filled=Count("warning_value"),
        total=Sum("warning_value"),
        average=Avg("warning_value"),
        lowest=Min("warning_value"),
        highest=Max("warning_value"),
    )
    higher_is_better_yes = queryset.filter(higher_is_better=True).count()
    higher_is_better_percent = round(higher_is_better_yes * 100 / total) if total else 0
    priority_rank_stats = queryset.aggregate(
        filled=Count("priority_rank"),
        total=Sum("priority_rank"),
        average=Avg("priority_rank"),
        lowest=Min("priority_rank"),
        highest=Max("priority_rank"),
    )
    review_on_stats = queryset.aggregate(
        filled=Count("review_on"),
        earliest=Min("review_on"),
        latest=Max("review_on"),
    )
    context = {
        "total": total,
        "by_status": by_status,
        "query": request.GET.urlencode(),
        "target_value_stats": target_value_stats,
        "warning_value_stats": warning_value_stats,
        "higher_is_better_yes": higher_is_better_yes,
        "higher_is_better_percent": higher_is_better_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "analytics/kpi_definition/report.html", context)



@require_POST
def kpi_definition_clone(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while KpiDefinition.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("analytics:kpi_definition_update", record.pk)


@require_POST
def kpi_definition_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = KpiDefinition.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("analytics:kpi_definition_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("analytics:kpi_definition_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("analytics:kpi_definition_bulk"),
            "list_url": reverse("analytics:kpi_definition_list"),
        })
    done = skipped = 0
    for record in records:
        if action == "advance":
            following = record.next_status()
            if following is None:
                skipped += 1
                continue
            before = record.as_dict()
            record.status = following
            record.save(update_fields=["status", "updated_at"])
            log(request, record, "status changed", before)
        else:
            try:
                with transaction.atomic():
                    log(request, record, "deleted")
                    record.delete()
            except ProtectedError:
                skipped += 1
                continue
        done += 1
    messages.success(request, f"{done} record(s) processed, {skipped} skipped.")
    return redirect("analytics:kpi_definition_list")



@require_http_methods(["GET", "POST"])
def kpi_definition_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(KpiDefinition, clean_cell(row.get("Status"))),
                "unit_label": clean_cell(row.get("Unit label")),
                "target_value": clean_cell(row.get("Target value")),
                "warning_value": clean_cell(row.get("Warning value")),
                "higher_is_better": clean_cell(row.get("Higher is better")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = KpiDefinitionForm(data)
            if not form.is_valid():
                for field, problems in form.errors.items():
                    errors.append(f"Line {line}, {field}: {problems[0]}")
                continue
            if form.cleaned_data["code"] in seen_codes:
                errors.append(f"Line {line}: the code appears twice in this file.")
                continue
            seen_codes.add(form.cleaned_data["code"])
            forms.append(form)
        if not errors and forms:
            with transaction.atomic():
                for form in forms:
                    log(request, form.save(), 'imported')
            messages.success(request, f"{len(forms)} record(s) imported.")
            return redirect("analytics:kpi_definition_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import kpi definitions",
        "errors": errors[:30],
        "list_url": reverse("analytics:kpi_definition_list"),
        "sample_url": reverse("analytics:kpi_definition_export"),
        "theme": "analytics",
    })



@require_GET
def kpi_definition_history(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("analytics:kpi_definition_list"),
        "theme": "analytics",
    })


@require_GET
def kpi_definition_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(KpiDefinition.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("analytics:kpi_definition_list")
    return render(request, "analytics/kpi_definition/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def kpi_definition_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in KpiDefinition.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "analytics/kpi_definition/board.html", {"columns": columns})


@require_http_methods(["POST"])
def kpi_definition_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = KpiDefinitionForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def kpi_definition_api_record(request, pk):
    record = KpiDefinition.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such kpi definition."}, status=404)
    if request.method == "GET":
        return JsonResponse(record.as_dict())
    if request.method == "DELETE":
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            return JsonResponse({"error": "This record still has linked records."}, status=409)
        return JsonResponse({"deleted": True})
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    before = record.as_dict()
    merged = {key: value for key, value in before.items() if value is not None}
    merged.update(data)
    form = KpiDefinitionForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def kpi_definition_sheet(request, pk):
    record = get_object_or_404(KpiDefinition, pk=pk)
    return render(request, "analytics/kpi_definition/sheet.html", {"record": record})
