# Design

## Context

The current public storefront is implemented in `projeto_suplementos/projeto_suplementos.py`; its header and catalog shelves are embedded in `index()`, and the product card directly uses `ProductState.adicionar_produto_catalogo`. `ProductState.carregar_dados` loads products from `/produto` and categories from `/categoria` in Xano. `ProductState` owns the cart data, and `AuthState` inherits it; there is no separate `CartState` class. See [proposal.md](./proposal.md) and the [catalog](./specs/catalog/spec.md) delta.

## Goals / Non-Goals

**Goals:**
- Keep the existing Xano product/category contracts and cart/auth state hierarchy intact.
- Derive the Home shelves and catalog listing from the same loaded product source.
- Share product presentation and storefront navigation between `/` and `/produtos`.
- Keep search/filter/sort state isolated from checkout, recommendation, account, and cart behavior.
- Keep monetary calculations precise and consistent with the checkout's existing 5% Pix discount.

**Non-Goals:**
- Implement a product detail experience or new product API; `/produto/[id]` is reserved for Change 14.
- Add payment methods, cart persistence, authentication behavior, or a duplicate cart state.
- Redesign private account/checkout flows beyond preserving their current state compatibility.

## Decisions

- Add catalog-specific search, category, price-bound, sort, and mobile-menu state to the existing state tree, without replacing `ProductState.categoria_selecionada`, recommendation state, cart fields, or `AuthState`.
- Preserve `/produto` and `/categoria` as the sole catalog data sources. Use the existing load/error state and derive filtered/sorted products from a copy, keeping the Xano list and its featured order unchanged.
- Resolve product categories using the existing `categoria_id` and category-name compatibility patterns. Search normalized product name and description. Price limits are optional; when present they must parse as nonnegative decimal amounts and minimum cannot exceed maximum. Invalid ranges receive validation feedback and are not applied.
- Use the existing product base price as the reference price and calculate Pix display price with the same 5% subtotal discount used in checkout. Format both values with the established Brazilian currency helper.
- Extract reusable storefront header, footer, and `product_card` components. Keep the existing cart-add event as the only addition path so variation defaults, stock checks, merge behavior, and toast feedback remain consistent. Link product image/name to `/produto/{id}`; Change 14 supplies that route.
- Use a dark storefront theme consistent with the current `#090909`/`#101010` surfaces and amber accents. Apply shared spacing, borders, hover treatment, and responsive breakpoints on the public Home and catalog routes; avoid broad restyling of private pages.
- Keep Home shelves based on the loaded catalog: preserve Xano ordering for Destaques and select category shelves from the category list. Reuse the same card and add-to-cart behavior as `/produtos`.
- Reuse the same catalog filters and result projection on `/produtos`; keep the search input bound to state for immediate filtering, dynamic category options from Xano, price min/max fields, four sort modes, result count, and a single reset action.
- Render loading, error, empty, and populated catalog states distinctly. Loading indicators are driven by the existing product-loading lifecycle; empty results offer a filter reset without hiding catalog service errors.
- Keep Pix, Boleto, and Cartão as the requested institutional footer labels. Their actual availability/processing remains governed by existing payment endpoints and configuration.
- Add focused state tests with mocked Xano responses for loading, text/category/price filtering, price ordering, and resetting filters; keep the existing checkout/auth suite as regression coverage.
- Remove the separate benefits strip above the shared header and give the header a larger vertical rhythm and wider responsive horizontal gutters on both public routes.
- Replace the static benefit icon row below the Home hero with a text-only marquee. Repeat the same message sequence in adjacent tracks and animate by one full sequence width so the loop has no blank interval; use the existing amber accent as the background and white, readable type. Keep the existing thin-strip height.
- Render Home category links as compact square cards with centered, wrapping labels. On selection, set the shared catalog category before navigating to `/produtos`; do not reset this selection during catalog data loading. The existing catalog filter interprets the same category id.
- Extend the catalog state test to cover the Home category selection event, navigation result, and filtered projection. Add a focused responsive/browser check for the shared header, marquee, and category cards.
- Keep a single account action in the shared header. Authenticated users see the profile name sourced from `AuthState.nome`, with “Minha conta” linking to `/conta` and “Sair da conta” invoking logout; unauthenticated users see “Fazer login” and open the existing auth modal.
- Preserve the assistant button's placement and box sizing while changing only its contrast treatment to an amber fill, dark legible label, and subtle hover.
- Present Home categories as one non-wrapping horizontal scroller with compact square cards, a hidden scrollbar, smooth native scrolling, and lateral controls that move the category strip in either direction.
- Remove narrow maximum-width constraints from public Home/catalog page content and shared header/footer containers. Let these surfaces occupy the viewport width and use responsive internal horizontal padding instead of centered fixed-width shells.
- Add focused coverage for account action labels/links and horizontal-category scroll controls, then run the full test suite and `reflex compile --dry`.
- Rework `/produtos` with a responsive two-column desktop layout: a fixed-width dark filter card on the left and search, count/sort controls, and the existing shared product-card grid on the right; stack the filter card above the results on mobile.
- Keep category, text search, sort, and price bounds in `ProductState`. The filter card's “Limpar tudo” uses the existing reset event. Price min/max inputs and a two-thumb `rx.slider` share the same range state, with a bounded slider domain derived from catalog prices and live updates via the slider's `on_change` event.
- Preserve existing validation for invalid/negative price ranges, result projection, loading/error/empty states, and existing product-card behavior. Add explicit state tests for slider-to-input synchronization, input-to-slider synchronization, applying the visible filter controls, and complete reset.
- Keep the catalog result flex item shrinkable with `min_width="0"` and `width="100%"`, constrain the sort controls responsively, and hide horizontal overflow at the catalog root.
- Use consistent responsive side gutters (at least 24px, scaling toward 3vw) for the shared header and catalog content. Give the filter card at least 24px internal padding and additional breathing room for its reset action.
- Render the catalog search icon and input inside one outer bordered surface; remove the inner input background, border, outline, and shadow including focus styling.
- In the filter/results flex row, use `box_sizing="border_box"` and full width on the row, a non-shrinking responsive 290px sidebar on wide viewports, and no `width="100%"` on the results flex child; the results child uses `flex="1"`, `min_width="0"`, and `max_width="100%"`.
- Keep the result count and sort selector in a full-width wrapping row with a gap. Bound the selector to 180px maximum and let paired price inputs flex equally with `min_width="0"` inside the padded filter card.
- Apply `["16px", "24px", "48px"]` horizontal padding to the catalog content box with border-box sizing, so its padding is included in its viewport width.

