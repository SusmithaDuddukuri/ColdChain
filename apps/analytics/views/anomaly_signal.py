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
from ..filters.anomaly_signal import filtered_queryset
from ..forms.anomaly_signal import AnomalySignalForm
from ..models import AnomalySignal, KpiDefinition

PAGE_SIZE = 10


@require_GET
def anomaly_signal_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": AnomalySignal.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "analytics/anomaly_signal/list.html", context)


@require_http_methods(["GET", "POST"])
def anomaly_signal_create(request):
    if request.method == "POST":
        form = AnomalySignalForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Anomaly Signal {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = AnomalySignalForm(initial=request.GET.dict())
    return render(request, "analytics/anomaly_signal/form.html", {"form": form, "record": None})


@require_GET
def anomaly_signal_detail(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "analytics/anomaly_signal/detail.html", context)


@require_http_methods(["GET", "POST"])
def anomaly_signal_update(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = AnomalySignalForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Anomaly Signal {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = AnomalySignalForm(instance=record)
    original = AnomalySignal.objects.get(pk=pk)
    return render(request, "analytics/anomaly_signal/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def anomaly_signal_delete(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Anomaly Signal {code} was deleted.")
        return redirect("analytics:anomaly_signal_list")
    return render(request, "analytics/anomaly_signal/delete.html", {"record": record})


@require_POST
def anomaly_signal_advance(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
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
def anomaly_signal_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="anomaly_signal.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Signal source",
        "Anomaly score",
        "False positive",
        "Reviewed by",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Kpi Definition code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.signal_source,
            record.anomaly_score,
            record.false_positive,
            record.reviewed_by,
            record.owner_name,
            record.priority_rank,
            record.review_on,
            record.reference_url,
            record.notes,
            record.parent.code if record.parent else "",
        ]
        # Stop spreadsheet programs from running cell text as a formula.
        writer.writerow([
            "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value
            for value in row
        ])
    return response


@require_GET
def anomaly_signal_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def anomaly_signal_print(request):
    return render(request, "analytics/anomaly_signal/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def anomaly_signal_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in AnomalySignal.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    anomaly_score_stats = queryset.aggregate(
        filled=Count("anomaly_score"),
        total=Sum("anomaly_score"),
        average=Avg("anomaly_score"),
        lowest=Min("anomaly_score"),
        highest=Max("anomaly_score"),
    )
    false_positive_yes = queryset.filter(false_positive=True).count()
    false_positive_percent = round(false_positive_yes * 100 / total) if total else 0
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
        "anomaly_score_stats": anomaly_score_stats,
        "false_positive_yes": false_positive_yes,
        "false_positive_percent": false_positive_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "analytics/anomaly_signal/report.html", context)



@require_POST
def anomaly_signal_clone(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while AnomalySignal.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "OPEN"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("analytics:anomaly_signal_update", record.pk)


@require_POST
def anomaly_signal_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = AnomalySignal.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("analytics:anomaly_signal_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("analytics:anomaly_signal_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("analytics:anomaly_signal_bulk"),
            "list_url": reverse("analytics:anomaly_signal_list"),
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
    return redirect("analytics:anomaly_signal_list")



@require_http_methods(["GET", "POST"])
def anomaly_signal_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(AnomalySignal, clean_cell(row.get("Status"))),
                "signal_source": clean_cell(row.get("Signal source")),
                "anomaly_score": clean_cell(row.get("Anomaly score")),
                "false_positive": clean_cell(row.get("False positive")),
                "reviewed_by": clean_cell(row.get("Reviewed by")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Kpi Definition code"))
            if parent_code:
                parent = KpiDefinition.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no kpi definition has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = AnomalySignalForm(data)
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
            return redirect("analytics:anomaly_signal_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import anomaly signals",
        "errors": errors[:30],
        "list_url": reverse("analytics:anomaly_signal_list"),
        "sample_url": reverse("analytics:anomaly_signal_export"),
        "theme": "analytics",
    })



@require_GET
def anomaly_signal_history(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("analytics:anomaly_signal_list"),
        "theme": "analytics",
    })


@require_GET
def anomaly_signal_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(AnomalySignal.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("analytics:anomaly_signal_list")
    return render(request, "analytics/anomaly_signal/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def anomaly_signal_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in AnomalySignal.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "analytics/anomaly_signal/board.html", {"columns": columns})


@require_http_methods(["POST"])
def anomaly_signal_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = AnomalySignalForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def anomaly_signal_api_record(request, pk):
    record = AnomalySignal.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such anomaly signal."}, status=404)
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
    form = AnomalySignalForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def anomaly_signal_sheet(request, pk):
    record = get_object_or_404(AnomalySignal, pk=pk)
    return render(request, "analytics/anomaly_signal/sheet.html", {"record": record})
