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
from ..filters.vaccination_session import filtered_queryset
from ..forms.vaccination_session import VaccinationSessionForm
from ..models import VaccinationSession, VaccineLot

PAGE_SIZE = 10


@require_GET
def vaccination_session_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": VaccinationSession.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "pharma/vaccination_session/list.html", context)


@require_http_methods(["GET", "POST"])
def vaccination_session_create(request):
    if request.method == "POST":
        form = VaccinationSessionForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Vaccination Session {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = VaccinationSessionForm(initial=request.GET.dict())
    return render(request, "pharma/vaccination_session/form.html", {"form": form, "record": None})


@require_GET
def vaccination_session_detail(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "pharma/vaccination_session/detail.html", context)


@require_http_methods(["GET", "POST"])
def vaccination_session_update(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = VaccinationSessionForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Vaccination Session {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = VaccinationSessionForm(instance=record)
    original = VaccinationSession.objects.get(pk=pk)
    return render(request, "pharma/vaccination_session/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def vaccination_session_delete(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Vaccination Session {code} was deleted.")
        return redirect("pharma:vaccination_session_list")
    return render(request, "pharma/vaccination_session/delete.html", {"record": record})


@require_POST
def vaccination_session_advance(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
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
def vaccination_session_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="vaccination_session.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Session date",
        "Centre ref",
        "Target children",
        "Outreach",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Vaccine Lot code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.session_date,
            record.centre_ref,
            record.target_children,
            record.outreach,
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
def vaccination_session_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def vaccination_session_print(request):
    return render(request, "pharma/vaccination_session/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def vaccination_session_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in VaccinationSession.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    session_date_stats = queryset.aggregate(
        filled=Count("session_date"),
        earliest=Min("session_date"),
        latest=Max("session_date"),
    )
    target_children_stats = queryset.aggregate(
        filled=Count("target_children"),
        total=Sum("target_children"),
        average=Avg("target_children"),
        lowest=Min("target_children"),
        highest=Max("target_children"),
    )
    outreach_yes = queryset.filter(outreach=True).count()
    outreach_percent = round(outreach_yes * 100 / total) if total else 0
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
        "session_date_stats": session_date_stats,
        "target_children_stats": target_children_stats,
        "outreach_yes": outreach_yes,
        "outreach_percent": outreach_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "pharma/vaccination_session/report.html", context)



@require_POST
def vaccination_session_clone(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while VaccinationSession.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "PLANNED"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("pharma:vaccination_session_update", record.pk)


@require_POST
def vaccination_session_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = VaccinationSession.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("pharma:vaccination_session_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("pharma:vaccination_session_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("pharma:vaccination_session_bulk"),
            "list_url": reverse("pharma:vaccination_session_list"),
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
    return redirect("pharma:vaccination_session_list")



@require_http_methods(["GET", "POST"])
def vaccination_session_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(VaccinationSession, clean_cell(row.get("Status"))),
                "session_date": clean_cell(row.get("Session date")),
                "centre_ref": clean_cell(row.get("Centre ref")),
                "target_children": clean_cell(row.get("Target children")),
                "outreach": clean_cell(row.get("Outreach")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Vaccine Lot code"))
            if parent_code:
                parent = VaccineLot.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no vaccine lot has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = VaccinationSessionForm(data)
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
            return redirect("pharma:vaccination_session_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import vaccination sessions",
        "errors": errors[:30],
        "list_url": reverse("pharma:vaccination_session_list"),
        "sample_url": reverse("pharma:vaccination_session_export"),
        "theme": "pharma",
    })



@require_GET
def vaccination_session_history(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("pharma:vaccination_session_list"),
        "theme": "pharma",
    })


@require_GET
def vaccination_session_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(VaccinationSession.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("pharma:vaccination_session_list")
    return render(request, "pharma/vaccination_session/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def vaccination_session_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in VaccinationSession.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "pharma/vaccination_session/board.html", {"columns": columns})


@require_http_methods(["POST"])
def vaccination_session_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = VaccinationSessionForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def vaccination_session_api_record(request, pk):
    record = VaccinationSession.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such vaccination session."}, status=404)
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
    form = VaccinationSessionForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def vaccination_session_sheet(request, pk):
    record = get_object_or_404(VaccinationSession, pk=pk)
    return render(request, "pharma/vaccination_session/sheet.html", {"record": record})
