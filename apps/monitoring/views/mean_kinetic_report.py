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
from ..filters.mean_kinetic_report import filtered_queryset
from ..forms.mean_kinetic_report import MeanKineticReportForm
from ..models import MeanKineticReport, TemperatureSensor

PAGE_SIZE = 10


@require_GET
def mean_kinetic_report_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": MeanKineticReport.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "monitoring/mean_kinetic_report/list.html", context)


@require_http_methods(["GET", "POST"])
def mean_kinetic_report_create(request):
    if request.method == "POST":
        form = MeanKineticReportForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Mean Kinetic Report {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = MeanKineticReportForm(initial=request.GET.dict())
    return render(request, "monitoring/mean_kinetic_report/form.html", {"form": form, "record": None})


@require_GET
def mean_kinetic_report_detail(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "monitoring/mean_kinetic_report/detail.html", context)


@require_http_methods(["GET", "POST"])
def mean_kinetic_report_update(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = MeanKineticReportForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Mean Kinetic Report {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = MeanKineticReportForm(instance=record)
    original = MeanKineticReport.objects.get(pk=pk)
    return render(request, "monitoring/mean_kinetic_report/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def mean_kinetic_report_delete(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Mean Kinetic Report {code} was deleted.")
        return redirect("monitoring:mean_kinetic_report_list")
    return render(request, "monitoring/mean_kinetic_report/delete.html", {"record": record})


@require_POST
def mean_kinetic_report_advance(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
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
def mean_kinetic_report_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="mean_kinetic_report.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Mkt value (°C)",
        "Period days",
        "Reading count",
        "Acceptable",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Temperature Sensor code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.mkt_value_c,
            record.period_days,
            record.reading_count,
            record.acceptable,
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
def mean_kinetic_report_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def mean_kinetic_report_print(request):
    return render(request, "monitoring/mean_kinetic_report/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def mean_kinetic_report_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in MeanKineticReport.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    mkt_value_c_stats = queryset.aggregate(
        filled=Count("mkt_value_c"),
        total=Sum("mkt_value_c"),
        average=Avg("mkt_value_c"),
        lowest=Min("mkt_value_c"),
        highest=Max("mkt_value_c"),
    )
    period_days_stats = queryset.aggregate(
        filled=Count("period_days"),
        total=Sum("period_days"),
        average=Avg("period_days"),
        lowest=Min("period_days"),
        highest=Max("period_days"),
    )
    reading_count_stats = queryset.aggregate(
        filled=Count("reading_count"),
        total=Sum("reading_count"),
        average=Avg("reading_count"),
        lowest=Min("reading_count"),
        highest=Max("reading_count"),
    )
    acceptable_yes = queryset.filter(acceptable=True).count()
    acceptable_percent = round(acceptable_yes * 100 / total) if total else 0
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
        "mkt_value_c_stats": mkt_value_c_stats,
        "period_days_stats": period_days_stats,
        "reading_count_stats": reading_count_stats,
        "acceptable_yes": acceptable_yes,
        "acceptable_percent": acceptable_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "monitoring/mean_kinetic_report/report.html", context)



@require_POST
def mean_kinetic_report_clone(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while MeanKineticReport.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("monitoring:mean_kinetic_report_update", record.pk)


@require_POST
def mean_kinetic_report_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = MeanKineticReport.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("monitoring:mean_kinetic_report_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("monitoring:mean_kinetic_report_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("monitoring:mean_kinetic_report_bulk"),
            "list_url": reverse("monitoring:mean_kinetic_report_list"),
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
    return redirect("monitoring:mean_kinetic_report_list")



@require_http_methods(["GET", "POST"])
def mean_kinetic_report_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(MeanKineticReport, clean_cell(row.get("Status"))),
                "mkt_value_c": clean_cell(row.get("Mkt value (°C)")),
                "period_days": clean_cell(row.get("Period days")),
                "reading_count": clean_cell(row.get("Reading count")),
                "acceptable": clean_cell(row.get("Acceptable")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Temperature Sensor code"))
            if parent_code:
                parent = TemperatureSensor.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no temperature sensor has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = MeanKineticReportForm(data)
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
            return redirect("monitoring:mean_kinetic_report_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import mean kinetic reports",
        "errors": errors[:30],
        "list_url": reverse("monitoring:mean_kinetic_report_list"),
        "sample_url": reverse("monitoring:mean_kinetic_report_export"),
        "theme": "monitoring",
    })



@require_GET
def mean_kinetic_report_history(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("monitoring:mean_kinetic_report_list"),
        "theme": "monitoring",
    })


@require_GET
def mean_kinetic_report_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(MeanKineticReport.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("monitoring:mean_kinetic_report_list")
    return render(request, "monitoring/mean_kinetic_report/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def mean_kinetic_report_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in MeanKineticReport.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "monitoring/mean_kinetic_report/board.html", {"columns": columns})


@require_http_methods(["POST"])
def mean_kinetic_report_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = MeanKineticReportForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def mean_kinetic_report_api_record(request, pk):
    record = MeanKineticReport.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such mean kinetic report."}, status=404)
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
    form = MeanKineticReportForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def mean_kinetic_report_sheet(request, pk):
    record = get_object_or_404(MeanKineticReport, pk=pk)
    return render(request, "monitoring/mean_kinetic_report/sheet.html", {"record": record})
