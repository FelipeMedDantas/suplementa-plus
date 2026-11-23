# Design

## Context

See [proposal.md](./proposal.md) for motivation and [specs/admin-panel/spec.md](./specs/admin-panel/spec.md) and [specs/user-auth/spec.md](./specs/user-auth/spec.md) for observable behavior.

The application currently centralizes catalog and authentication data in `ProductState` and `AuthState`; customer orders are loaded separately for `/conta`. The storefront is composed in `projeto_suplementos/projeto_suplementos.py`, and Xano requests use the persisted bearer token. This change uses the supplied admin endpoint and payload contracts without changing customer checkout or order-history behavior.

## Goals / Non-Goals

**Goals:**
- Keep administrative requests and UI state isolated from customer shopping flows.
- Apply the same role check before rendering `/admin` and before executing each administrative operation; retain Xano authorization as the server-side enforcement boundary.
- Normalize form values into the exact types and JSON structures accepted by Xano, and reflect mutations only after successful responses.
- Reuse catalog, authentication, and order data where practical without changing their public behavior for customers.

**Non-Goals:**
- Add or change Xano endpoints, payment behavior, order creation, or customer order history.
- Add bulk operations, inventory reservations, audit logs, or new dependencies.
- Treat client-side role state as a substitute for Xano authorization.

## Decisions

### Separate administrative state and operations

Keep admin filters, editor fields, modal/confirmation state, loading indicators, errors, and loaded administrative collections in a dedicated admin state. The state should share the authenticated session token and use the exact endpoints from the admin-panel spec; ordinary catalog/cart state remains the source for public storefront behavior.

**Alternative considered:** put all admin logic in `ProductState` or `AuthState`. This would couple unrelated state responsibilities and risk leaking admin-only fields and operations into public flows.

### Enforce role checks at both route and operation boundaries

Use the Xano role value `admin` to decide whether `/admin` content is available and whether the account menu includes “Painel Admin”. Every admin state handler must also reject calls unless the current session is authenticated and has role `admin`. Send the bearer token with protected admin requests and surface Xano authorization failures; the backend remains authoritative even if browser state is manipulated.

**Alternative considered:** hide the route or menu link only. A UI-only check does not prevent direct event invocation and is not an authorization boundary.

### Normalize Xano form payloads centrally

Convert numeric product fields to numeric values and preserve the contract's field names, including uppercase `Nome`. Keep `objetivo_tag`, `alertas_restricao` and `imagens_extras` as lists; keep `variacoes` as structured objects containing `sabor`, `tamanho`, `preco` and `estoque`. The UI uses repeatable structured editors instead of requiring administrators to type serialized JSON. Create and update send the same complete product contract to their respective endpoints.

**Alternative considered:** send raw text-area content as JSON. This shifts serialization errors to administrators and makes malformed payloads likely.

### Confirm destructive actions and apply mutations after success

Stage product/category deletion in a confirmation dialog and send DELETE only after explicit confirmation. For create, edit, feature toggles and order status changes, retain the last confirmed state until Xano succeeds; on failure, keep the previous values and display the service error. Refresh or update the relevant collection after success.

**Alternative considered:** optimistic updates that immediately mutate the list. Reverting partial or rejected changes makes the UI misleading and error recovery more complex.

### Load admin collections independently and derive metrics

Load products from `GET /produto` using the same direct-list parsing as the storefront, categories from `GET /categoria`, and administrative orders from the authenticated `GET /admin/pedidos`. Keep each request in its own error boundary so one failed endpoint does not prevent the others from loading; preserve the previous collection when its refresh fails and report the failure. Refresh the product list after product creation, editing, and deletion.

Calculate total products from the complete product list, low/zero stock as products with `estoque <= 5`, total orders from the complete order list, and revenue as the sum of `total` for every order except status `Cancelado`. Parse financial values defensively so malformed records produce an explicit data/metric error rather than an invented amount.

**Alternative considered:** use order status to infer revenue from paid states only. The requested rule is to sum all non-canceled orders, so status-based filtering would disagree with the agreed metric.

### Render order items defensively

Present the `itens_json` contents without assuming whether the Xano client supplies an already-decoded list or a JSON-serialized value. Normalize supported payloads for display while preserving the original values and handling malformed data as a visible row-level issue.

**Alternative considered:** treat the field as only one serialization format. That would make the admin order list fragile to Xano/client decoding differences.

### Keep admin collection cards visually consistent

Product cards show the primary image in a fixed-size light thumbnail, with a quiet fallback when the image URL is absent. Product, category, and order collections use consistent gaps and internal card padding; edit actions use a neutral dark style and delete actions use a subtle red style.

## Risks / Trade-offs

- [Browser-held role information can be stale or tampered with] → Guard route rendering and every state operation, send the bearer token, and rely on Xano to enforce admin permissions.
- [Product/category deletion may fail because records are referenced] → Keep the record visible and show the Xano error; never remove it optimistically.
- [A status update may be rejected or race with another administrator] → Keep the last confirmed status and report the failure so the administrator can reload or retry.
- [Some Xano records may contain malformed numeric or JSON fields] → Validate/normalize at the boundary, display an explicit error, and avoid success-shaped defaults.
- [Revenue is an operational estimate over non-canceled orders, not settled accounting] → Label the metric clearly and calculate it exactly according to the agreed status rule.

## Migration Plan

No database migration or Xano endpoint change is required. Deploy the application with the new role handling and admin route after Xano users expose `role` as `admin` or `user` and the admin endpoints enforce permissions. If rollback is needed, remove the admin route and menu entry and restore the previous role mapping without changing existing product, category, or order records.
