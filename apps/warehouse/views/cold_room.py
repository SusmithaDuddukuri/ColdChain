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
from ..filters.cold_room import filtered_queryset
from ..forms.cold_room import ColdRoomForm
from ..models import ColdRoom, Warehouse

PAGE_SIZE = 10


@require_GET
def cold_room_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": ColdRoom.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "warehouse/cold_room/list.html", context)


@require_http_methods(["GET", "POST"])
def cold_room_create(request):
    if request.method == "POST":
        form = ColdRoomForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Cold Room {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = ColdRoomForm(initial=request.GET.dict())
    return render(request, "warehouse/cold_room/form.html", {"form": form, "record": None})


@require_GET
def cold_room_detail(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "warehouse/cold_room/detail.html", context)


@require_http_methods(["GET", "POST"])
def cold_room_update(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = ColdRoomForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Cold Room {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = ColdRoomForm(instance=record)
    original = ColdRoom.objects.get(pk=pk)
    return render(request, "warehouse/cold_room/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def cold_room_delete(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Cold Room {code} was deleted.")
        return redirect("warehouse:cold_room_list")
    return render(request, "warehouse/cold_room/delete.html", {"record": record})


@require_POST
def cold_room_advance(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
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
def cold_room_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="cold_room.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Target temp (°C)",
        "Volume m3",
        "Rack count",
        "Door count",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Warehouse code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.target_temp_c,
            record.volume_m3,
            record.rack_count,
            record.door_count,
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
def cold_room_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def cold_room_print(request):
    return render(request, "warehouse/cold_room/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def cold_room_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in ColdRoom.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    target_temp_c_stats = queryset.aggregate(
        filled=Count("target_temp_c"),
        total=Sum("target_temp_c"),
        average=Avg("target_temp_c"),
        lowest=Min("target_temp_c"),
        highest=Max("target_temp_c"),
    )
    volume_m3_stats = queryset.aggregate(
        filled=Count("volume_m3"),
        total=Sum("volume_m3"),
        average=Avg("volume_m3"),
        lowest=Min("volume_m3"),
        highest=Max("volume_m3"),
    )
    rack_count_stats = queryset.aggregate(
        filled=Count("rack_count"),
        total=Sum("rack_count"),
        average=Avg("rack_count"),
        lowest=Min("rack_count"),
        highest=Max("rack_count"),
    )
    door_count_stats = queryset.aggregate(
        filled=Count("door_count"),
        total=Sum("door_count"),
        average=Avg("door_count"),
        lowest=Min("door_count"),
        highest=Max("door_count"),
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
        "target_temp_c_stats": target_temp_c_stats,
        "volume_m3_stats": volume_m3_stats,
        "rack_count_stats": rack_count_stats,
        "door_count_stats": door_count_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "warehouse/cold_room/report.html", context)



@require_POST
def cold_room_clone(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while ColdRoom.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "OPERATIONAL"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("warehouse:cold_room_update", record.pk)


@require_POST
def cold_room_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = ColdRoom.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("warehouse:cold_room_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("warehouse:cold_room_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("warehouse:cold_room_bulk"),
            "list_url": reverse("warehouse:cold_room_list"),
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
    return redirect("warehouse:cold_room_list")



@require_http_methods(["GET", "POST"])
def cold_room_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(ColdRoom, clean_cell(row.get("Status"))),
                "target_temp_c": clean_cell(row.get("Target temp (°C)")),
                "volume_m3": clean_cell(row.get("Volume m3")),
                "rack_count": clean_cell(row.get("Rack count")),
                "door_count": clean_cell(row.get("Door count")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Warehouse code"))
            if parent_code:
                parent = Warehouse.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no warehouse has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = ColdRoomForm(data)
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
            return redirect("warehouse:cold_room_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import cold rooms",
        "errors": errors[:30],
        "list_url": reverse("warehouse:cold_room_list"),
        "sample_url": reverse("warehouse:cold_room_export"),
        "theme": "warehouse",
    })



@require_GET
def cold_room_history(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("warehouse:cold_room_list"),
        "theme": "warehouse",
    })


@require_GET
def cold_room_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(ColdRoom.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("warehouse:cold_room_list")
    return render(request, "warehouse/cold_room/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def cold_room_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in ColdRoom.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "warehouse/cold_room/board.html", {"columns": columns})


@require_http_methods(["POST"])
def cold_room_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = ColdRoomForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def cold_room_api_record(request, pk):
    record = ColdRoom.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such cold room."}, status=404)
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
    form = ColdRoomForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def cold_room_sheet(request, pk):
    record = get_object_or_404(ColdRoom, pk=pk)
    return render(request, "warehouse/cold_room/sheet.html", {"record": record})
