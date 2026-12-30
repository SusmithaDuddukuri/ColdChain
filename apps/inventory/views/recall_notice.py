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
from ..filters.recall_notice import filtered_queryset
from ..forms.recall_notice import RecallNoticeForm
from ..models import RecallNotice, Product

PAGE_SIZE = 10


@require_GET
def recall_notice_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": RecallNotice.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "inventory/recall_notice/list.html", context)


@require_http_methods(["GET", "POST"])
def recall_notice_create(request):
    if request.method == "POST":
        form = RecallNoticeForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Recall Notice {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = RecallNoticeForm(initial=request.GET.dict())
    return render(request, "inventory/recall_notice/form.html", {"form": form, "record": None})


@require_GET
def recall_notice_detail(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "inventory/recall_notice/detail.html", context)


@require_http_methods(["GET", "POST"])
def recall_notice_update(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = RecallNoticeForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Recall Notice {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = RecallNoticeForm(instance=record)
    original = RecallNotice.objects.get(pk=pk)
    return render(request, "inventory/recall_notice/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def recall_notice_delete(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Recall Notice {code} was deleted.")
        return redirect("inventory:recall_notice_list")
    return render(request, "inventory/recall_notice/delete.html", {"record": record})


@require_POST
def recall_notice_advance(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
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
def recall_notice_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="recall_notice.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Recall class",
        "Affected qty",
        "Regulator ref",
        "Public notice",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Product code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.recall_class,
            record.affected_qty,
            record.regulator_ref,
            record.public_notice,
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
def recall_notice_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def recall_notice_print(request):
    return render(request, "inventory/recall_notice/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def recall_notice_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in RecallNotice.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    affected_qty_stats = queryset.aggregate(
        filled=Count("affected_qty"),
        total=Sum("affected_qty"),
        average=Avg("affected_qty"),
        lowest=Min("affected_qty"),
        highest=Max("affected_qty"),
    )
    public_notice_yes = queryset.filter(public_notice=True).count()
    public_notice_percent = round(public_notice_yes * 100 / total) if total else 0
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
        "affected_qty_stats": affected_qty_stats,
        "public_notice_yes": public_notice_yes,
        "public_notice_percent": public_notice_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "inventory/recall_notice/report.html", context)



@require_POST
def recall_notice_clone(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while RecallNotice.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "OPEN"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("inventory:recall_notice_update", record.pk)


@require_POST
def recall_notice_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = RecallNotice.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("inventory:recall_notice_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("inventory:recall_notice_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("inventory:recall_notice_bulk"),
            "list_url": reverse("inventory:recall_notice_list"),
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
    return redirect("inventory:recall_notice_list")



@require_http_methods(["GET", "POST"])
def recall_notice_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(RecallNotice, clean_cell(row.get("Status"))),
                "recall_class": clean_cell(row.get("Recall class")),
                "affected_qty": clean_cell(row.get("Affected qty")),
                "regulator_ref": clean_cell(row.get("Regulator ref")),
                "public_notice": clean_cell(row.get("Public notice")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Product code"))
            if parent_code:
                parent = Product.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no product has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = RecallNoticeForm(data)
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
            return redirect("inventory:recall_notice_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import recall notices",
        "errors": errors[:30],
        "list_url": reverse("inventory:recall_notice_list"),
        "sample_url": reverse("inventory:recall_notice_export"),
        "theme": "inventory",
    })



@require_GET
def recall_notice_history(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("inventory:recall_notice_list"),
        "theme": "inventory",
    })


@require_GET
def recall_notice_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(RecallNotice.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("inventory:recall_notice_list")
    return render(request, "inventory/recall_notice/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def recall_notice_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in RecallNotice.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "inventory/recall_notice/board.html", {"columns": columns})


@require_http_methods(["POST"])
def recall_notice_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = RecallNoticeForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def recall_notice_api_record(request, pk):
    record = RecallNotice.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such recall notice."}, status=404)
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
    form = RecallNoticeForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def recall_notice_sheet(request, pk):
    record = get_object_or_404(RecallNotice, pk=pk)
    return render(request, "inventory/recall_notice/sheet.html", {"record": record})
