# React + Vite

## Flipkart deals

Open `/deals` to browse Flipkart electronic device and electrical appliance
deals with explicit displayed discounts. Accessory and unrelated product listings
are excluded. The 10% through 60% filters show products at or above the selected
discount. Listings without an explicit percentage-off label are excluded rather
than assigned a calculated discount. Prices and availability can change; verify
current details on Flipkart.

## Admin monitoring

Open `/admin` to view the read-only system health dashboard. It polls the backend health
endpoint and `/admin/overview` every 30 seconds. The overview includes MongoDB collection
counts, 24-hour event totals, and the latest recorded events; search query text is not
included in the activity feed.

The admin page has no authentication, matching the current application. Keep it on a
trusted network and add access control before exposing it publicly. The backend API must
be running and configured with `DATABASE_URL` for database metrics to be available.

## Product URL analyzer

The home page accepts public HTTPS product pages from Amazon India, Flipkart, and
Meesho. The backend extracts JSON-LD Product/Offer details when available, with a
page-metadata fallback. Retailers may block automated requests or omit metadata, so
analysis can be incomplete; verify price, ratings, and availability on the retailer
page. The analyzer does not bypass sign-in, bot checks, or other access controls.

## Conversational shopping

Describe a product request naturally in the home-page search, including approximate
budgets, common product specifications, and a minimum star rating. The backend
normalizes common misspellings in recognized shopping terms, understands shorthand
budgets such as `30k`, and searches Flipkart live for every supported request rather
than using stored catalog listings as search results. Budget, requested brand, and
appliance type are applied to the fetched listings. Minimum rating filters use the
rating and review count shown on Flipkart when available. Review text is not fetched
as part of a live search. Search categories include smartphones, laptops, headphones,
TVs, cameras, and home appliances; brand searches include Nothing, iQOO, Xiaomi,
Lenovo, Dell, and other major brands. Flipkart may return no listings or reject
automated requests; in that case, the backend reports an upstream fetch error instead
of silently substituting catalog results. Confirm price, ratings, and availability on
the linked retailer page before purchase.

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
