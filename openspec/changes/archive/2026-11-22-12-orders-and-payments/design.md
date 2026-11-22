# Design

## Context

`CheckoutState` owns the authenticated cart, delivery address, CPF and payment method. It calculates subtotal, Pix discount and final total. The account page loads saved addresses and order history. See [proposal.md](./proposal.md) and the [orders](./specs/orders/spec.md) and [checkout](./specs/checkout/spec.md) deltas.

## Goals / Non-Goals

**Goals:**
- Persist an order before requesting payment and preserve checkout data when either request fails.
- Use the Xano payment endpoint as the boundary to Asaas; do not expose provider credentials in the application.
- Present Pix instructions when returned and support an invoice URL fallback and later payment from order history.

**Non-Goals:**
- Implement payment settlement/webhooks or store card details.
- Add a local order database or new dependencies.

## Decisions

- Create the authenticated order with `POST /pedidos` and require HTTP 200 with an integer `id` before requesting a charge. The Bearer token identifies the account; do not duplicate `user_id` in the order body.
- Normalize CPF to digits and require exactly 11 digits before making either request. Send the CPF only to `POST /pedidos/cobrar`, together with the returned `pedido_id` and the same Bearer token.
- Keep the order ID in checkout state after order creation. If charge creation fails while the checkout state remains active, a retry requests a charge for the same order rather than creating another order.
- Accept `pix_qr_code`, `pix_payload` and `invoice_url` from the Xano response. Treat a non-data-URI QR value as Base64 PNG; show Pix instructions when a QR is present, otherwise provide the invoice link. Only clear the cart and open the payment modal when usable Pix or invoice data is returned.
- Normalize missing/null invoice URLs to an empty string in the history. Enable “Pagar fatura” only when an invoice URL exists and the order status is pending; open the link in a new tab.
- Preserve the existing payload for order creation: formatted delivery address, structured cart items, subtotal, Pix discount, displayed total including shipping, and selected payment method. Do not start a charge until the order is persisted.
- Use the existing HTTP client with timeouts and surface API/network/response-validation errors to the customer without presenting a failed request as success.

## Risks / Trade-offs

- [The charge endpoint may return malformed or incomplete payment data] → Validate response fields and keep the cart until a QR Code or invoice link is usable.
- [A charge may be created even if the response is lost] → Retain the order ID for retries during the current checkout session; durable idempotency requires Xano support and is not introduced here.
- [CPF is sensitive personal information] → Send it only over the authenticated Xano request required to create the charge; do not log it or persist it in local application state beyond the checkout flow.
- [Xano may vary pending-status spelling] → Recognize the known pending values when deciding whether to show the invoice action.
- [The payment provider can change response formats] → Keep the browser dependent on the Xano response contract, not on direct Asaas credentials or provider calls.

## Migration Plan

Ensure Xano exposes authenticated `POST /pedidos/cobrar`, accepts `pedido_id` and digit-only CPF, and returns the documented Pix and/or invoice fields before deploying the client flow. No local database migration or dependency is required. Rollback can remove the charge request and payment modal while retaining persisted order history.
