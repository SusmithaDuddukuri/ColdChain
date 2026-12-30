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
from ..filters.signature_request import filtered_queryset
from ..forms.signature_request import SignatureRequestForm
from ..models import SignatureRequest, DocumentFolder

PAGE_SIZE = 10


@require_GET
def signature_request_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": SignatureRequest.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "documents/signature_request/list.html", context)


@require_http_methods(["GET", "POST"])
def signature_request_create(request):
    if request.method == "POST":
        form = SignatureRequestForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Signature Request {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SignatureRequestForm(initial=request.GET.dict())
    return render(request, "documents/signature_request/form.html", {"form": form, "record": None})


@require_GET
def signature_request_detail(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "documents/signature_request/detail.html", context)


@require_http_methods(["GET", "POST"])
def signature_request_update(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = SignatureRequestForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Signature Request {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SignatureRequestForm(instance=record)
    original = SignatureRequest.objects.get(pk=pk)
    return render(request, "documents/signature_request/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def signature_request_delete(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Signature Request {code} was deleted.")
        return redirect("documents:signature_request_list")
    return render(request, "documents/signature_request/delete.html", {"record": record})


@require_POST
def signature_request_advance(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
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
def signature_request_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="signature_request.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Signer email",
        "Sent date",
        "Signed",
        "Reminder count",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Document Folder code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.signer_email,
            record.sent_date,
            record.signed,
            record.reminder_count,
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
def signature_request_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def signature_request_print(request):
    return render(request, "documents/signature_request/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def signature_request_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in SignatureRequest.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    sent_date_stats = queryset.aggregate(
        filled=Count("sent_date"),
        earliest=Min("sent_date"),
        latest=Max("sent_date"),
    )
    signed_yes = queryset.filter(signed=True).count()
    signed_percent = round(signed_yes * 100 / total) if total else 0
    reminder_count_stats = queryset.aggregate(
        filled=Count("reminder_count"),
        total=Sum("reminder_count"),
        average=Avg("reminder_count"),
        lowest=Min("reminder_count"),
        highest=Max("reminder_count"),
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
        "sent_date_stats": sent_date_stats,
        "signed_yes": signed_yes,
        "signed_percent": signed_percent,
        "reminder_count_stats": reminder_count_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "documents/signature_request/report.html", context)



@require_POST
def signature_request_clone(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while SignatureRequest.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("documents:signature_request_update", record.pk)


@require_POST
def signature_request_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = SignatureRequest.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("documents:signature_request_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("documents:signature_request_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("documents:signature_request_bulk"),
            "list_url": reverse("documents:signature_request_list"),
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
    return redirect("documents:signature_request_list")



@require_http_methods(["GET", "POST"])
def signature_request_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(SignatureRequest, clean_cell(row.get("Status"))),
                "signer_email": clean_cell(row.get("Signer email")),
                "sent_date": clean_cell(row.get("Sent date")),
                "signed": clean_cell(row.get("Signed")),
                "reminder_count": clean_cell(row.get("Reminder count")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Document Folder code"))
            if parent_code:
                parent = DocumentFolder.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no document folder has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = SignatureRequestForm(data)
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
            return redirect("documents:signature_request_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import signature requests",
        "errors": errors[:30],
        "list_url": reverse("documents:signature_request_list"),
        "sample_url": reverse("documents:signature_request_export"),
        "theme": "documents",
    })



@require_GET
def signature_request_history(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("documents:signature_request_list"),
        "theme": "documents",
    })


@require_GET
def signature_request_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(SignatureRequest.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("documents:signature_request_list")
    return render(request, "documents/signature_request/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def signature_request_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in SignatureRequest.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "documents/signature_request/board.html", {"columns": columns})


@require_http_methods(["POST"])
def signature_request_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = SignatureRequestForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def signature_request_api_record(request, pk):
    record = SignatureRequest.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such signature request."}, status=404)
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
    form = SignatureRequestForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def signature_request_sheet(request, pk):
    record = get_object_or_404(SignatureRequest, pk=pk)
    return render(request, "documents/signature_request/sheet.html", {"record": record})
