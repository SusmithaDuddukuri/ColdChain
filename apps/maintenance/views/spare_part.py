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
from ..filters.spare_part import filtered_queryset
from ..forms.spare_part import SparePartForm
from ..models import SparePart, ServiceWorkshop

PAGE_SIZE = 10


@require_GET
def spare_part_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": SparePart.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "maintenance/spare_part/list.html", context)


@require_http_methods(["GET", "POST"])
def spare_part_create(request):
    if request.method == "POST":
        form = SparePartForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Spare Part {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SparePartForm(initial=request.GET.dict())
    return render(request, "maintenance/spare_part/form.html", {"form": form, "record": None})


@require_GET
def spare_part_detail(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "maintenance/spare_part/detail.html", context)


@require_http_methods(["GET", "POST"])
def spare_part_update(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = SparePartForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Spare Part {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SparePartForm(instance=record)
    original = SparePart.objects.get(pk=pk)
    return render(request, "maintenance/spare_part/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def spare_part_delete(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Spare Part {code} was deleted.")
        return redirect("maintenance:spare_part_list")
    return render(request, "maintenance/spare_part/delete.html", {"record": record})


@require_POST
def spare_part_advance(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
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
def spare_part_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="spare_part.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Part number",
        "Unit cost (₹)",
        "Stock qty",
        "Critical",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Service Workshop code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.part_number,
            record.unit_cost_inr,
            record.stock_qty,
            record.critical,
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
def spare_part_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def spare_part_print(request):
    return render(request, "maintenance/spare_part/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def spare_part_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in SparePart.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    unit_cost_inr_stats = queryset.aggregate(
        filled=Count("unit_cost_inr"),
        total=Sum("unit_cost_inr"),
        average=Avg("unit_cost_inr"),
        lowest=Min("unit_cost_inr"),
        highest=Max("unit_cost_inr"),
    )
    stock_qty_stats = queryset.aggregate(
        filled=Count("stock_qty"),
        total=Sum("stock_qty"),
        average=Avg("stock_qty"),
        lowest=Min("stock_qty"),
        highest=Max("stock_qty"),
    )
    critical_yes = queryset.filter(critical=True).count()
    critical_percent = round(critical_yes * 100 / total) if total else 0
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
        "unit_cost_inr_stats": unit_cost_inr_stats,
        "stock_qty_stats": stock_qty_stats,
        "critical_yes": critical_yes,
        "critical_percent": critical_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "maintenance/spare_part/report.html", context)



@require_POST
def spare_part_clone(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while SparePart.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("maintenance:spare_part_update", record.pk)


@require_POST
def spare_part_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = SparePart.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("maintenance:spare_part_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("maintenance:spare_part_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("maintenance:spare_part_bulk"),
            "list_url": reverse("maintenance:spare_part_list"),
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
    return redirect("maintenance:spare_part_list")



@require_http_methods(["GET", "POST"])
def spare_part_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(SparePart, clean_cell(row.get("Status"))),
                "part_number": clean_cell(row.get("Part number")),
                "unit_cost_inr": clean_cell(row.get("Unit cost (₹)")),
                "stock_qty": clean_cell(row.get("Stock qty")),
                "critical": clean_cell(row.get("Critical")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Service Workshop code"))
            if parent_code:
                parent = ServiceWorkshop.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no service workshop has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = SparePartForm(data)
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
            return redirect("maintenance:spare_part_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import spare parts",
        "errors": errors[:30],
        "list_url": reverse("maintenance:spare_part_list"),
        "sample_url": reverse("maintenance:spare_part_export"),
        "theme": "maintenance",
    })



@require_GET
def spare_part_history(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("maintenance:spare_part_list"),
        "theme": "maintenance",
    })


@require_GET
def spare_part_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(SparePart.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("maintenance:spare_part_list")
    return render(request, "maintenance/spare_part/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def spare_part_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in SparePart.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "maintenance/spare_part/board.html", {"columns": columns})


@require_http_methods(["POST"])
def spare_part_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = SparePartForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def spare_part_api_record(request, pk):
    record = SparePart.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such spare part."}, status=404)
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
    form = SparePartForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def spare_part_sheet(request, pk):
    record = get_object_or_404(SparePart, pk=pk)
    return render(request, "maintenance/spare_part/sheet.html", {"record": record})
