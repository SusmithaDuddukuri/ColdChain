from django.contrib import admin

from . import models


@admin.register(models.Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.SupplierContract)
class SupplierContractAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.PurchaseRequest)
class PurchaseRequestAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.SupplierQuotation)
class SupplierQuotationAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.SupplierAudit)
class SupplierAuditAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.DryIceOrder)
class DryIceOrderAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.CoolantStock)
class CoolantStockAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.PackagingOrder)
class PackagingOrderAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.VendorInvoice)
class VendorInvoiceAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.SupplierScorecard)
class SupplierScorecardAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]


@admin.register(models.SupplierIssue)
class SupplierIssueAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["code", "name"]

