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
from ..filters.food_recall_drill import filtered_queryset
from ..forms.food_recall_drill import FoodRecallDrillForm
from ..models import FoodRecallDrill, FoodProducer

PAGE_SIZE = 10


@require_GET
def food_recall_drill_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": FoodRecallDrill.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "food/food_recall_drill/list.html", context)


@require_http_methods(["GET", "POST"])
def food_recall_drill_create(request):
    if request.method == "POST":
        form = FoodRecallDrillForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Food Recall Drill {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = FoodRecallDrillForm(initial=request.GET.dict())
    return render(request, "food/food_recall_drill/form.html", {"form": form, "record": None})


@require_GET
def food_recall_drill_detail(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "food/food_recall_drill/detail.html", context)


@require_http_methods(["GET", "POST"])
def food_recall_drill_update(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = FoodRecallDrillForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Food Recall Drill {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = FoodRecallDrillForm(instance=record)
    original = FoodRecallDrill.objects.get(pk=pk)
    return render(request, "food/food_recall_drill/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def food_recall_drill_delete(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Food Recall Drill {code} was deleted.")
        return redirect("food:food_recall_drill_list")
    return render(request, "food/food_recall_drill/delete.html", {"record": record})


@require_POST
def food_recall_drill_advance(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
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
def food_recall_drill_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="food_recall_drill.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Duration (minutes)",
        "Traced (%)",
        "Coordinator name",
        "Successful",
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
            record.duration_minutes,
            record.traced_percent,
            record.coordinator_name,
            record.successful,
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
def food_recall_drill_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def food_recall_drill_print(request):
    return render(request, "food/food_recall_drill/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def food_recall_drill_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in FoodRecallDrill.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    duration_minutes_stats = queryset.aggregate(
        filled=Count("duration_minutes"),
        total=Sum("duration_minutes"),
        average=Avg("duration_minutes"),
        lowest=Min("duration_minutes"),
        highest=Max("duration_minutes"),
    )
    traced_percent_stats = queryset.aggregate(
        filled=Count("traced_percent"),
        total=Sum("traced_percent"),
        average=Avg("traced_percent"),
        lowest=Min("traced_percent"),
        highest=Max("traced_percent"),
    )
    successful_yes = queryset.filter(successful=True).count()
    successful_percent = round(successful_yes * 100 / total) if total else 0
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
        "duration_minutes_stats": duration_minutes_stats,
        "traced_percent_stats": traced_percent_stats,
        "successful_yes": successful_yes,
        "successful_percent": successful_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "food/food_recall_drill/report.html", context)



@require_POST
def food_recall_drill_clone(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while FoodRecallDrill.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "RECORDED"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("food:food_recall_drill_update", record.pk)


@require_POST
def food_recall_drill_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = FoodRecallDrill.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("food:food_recall_drill_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("food:food_recall_drill_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("food:food_recall_drill_bulk"),
            "list_url": reverse("food:food_recall_drill_list"),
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
    return redirect("food:food_recall_drill_list")



@require_http_methods(["GET", "POST"])
def food_recall_drill_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(FoodRecallDrill, clean_cell(row.get("Status"))),
                "duration_minutes": clean_cell(row.get("Duration (minutes)")),
                "traced_percent": clean_cell(row.get("Traced (%)")),
                "coordinator_name": clean_cell(row.get("Coordinator name")),
                "successful": clean_cell(row.get("Successful")),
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
            form = FoodRecallDrillForm(data)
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
            return redirect("food:food_recall_drill_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import food recall drills",
        "errors": errors[:30],
        "list_url": reverse("food:food_recall_drill_list"),
        "sample_url": reverse("food:food_recall_drill_export"),
        "theme": "food",
    })



@require_GET
def food_recall_drill_history(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("food:food_recall_drill_list"),
        "theme": "food",
    })


@require_GET
def food_recall_drill_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(FoodRecallDrill.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("food:food_recall_drill_list")
    return render(request, "food/food_recall_drill/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def food_recall_drill_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in FoodRecallDrill.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "food/food_recall_drill/board.html", {"columns": columns})


@require_http_methods(["POST"])
def food_recall_drill_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = FoodRecallDrillForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def food_recall_drill_api_record(request, pk):
    record = FoodRecallDrill.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such food recall drill."}, status=404)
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
    form = FoodRecallDrillForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def food_recall_drill_sheet(request, pk):
    record = get_object_or_404(FoodRecallDrill, pk=pk)
    return render(request, "food/food_recall_drill/sheet.html", {"record": record})
