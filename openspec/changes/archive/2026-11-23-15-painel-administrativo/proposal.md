# Proposal

## Why

Administrators currently lack a protected interface to manage the catalog and orders through the published Xano contracts. This change adds a role-gated `/admin` panel while aligning authentication and account navigation with the Xano `admin`/`user` roles.

## What Changes

- Add a protected `/admin` route that is available only to an authenticated user whose Xano `role` is `admin`; redirect other users to the storefront and expose “Painel Admin” only in the authenticated account menu for admins.
- Add dashboard metrics for product count, products with stock zero or at most five units, total orders, and the sum of order totals excluding canceled orders.
- Add product search/filtering, a featured toggle, and create/edit/delete workflows using the published product fields and `/produto` endpoints, including dynamic editors for JSON/list fields and delete confirmation.
- Add category listing and create/edit/delete workflows using `/categoria`.
- Add order listing with customer, item, amount, payment, status filtering, and direct status changes using `GET /admin/pedidos` and `PATCH /pedidos/{pedidos_id}`.
- Update authentication requirements to recognize `admin` and `user` roles from login and `/auth/me`, and create new ordinary accounts as `user`.
- Add unit tests for role-based access, product/category request payloads, and order status changes.

## Capabilities

### New Capabilities
- `admin-panel`: Protected administration of catalog products, categories, orders, and dashboard metrics using existing Xano endpoints.

### Modified Capabilities
- `user-auth`: Align roles with Xano `admin`/`user`, create ordinary accounts as `user`, and show the admin panel link only to administrators.

## Impact

- `state.py`: role normalization/session validation and admin state for metrics, product/category CRUD, and order status management.
- `projeto_suplementos/projeto_suplementos.py`: conditional account-menu entry, protected `/admin` route, tabbed administration UI, forms, and delete confirmation.
- `tests/test_admin_state.py`: endpoint payload, authorization, and order status coverage.
- Xano: reuse the supplied `GET/POST/PATCH/DELETE /produto`, `GET/POST/PATCH/DELETE /categoria`, authenticated `GET /admin/pedidos`, and `PATCH /pedidos/{pedidos_id}` contracts; no endpoint changes or new dependencies.
