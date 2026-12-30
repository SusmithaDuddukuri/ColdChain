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
from ..filters.gateway_device import filtered_queryset
from ..forms.gateway_device import GatewayDeviceForm
from ..models import GatewayDevice, TemperatureSensor

PAGE_SIZE = 10


@require_GET
def gateway_device_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": GatewayDevice.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "monitoring/gateway_device/list.html", context)


@require_http_methods(["GET", "POST"])
def gateway_device_create(request):
    if request.method == "POST":
        form = GatewayDeviceForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Gateway Device {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GatewayDeviceForm(initial=request.GET.dict())
    return render(request, "monitoring/gateway_device/form.html", {"form": form, "record": None})


@require_GET
def gateway_device_detail(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "monitoring/gateway_device/detail.html", context)


@require_http_methods(["GET", "POST"])
def gateway_device_update(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = GatewayDeviceForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Gateway Device {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GatewayDeviceForm(instance=record)
    original = GatewayDevice.objects.get(pk=pk)
    return render(request, "monitoring/gateway_device/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def gateway_device_delete(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Gateway Device {code} was deleted.")
        return redirect("monitoring:gateway_device_list")
    return render(request, "monitoring/gateway_device/delete.html", {"record": record})


@require_POST
def gateway_device_advance(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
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
def gateway_device_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="gateway_device.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Ip address",
        "Network type",
        "Connected sensors",
        "Uptime hours",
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
            record.ip_address,
            record.network_type,
            record.connected_sensors,
            record.uptime_hours,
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
def gateway_device_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def gateway_device_print(request):
    return render(request, "monitoring/gateway_device/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def gateway_device_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in GatewayDevice.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    connected_sensors_stats = queryset.aggregate(
        filled=Count("connected_sensors"),
        total=Sum("connected_sensors"),
        average=Avg("connected_sensors"),
        lowest=Min("connected_sensors"),
        highest=Max("connected_sensors"),
    )
    uptime_hours_stats = queryset.aggregate(
        filled=Count("uptime_hours"),
        total=Sum("uptime_hours"),
        average=Avg("uptime_hours"),
        lowest=Min("uptime_hours"),
        highest=Max("uptime_hours"),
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
        "connected_sensors_stats": connected_sensors_stats,
        "uptime_hours_stats": uptime_hours_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "monitoring/gateway_device/report.html", context)



@require_POST
def gateway_device_clone(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while GatewayDevice.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("monitoring:gateway_device_update", record.pk)


@require_POST
def gateway_device_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = GatewayDevice.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("monitoring:gateway_device_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("monitoring:gateway_device_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("monitoring:gateway_device_bulk"),
            "list_url": reverse("monitoring:gateway_device_list"),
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
    return redirect("monitoring:gateway_device_list")



@require_http_methods(["GET", "POST"])
def gateway_device_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(GatewayDevice, clean_cell(row.get("Status"))),
                "ip_address": clean_cell(row.get("Ip address")),
                "network_type": clean_cell(row.get("Network type")),
                "connected_sensors": clean_cell(row.get("Connected sensors")),
                "uptime_hours": clean_cell(row.get("Uptime hours")),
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
            form = GatewayDeviceForm(data)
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
            return redirect("monitoring:gateway_device_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import gateway devices",
        "errors": errors[:30],
        "list_url": reverse("monitoring:gateway_device_list"),
        "sample_url": reverse("monitoring:gateway_device_export"),
        "theme": "monitoring",
    })



@require_GET
def gateway_device_history(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("monitoring:gateway_device_list"),
        "theme": "monitoring",
    })


@require_GET
def gateway_device_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(GatewayDevice.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("monitoring:gateway_device_list")
    return render(request, "monitoring/gateway_device/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def gateway_device_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in GatewayDevice.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "monitoring/gateway_device/board.html", {"columns": columns})


@require_http_methods(["POST"])
def gateway_device_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = GatewayDeviceForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def gateway_device_api_record(request, pk):
    record = GatewayDevice.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such gateway device."}, status=404)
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
    form = GatewayDeviceForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def gateway_device_sheet(request, pk):
    record = get_object_or_404(GatewayDevice, pk=pk)
    return render(request, "monitoring/gateway_device/sheet.html", {"record": record})
