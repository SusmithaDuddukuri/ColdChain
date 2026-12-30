from django.urls import include, path

urlpatterns = [
    path("fleet/", include("apps.fleet.urls")),
    path("warehouse/", include("apps.warehouse.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("shipments/", include("apps.shipments.urls")),
    path("routes/", include("apps.routes.urls")),
    path("monitoring/", include("apps.monitoring.urls")),
    path("maintenance/", include("apps.maintenance.urls")),
    path("compliance/", include("apps.compliance.urls")),
    path("customers/", include("apps.customers.urls")),
    path("suppliers/", include("apps.suppliers.urls")),
    path("workforce/", include("apps.workforce.urls")),
    path("billing/", include("apps.billing.urls")),
    path("pharma/", include("apps.pharma.urls")),
    path("food/", include("apps.food.urls")),
    path("energy/", include("apps.energy.urls")),
    path("security/", include("apps.security.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("documents/", include("apps.documents.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("administration/", include("apps.administration.urls")),
]
