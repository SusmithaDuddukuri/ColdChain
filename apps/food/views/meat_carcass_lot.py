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
from ..filters.meat_carcass_lot import filtered_queryset
from ..forms.meat_carcass_lot import MeatCarcassLotForm
from ..models import MeatCarcassLot, FoodProducer

PAGE_SIZE = 10


@require_GET
def meat_carcass_lot_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": MeatCarcassLot.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "food/meat_carcass_lot/list.html", context)


@require_http_methods(["GET", "POST"])
def meat_carcass_lot_create(request):
    if request.method == "POST":
        form = MeatCarcassLotForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Meat Carcass Lot {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = MeatCarcassLotForm(initial=request.GET.dict())
    return render(request, "food/meat_carcass_lot/form.html", {"form": form, "record": None})


@require_GET
def meat_carcass_lot_detail(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "food/meat_carcass_lot/detail.html", context)


@require_http_methods(["GET", "POST"])
def meat_carcass_lot_update(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = MeatCarcassLotForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Meat Carcass Lot {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = MeatCarcassLotForm(instance=record)
    original = MeatCarcassLot.objects.get(pk=pk)
    return render(request, "food/meat_carcass_lot/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def meat_carcass_lot_delete(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Meat Carcass Lot {code} was deleted.")
        return redirect("food:meat_carcass_lot_list")
    return render(request, "food/meat_carcass_lot/delete.html", {"record": record})


@require_POST
def meat_carcass_lot_advance(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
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
def meat_carcass_lot_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="meat_carcass_lot.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Carcass count",
        "Core temp (°C)",
        "Slaughter date",
        "Vet approved",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Food Producer code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.carcass_count,
            record.core_temp_c,
            record.slaughter_date,
            record.vet_approved,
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
def meat_carcass_lot_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def meat_carcass_lot_print(request):
    return render(request, "food/meat_carcass_lot/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def meat_carcass_lot_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in MeatCarcassLot.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    carcass_count_stats = queryset.aggregate(
        filled=Count("carcass_count"),
        total=Sum("carcass_count"),
        average=Avg("carcass_count"),
        lowest=Min("carcass_count"),
        highest=Max("carcass_count"),
    )
    core_temp_c_stats = queryset.aggregate(
        filled=Count("core_temp_c"),
        total=Sum("core_temp_c"),
        average=Avg("core_temp_c"),
        lowest=Min("core_temp_c"),
        highest=Max("core_temp_c"),
    )
    slaughter_date_stats = queryset.aggregate(
        filled=Count("slaughter_date"),
        earliest=Min("slaughter_date"),
        latest=Max("slaughter_date"),
    )
    vet_approved_yes = queryset.filter(vet_approved=True).count()
    vet_approved_percent = round(vet_approved_yes * 100 / total) if total else 0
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
        "carcass_count_stats": carcass_count_stats,
        "core_temp_c_stats": core_temp_c_stats,
        "slaughter_date_stats": slaughter_date_stats,
        "vet_approved_yes": vet_approved_yes,
        "vet_approved_percent": vet_approved_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "food/meat_carcass_lot/report.html", context)



@require_POST
def meat_carcass_lot_clone(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while MeatCarcassLot.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("food:meat_carcass_lot_update", record.pk)


@require_POST
def meat_carcass_lot_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = MeatCarcassLot.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("food:meat_carcass_lot_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("food:meat_carcass_lot_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("food:meat_carcass_lot_bulk"),
            "list_url": reverse("food:meat_carcass_lot_list"),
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
    return redirect("food:meat_carcass_lot_list")



@require_http_methods(["GET", "POST"])
def meat_carcass_lot_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(MeatCarcassLot, clean_cell(row.get("Status"))),
                "carcass_count": clean_cell(row.get("Carcass count")),
                "core_temp_c": clean_cell(row.get("Core temp (°C)")),
                "slaughter_date": clean_cell(row.get("Slaughter date")),
                "vet_approved": clean_cell(row.get("Vet approved")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Food Producer code"))
            if parent_code:
                parent = FoodProducer.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no food producer has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = MeatCarcassLotForm(data)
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
            return redirect("food:meat_carcass_lot_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import meat carcass lots",
        "errors": errors[:30],
        "list_url": reverse("food:meat_carcass_lot_list"),
        "sample_url": reverse("food:meat_carcass_lot_export"),
        "theme": "food",
    })



@require_GET
def meat_carcass_lot_history(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("food:meat_carcass_lot_list"),
        "theme": "food",
    })


@require_GET
def meat_carcass_lot_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(MeatCarcassLot.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("food:meat_carcass_lot_list")
    return render(request, "food/meat_carcass_lot/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def meat_carcass_lot_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in MeatCarcassLot.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "food/meat_carcass_lot/board.html", {"columns": columns})


@require_http_methods(["POST"])
def meat_carcass_lot_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = MeatCarcassLotForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def meat_carcass_lot_api_record(request, pk):
    record = MeatCarcassLot.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such meat carcass lot."}, status=404)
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
    form = MeatCarcassLotForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def meat_carcass_lot_sheet(request, pk):
    record = get_object_or_404(MeatCarcassLot, pk=pk)
    return render(request, "food/meat_carcass_lot/sheet.html", {"record": record})