## Risks / Trade-offs

- [Product/category fields may have inconsistent capitalization or category references] → Reuse existing normalization helpers and cover representative Xano payloads in tests.
- [A backend product may have invalid or missing price data] → Do not crash the full listing; surface a controlled invalid-price state for that card and exclude it from numeric filtering/sorting.
- [The product detail route will not exist until Change 14] → Keep links on the agreed `/produto/{id}` contract and document that the route is a planned integration point.
- [A CSS marquee may show a blank seam or create excessive motion] → Use duplicated identical text tracks with a seamless fixed-distance animation, preserve the narrow strip, and honor reduced-motion preferences by stopping the animation without hiding the text.
- [A synchronous catalog fetch can limit spinner visibility during a slow request] → Preserve existing request behavior in this change and ensure loading state is visible during initial catalog state; any network-layer redesign requires separate scope.
- [Footer payment labels may not all be enabled by current payment configuration] → Treat them as institutional method labels only; do not claim a method is selectable at checkout unless its backend flow is active.

## Migration Plan

No Xano schema, endpoint, or dependency changes are required. Deploy the Home and catalog UI with the existing catalog endpoints; rollback consists of restoring the existing Home route and removing `/produtos` and its catalog filters. Product detail links become fully navigable when Change 14 adds `/produto/[id]`.
