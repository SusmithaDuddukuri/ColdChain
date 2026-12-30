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
from ..filters.guard_post import filtered_queryset
from ..forms.guard_post import GuardPostForm
from ..models import GuardPost

PAGE_SIZE = 10


@require_GET
def guard_post_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": GuardPost.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "security/guard_post/list.html", context)


@require_http_methods(["GET", "POST"])
def guard_post_create(request):
    if request.method == "POST":
        form = GuardPostForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Guard Post {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GuardPostForm(initial=request.GET.dict())
    return render(request, "security/guard_post/form.html", {"form": form, "record": None})


@require_GET
def guard_post_detail(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Access Cards",
                "count": record.access_card_items.count(),
                "list_url": "security:access_card_list",
                "create_url": "security:access_card_create",
            },
            {
                "title": "Gate Entries",
                "count": record.gate_entry_items.count(),
                "list_url": "security:gate_entry_list",
                "create_url": "security:gate_entry_create",
            },
            {
                "title": "Camera Units",
                "count": record.camera_unit_items.count(),
                "list_url": "security:camera_unit_list",
                "create_url": "security:camera_unit_create",
            },
            {
                "title": "Tamper Seals",
                "count": record.tamper_seal_items.count(),
                "list_url": "security:tamper_seal_list",
                "create_url": "security:tamper_seal_create",
            },
            {
                "title": "Security Incidents",
                "count": record.security_incident_items.count(),
                "list_url": "security:security_incident_list",
                "create_url": "security:security_incident_create",
            },
            {
                "title": "Visitor Passes",
                "count": record.visitor_pass_items.count(),
                "list_url": "security:visitor_pass_list",
                "create_url": "security:visitor_pass_create",
            },
            {
                "title": "Key Registers",
                "count": record.key_register_items.count(),
                "list_url": "security:key_register_list",
                "create_url": "security:key_register_create",
            },
            {
                "title": "Fire Extinguishers",
                "count": record.fire_extinguisher_items.count(),
                "list_url": "security:fire_extinguisher_list",
                "create_url": "security:fire_extinguisher_create",
            },
            {
                "title": "Fire Drills",
                "count": record.fire_drill_items.count(),
                "list_url": "security:fire_drill_list",
                "create_url": "security:fire_drill_create",
            },
            {
                "title": "Patrol Rounds",
                "count": record.patrol_round_items.count(),
                "list_url": "security:patrol_round_list",
                "create_url": "security:patrol_round_create",
            },
            {
                "title": "Emergency Contacts",
                "count": record.emergency_contact_items.count(),
                "list_url": "security:emergency_contact_list",
                "create_url": "security:emergency_contact_create",
            },
        ],
    }
    return render(request, "security/guard_post/detail.html", context)


@require_http_methods(["GET", "POST"])
def guard_post_update(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = GuardPostForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Guard Post {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GuardPostForm(instance=record)
    original = GuardPost.objects.get(pk=pk)
    return render(request, "security/guard_post/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def guard_post_delete(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Guard Post {code} was deleted.")
        return redirect("security:guard_post_list")
    return render(request, "security/guard_post/delete.html", {"record": record})


@require_POST
def guard_post_advance(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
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
def guard_post_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="guard_post.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Guard count",
        "Shift hours",
        "Armed",
        "Camera count",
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
            record.guard_count,
            record.shift_hours,
            record.armed,
            record.camera_count,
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
def guard_post_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def guard_post_print(request):
    return render(request, "security/guard_post/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def guard_post_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in GuardPost.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    guard_count_stats = queryset.aggregate(
        filled=Count("guard_count"),
        total=Sum("guard_count"),
        average=Avg("guard_count"),
        lowest=Min("guard_count"),
        highest=Max("guard_count"),
    )
    shift_hours_stats = queryset.aggregate(
        filled=Count("shift_hours"),
        total=Sum("shift_hours"),
        average=Avg("shift_hours"),
        lowest=Min("shift_hours"),
        highest=Max("shift_hours"),
    )
    armed_yes = queryset.filter(armed=True).count()
    armed_percent = round(armed_yes * 100 / total) if total else 0
    camera_count_stats = queryset.aggregate(
        filled=Count("camera_count"),
        total=Sum("camera_count"),
        average=Avg("camera_count"),
        lowest=Min("camera_count"),
        highest=Max("camera_count"),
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
        "guard_count_stats": guard_count_stats,
        "shift_hours_stats": shift_hours_stats,
        "armed_yes": armed_yes,
        "armed_percent": armed_percent,
        "camera_count_stats": camera_count_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "security/guard_post/report.html", context)



@require_POST
def guard_post_clone(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while GuardPost.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "OPERATIONAL"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("security:guard_post_update", record.pk)


@require_POST
def guard_post_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = GuardPost.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("security:guard_post_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("security:guard_post_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("security:guard_post_bulk"),
            "list_url": reverse("security:guard_post_list"),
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
    return redirect("security:guard_post_list")



@require_http_methods(["GET", "POST"])
def guard_post_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(GuardPost, clean_cell(row.get("Status"))),
                "guard_count": clean_cell(row.get("Guard count")),
                "shift_hours": clean_cell(row.get("Shift hours")),
                "armed": clean_cell(row.get("Armed")),
                "camera_count": clean_cell(row.get("Camera count")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = GuardPostForm(data)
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
            return redirect("security:guard_post_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import guard posts",
        "errors": errors[:30],
        "list_url": reverse("security:guard_post_list"),
        "sample_url": reverse("security:guard_post_export"),
        "theme": "security",
    })



@require_GET
def guard_post_history(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("security:guard_post_list"),
        "theme": "security",
    })


@require_GET
def guard_post_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(GuardPost.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("security:guard_post_list")
    return render(request, "security/guard_post/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def guard_post_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in GuardPost.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "security/guard_post/board.html", {"columns": columns})


@require_http_methods(["POST"])
def guard_post_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = GuardPostForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def guard_post_api_record(request, pk):
    record = GuardPost.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such guard post."}, status=404)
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
    form = GuardPostForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def guard_post_sheet(request, pk):
    record = get_object_or_404(GuardPost, pk=pk)
    return render(request, "security/guard_post/sheet.html", {"record": record})
