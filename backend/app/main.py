# ============================================================
#            INTERNAL ROUTERS (PHASE 1 / 2 / 3 / DASHBOARD)
# ============================================================

from app.api.internal import (
    stores,             # Phase 1 — stores KPIs / overview / history / comparison
    inventory,          # Phase 1 — stock, movements, alerts, valorization
    notifications,      # Phase 3 — notifications CRUD + alert generation
    reports,            # Phase 3 — reporting (ROI, purchases, price evolution, etc.)
    purchases,          # Phase 2 — purchase orders workflow & suggestions
    dashboard           # Dashboard internal routes (products top5, suppliers top5, etc.)
)

# -----------------------
# Phase 1 – Stores
# -----------------------
app.include_router(
    stores.router,
    prefix="/api/internal/stores",
    tags=["stores"]
)

# -----------------------
# Phase 1 – Inventory
# -----------------------
app.include_router(
    inventory.router,
    prefix="/api/internal/inventory",
    tags=["inventory"]
)

# -----------------------
# Phase 2 – Supplier Orders / Purchases
# -----------------------
app.include_router(
    purchases.router,
    prefix="/api/internal/purchases",
    tags=["purchases"]
)

# -----------------------
# Phase 3 – Notifications
# -----------------------
app.include_router(
    notifications.router,
    prefix="/api/internal/notifications",
    tags=["notifications"]
)

# -----------------------
# Phase 3 – Reports
# -----------------------
app.include_router(
    reports.router,
    prefix="/api/internal/reports",
    tags=["reports"]
)

# -----------------------
# Dashboard Internal Endpoints
# -----------------------
app.include_router(
    dashboard.router,
    prefix="/api/internal/dashboard",
    tags=["dashboard"]
)
