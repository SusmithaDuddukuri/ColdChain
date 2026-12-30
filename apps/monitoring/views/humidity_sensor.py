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
from ..filters.humidity_sensor import filtered_queryset
from ..forms.humidity_sensor import HumiditySensorForm
from ..models import HumiditySensor, TemperatureSensor

PAGE_SIZE = 10


@require_GET
def humidity_sensor_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": HumiditySensor.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "monitoring/humidity_sensor/list.html", context)


@require_http_methods(["GET", "POST"])
def humidity_sensor_create(request):
    if request.method == "POST":
        form = HumiditySensorForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Humidity Sensor {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = HumiditySensorForm(initial=request.GET.dict())
    return render(request, "monitoring/humidity_sensor/form.html", {"form": form, "record": None})


@require_GET
def humidity_sensor_detail(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "monitoring/humidity_sensor/detail.html", context)


@require_http_methods(["GET", "POST"])
def humidity_sensor_update(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = HumiditySensorForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Humidity Sensor {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = HumiditySensorForm(instance=record)
    original = HumiditySensor.objects.get(pk=pk)
    return render(request, "monitoring/humidity_sensor/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def humidity_sensor_delete(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Humidity Sensor {code} was deleted.")
        return redirect("monitoring:humidity_sensor_list")
    return render(request, "monitoring/humidity_sensor/delete.html", {"record": record})


@require_POST
def humidity_sensor_advance(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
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
def humidity_sensor_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="humidity_sensor.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Serial number",
        "Accuracy (%)",
        "Battery (%)",
        "Sample seconds",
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
            record.serial_number,
            record.accuracy_percent,
            record.battery_percent,
            record.sample_seconds,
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
def humidity_sensor_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def humidity_sensor_print(request):
    return render(request, "monitoring/humidity_sensor/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def humidity_sensor_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in HumiditySensor.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    accuracy_percent_stats = queryset.aggregate(
        filled=Count("accuracy_percent"),
        total=Sum("accuracy_percent"),
        average=Avg("accuracy_percent"),
        lowest=Min("accuracy_percent"),
        highest=Max("accuracy_percent"),
    )
    battery_percent_stats = queryset.aggregate(
        filled=Count("battery_percent"),
        total=Sum("battery_percent"),
        average=Avg("battery_percent"),
        lowest=Min("battery_percent"),
        highest=Max("battery_percent"),
    )
    sample_seconds_stats = queryset.aggregate(
        filled=Count("sample_seconds"),
        total=Sum("sample_seconds"),
        average=Avg("sample_seconds"),
        lowest=Min("sample_seconds"),
        highest=Max("sample_seconds"),
    )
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
        "accuracy_percent_stats": accuracy_percent_stats,
        "battery_percent_stats": battery_percent_stats,
        "sample_seconds_stats": sample_seconds_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "monitoring/humidity_sensor/report.html", context)



@require_POST
def humidity_sensor_clone(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while HumiditySensor.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("monitoring:humidity_sensor_update", record.pk)


@require_POST
def humidity_sensor_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = HumiditySensor.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("monitoring:humidity_sensor_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("monitoring:humidity_sensor_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("monitoring:humidity_sensor_bulk"),
            "list_url": reverse("monitoring:humidity_sensor_list"),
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
    return redirect("monitoring:humidity_sensor_list")



@require_http_methods(["GET", "POST"])
def humidity_sensor_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(HumiditySensor, clean_cell(row.get("Status"))),
                "serial_number": clean_cell(row.get("Serial number")),
                "accuracy_percent": clean_cell(row.get("Accuracy (%)")),
                "battery_percent": clean_cell(row.get("Battery (%)")),
                "sample_seconds": clean_cell(row.get("Sample seconds")),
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
            form = HumiditySensorForm(data)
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
            return redirect("monitoring:humidity_sensor_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import humidity sensors",
        "errors": errors[:30],
        "list_url": reverse("monitoring:humidity_sensor_list"),
        "sample_url": reverse("monitoring:humidity_sensor_export"),
        "theme": "monitoring",
    })



@require_GET
def humidity_sensor_history(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("monitoring:humidity_sensor_list"),
        "theme": "monitoring",
    })


@require_GET
def humidity_sensor_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(HumiditySensor.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("monitoring:humidity_sensor_list")
    return render(request, "monitoring/humidity_sensor/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def humidity_sensor_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in HumiditySensor.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "monitoring/humidity_sensor/board.html", {"columns": columns})


@require_http_methods(["POST"])
def humidity_sensor_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = HumiditySensorForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def humidity_sensor_api_record(request, pk):
    record = HumiditySensor.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such humidity sensor."}, status=404)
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
    form = HumiditySensorForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def humidity_sensor_sheet(request, pk):
    record = get_object_or_404(HumiditySensor, pk=pk)
    return render(request, "monitoring/humidity_sensor/sheet.html", {"record": record})
