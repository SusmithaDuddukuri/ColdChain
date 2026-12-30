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
from ..filters.tyre_record import filtered_queryset
from ..forms.tyre_record import TyreRecordForm
from ..models import TyreRecord, Vehicle

PAGE_SIZE = 10


@require_GET
def tyre_record_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": TyreRecord.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "fleet/tyre_record/list.html", context)


@require_http_methods(["GET", "POST"])
def tyre_record_create(request):
    if request.method == "POST":
        form = TyreRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Tyre Record {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = TyreRecordForm(initial=request.GET.dict())
    return render(request, "fleet/tyre_record/form.html", {"form": form, "record": None})


@require_GET
def tyre_record_detail(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "fleet/tyre_record/detail.html", context)


@require_http_methods(["GET", "POST"])
def tyre_record_update(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = TyreRecordForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Tyre Record {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = TyreRecordForm(instance=record)
    original = TyreRecord.objects.get(pk=pk)
    return render(request, "fleet/tyre_record/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def tyre_record_delete(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Tyre Record {code} was deleted.")
        return redirect("fleet:tyre_record_list")
    return render(request, "fleet/tyre_record/delete.html", {"record": record})


@require_POST
def tyre_record_advance(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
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
def tyre_record_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="tyre_record.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Tread depth mm",
        "Tyre position",
        "Fitted (km)",
        "Puncture count",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Vehicle code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.tread_depth_mm,
            record.tyre_position,
            record.fitted_km,
            record.puncture_count,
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
def tyre_record_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def tyre_record_print(request):
    return render(request, "fleet/tyre_record/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def tyre_record_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in TyreRecord.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    tread_depth_mm_stats = queryset.aggregate(
        filled=Count("tread_depth_mm"),
        total=Sum("tread_depth_mm"),
        average=Avg("tread_depth_mm"),
        lowest=Min("tread_depth_mm"),
        highest=Max("tread_depth_mm"),
    )
    fitted_km_stats = queryset.aggregate(
        filled=Count("fitted_km"),
        total=Sum("fitted_km"),
        average=Avg("fitted_km"),
        lowest=Min("fitted_km"),
        highest=Max("fitted_km"),
    )
    puncture_count_stats = queryset.aggregate(
        filled=Count("puncture_count"),
        total=Sum("puncture_count"),
        average=Avg("puncture_count"),
        lowest=Min("puncture_count"),
        highest=Max("puncture_count"),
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
        "tread_depth_mm_stats": tread_depth_mm_stats,
        "fitted_km_stats": fitted_km_stats,
        "puncture_count_stats": puncture_count_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "fleet/tyre_record/report.html", context)



@require_POST
def tyre_record_clone(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while TyreRecord.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("fleet:tyre_record_update", record.pk)


@require_POST
def tyre_record_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = TyreRecord.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("fleet:tyre_record_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("fleet:tyre_record_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("fleet:tyre_record_bulk"),
            "list_url": reverse("fleet:tyre_record_list"),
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
    return redirect("fleet:tyre_record_list")



@require_http_methods(["GET", "POST"])
def tyre_record_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(TyreRecord, clean_cell(row.get("Status"))),
                "tread_depth_mm": clean_cell(row.get("Tread depth mm")),
                "tyre_position": clean_cell(row.get("Tyre position")),
                "fitted_km": clean_cell(row.get("Fitted (km)")),
                "puncture_count": clean_cell(row.get("Puncture count")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Vehicle code"))
            if parent_code:
                parent = Vehicle.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no vehicle has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = TyreRecordForm(data)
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
            return redirect("fleet:tyre_record_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import tyre records",
        "errors": errors[:30],
        "list_url": reverse("fleet:tyre_record_list"),
        "sample_url": reverse("fleet:tyre_record_export"),
        "theme": "fleet",
    })



@require_GET
def tyre_record_history(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("fleet:tyre_record_list"),
        "theme": "fleet",
    })


@require_GET
def tyre_record_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(TyreRecord.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("fleet:tyre_record_list")
    return render(request, "fleet/tyre_record/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def tyre_record_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in TyreRecord.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "fleet/tyre_record/board.html", {"columns": columns})


@require_http_methods(["POST"])
def tyre_record_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = TyreRecordForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def tyre_record_api_record(request, pk):
    record = TyreRecord.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such tyre record."}, status=404)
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
    form = TyreRecordForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def tyre_record_sheet(request, pk):
    record = get_object_or_404(TyreRecord, pk=pk)
    return render(request, "fleet/tyre_record/sheet.html", {"record": record})
