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
from ..filters.packing_list import filtered_queryset
from ..forms.packing_list import PackingListForm
from ..models import PackingList, Shipment

PAGE_SIZE = 10


@require_GET
def packing_list_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": PackingList.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "shipments/packing_list/list.html", context)


@require_http_methods(["GET", "POST"])
def packing_list_create(request):
    if request.method == "POST":
        form = PackingListForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Packing List {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PackingListForm(initial=request.GET.dict())
    return render(request, "shipments/packing_list/form.html", {"form": form, "record": None})


@require_GET
def packing_list_detail(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "shipments/packing_list/detail.html", context)


@require_http_methods(["GET", "POST"])
def packing_list_update(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = PackingListForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Packing List {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PackingListForm(instance=record)
    original = PackingList.objects.get(pk=pk)
    return render(request, "shipments/packing_list/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def packing_list_delete(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Packing List {code} was deleted.")
        return redirect("shipments:packing_list_list")
    return render(request, "shipments/packing_list/delete.html", {"record": record})


@require_POST
def packing_list_advance(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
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
def packing_list_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="packing_list.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Box count",
        "Gross (kg)",
        "Net (kg)",
        "Dry ice (kg)",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Shipment code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.box_count,
            record.gross_kg,
            record.net_kg,
            record.dry_ice_kg,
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
def packing_list_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def packing_list_print(request):
    return render(request, "shipments/packing_list/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def packing_list_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in PackingList.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    box_count_stats = queryset.aggregate(
        filled=Count("box_count"),
        total=Sum("box_count"),
        average=Avg("box_count"),
        lowest=Min("box_count"),
        highest=Max("box_count"),
    )
    gross_kg_stats = queryset.aggregate(
        filled=Count("gross_kg"),
        total=Sum("gross_kg"),
        average=Avg("gross_kg"),
        lowest=Min("gross_kg"),
        highest=Max("gross_kg"),
    )
    net_kg_stats = queryset.aggregate(
        filled=Count("net_kg"),
        total=Sum("net_kg"),
        average=Avg("net_kg"),
        lowest=Min("net_kg"),
        highest=Max("net_kg"),
    )
    dry_ice_kg_stats = queryset.aggregate(
        filled=Count("dry_ice_kg"),
        total=Sum("dry_ice_kg"),
        average=Avg("dry_ice_kg"),
        lowest=Min("dry_ice_kg"),
        highest=Max("dry_ice_kg"),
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
        "box_count_stats": box_count_stats,
        "gross_kg_stats": gross_kg_stats,
        "net_kg_stats": net_kg_stats,
        "dry_ice_kg_stats": dry_ice_kg_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "shipments/packing_list/report.html", context)



@require_POST
def packing_list_clone(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while PackingList.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("shipments:packing_list_update", record.pk)


@require_POST
def packing_list_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = PackingList.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("shipments:packing_list_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("shipments:packing_list_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("shipments:packing_list_bulk"),
            "list_url": reverse("shipments:packing_list_list"),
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
    return redirect("shipments:packing_list_list")



@require_http_methods(["GET", "POST"])
def packing_list_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(PackingList, clean_cell(row.get("Status"))),
                "box_count": clean_cell(row.get("Box count")),
                "gross_kg": clean_cell(row.get("Gross (kg)")),
                "net_kg": clean_cell(row.get("Net (kg)")),
                "dry_ice_kg": clean_cell(row.get("Dry ice (kg)")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Shipment code"))
            if parent_code:
                parent = Shipment.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no shipment has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = PackingListForm(data)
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
            return redirect("shipments:packing_list_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import packing lists",
        "errors": errors[:30],
        "list_url": reverse("shipments:packing_list_list"),
        "sample_url": reverse("shipments:packing_list_export"),
        "theme": "shipments",
    })



@require_GET
def packing_list_history(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("shipments:packing_list_list"),
        "theme": "shipments",
    })


@require_GET
def packing_list_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(PackingList.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("shipments:packing_list_list")
    return render(request, "shipments/packing_list/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def packing_list_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in PackingList.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "shipments/packing_list/board.html", {"columns": columns})


@require_http_methods(["POST"])
def packing_list_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = PackingListForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def packing_list_api_record(request, pk):
    record = PackingList.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such packing list."}, status=404)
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
    form = PackingListForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def packing_list_sheet(request, pk):
    record = get_object_or_404(PackingList, pk=pk)
    return render(request, "shipments/packing_list/sheet.html", {"record": record})
