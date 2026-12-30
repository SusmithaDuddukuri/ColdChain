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
from ..filters.vaccine_lot import filtered_queryset
from ..forms.vaccine_lot import VaccineLotForm
from ..models import VaccineLot

PAGE_SIZE = 10


@require_GET
def vaccine_lot_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": VaccineLot.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "pharma/vaccine_lot/list.html", context)


@require_http_methods(["GET", "POST"])
def vaccine_lot_create(request):
    if request.method == "POST":
        form = VaccineLotForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Vaccine Lot {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = VaccineLotForm(initial=request.GET.dict())
    return render(request, "pharma/vaccine_lot/form.html", {"form": form, "record": None})


@require_GET
def vaccine_lot_detail(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Vial Monitors",
                "count": record.vial_monitor_items.count(),
                "list_url": "pharma:vial_monitor_list",
                "create_url": "pharma:vial_monitor_create",
            },
            {
                "title": "Immunisation Centres",
                "count": record.immunisation_centre_items.count(),
                "list_url": "pharma:immunisation_centre_list",
                "create_url": "pharma:immunisation_centre_create",
            },
            {
                "title": "Vaccine Allocations",
                "count": record.vaccine_allocation_items.count(),
                "list_url": "pharma:vaccine_allocation_list",
                "create_url": "pharma:vaccine_allocation_create",
            },
            {
                "title": "Ice Lined Refrigerators",
                "count": record.ice_lined_refrigerator_items.count(),
                "list_url": "pharma:ice_lined_refrigerator_list",
                "create_url": "pharma:ice_lined_refrigerator_create",
            },
            {
                "title": "Vaccine Carriers",
                "count": record.vaccine_carrier_items.count(),
                "list_url": "pharma:vaccine_carrier_list",
                "create_url": "pharma:vaccine_carrier_create",
            },
            {
                "title": "Wastage Records",
                "count": record.wastage_record_items.count(),
                "list_url": "pharma:wastage_record_list",
                "create_url": "pharma:wastage_record_create",
            },
            {
                "title": "Vaccination Sessions",
                "count": record.vaccination_session_items.count(),
                "list_url": "pharma:vaccination_session_list",
                "create_url": "pharma:vaccination_session_create",
            },
            {
                "title": "Clinical Trial Kits",
                "count": record.clinical_trial_kit_items.count(),
                "list_url": "pharma:clinical_trial_kit_list",
                "create_url": "pharma:clinical_trial_kit_create",
            },
            {
                "title": "Blood Unit Transports",
                "count": record.blood_unit_transport_items.count(),
                "list_url": "pharma:blood_unit_transport_list",
                "create_url": "pharma:blood_unit_transport_create",
            },
            {
                "title": "Adverse Events",
                "count": record.adverse_event_items.count(),
                "list_url": "pharma:adverse_event_list",
                "create_url": "pharma:adverse_event_create",
            },
            {
                "title": "Cold Box Dispatches",
                "count": record.cold_box_dispatch_items.count(),
                "list_url": "pharma:cold_box_dispatch_list",
                "create_url": "pharma:cold_box_dispatch_create",
            },
        ],
    }
    return render(request, "pharma/vaccine_lot/detail.html", context)


@require_http_methods(["GET", "POST"])
def vaccine_lot_update(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = VaccineLotForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Vaccine Lot {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = VaccineLotForm(instance=record)
    original = VaccineLot.objects.get(pk=pk)
    return render(request, "pharma/vaccine_lot/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def vaccine_lot_delete(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Vaccine Lot {code} was deleted.")
        return redirect("pharma:vaccine_lot_list")
    return render(request, "pharma/vaccine_lot/delete.html", {"record": record})


@require_POST
def vaccine_lot_advance(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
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
def vaccine_lot_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="vaccine_lot.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Vaccine name",
        "Dose count",
        "Expiry date",
        "Vvm stage",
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
            record.vaccine_name,
            record.dose_count,
            record.expiry_date,
            record.vvm_stage,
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
def vaccine_lot_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def vaccine_lot_print(request):
    return render(request, "pharma/vaccine_lot/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def vaccine_lot_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in VaccineLot.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    dose_count_stats = queryset.aggregate(
        filled=Count("dose_count"),
        total=Sum("dose_count"),
        average=Avg("dose_count"),
        lowest=Min("dose_count"),
        highest=Max("dose_count"),
    )
    expiry_date_stats = queryset.aggregate(
        filled=Count("expiry_date"),
        earliest=Min("expiry_date"),
        latest=Max("expiry_date"),
    )
    vvm_stage_stats = queryset.aggregate(
        filled=Count("vvm_stage"),
        total=Sum("vvm_stage"),
        average=Avg("vvm_stage"),
        lowest=Min("vvm_stage"),
        highest=Max("vvm_stage"),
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
        "dose_count_stats": dose_count_stats,
        "expiry_date_stats": expiry_date_stats,
        "vvm_stage_stats": vvm_stage_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "pharma/vaccine_lot/report.html", context)



@require_POST
def vaccine_lot_clone(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while VaccineLot.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("pharma:vaccine_lot_update", record.pk)


@require_POST
def vaccine_lot_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = VaccineLot.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("pharma:vaccine_lot_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("pharma:vaccine_lot_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("pharma:vaccine_lot_bulk"),
            "list_url": reverse("pharma:vaccine_lot_list"),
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
    return redirect("pharma:vaccine_lot_list")



@require_http_methods(["GET", "POST"])
def vaccine_lot_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(VaccineLot, clean_cell(row.get("Status"))),
                "vaccine_name": clean_cell(row.get("Vaccine name")),
                "dose_count": clean_cell(row.get("Dose count")),
                "expiry_date": clean_cell(row.get("Expiry date")),
                "vvm_stage": clean_cell(row.get("Vvm stage")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = VaccineLotForm(data)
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
            return redirect("pharma:vaccine_lot_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import vaccine lots",
        "errors": errors[:30],
        "list_url": reverse("pharma:vaccine_lot_list"),
        "sample_url": reverse("pharma:vaccine_lot_export"),
        "theme": "pharma",
    })



@require_GET
def vaccine_lot_history(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("pharma:vaccine_lot_list"),
        "theme": "pharma",
    })


@require_GET
def vaccine_lot_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(VaccineLot.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("pharma:vaccine_lot_list")
    return render(request, "pharma/vaccine_lot/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def vaccine_lot_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in VaccineLot.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "pharma/vaccine_lot/board.html", {"columns": columns})


@require_http_methods(["POST"])
def vaccine_lot_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = VaccineLotForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def vaccine_lot_api_record(request, pk):
    record = VaccineLot.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such vaccine lot."}, status=404)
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
    form = VaccineLotForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def vaccine_lot_sheet(request, pk):
    record = get_object_or_404(VaccineLot, pk=pk)
    return render(request, "pharma/vaccine_lot/sheet.html", {"record": record})
