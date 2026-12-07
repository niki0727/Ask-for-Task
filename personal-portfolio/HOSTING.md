# Portfolio hosting

The portfolio runs on the Cloudflare Worker `nikita-piazenko-portfolio` with Workers Static Assets. The canonical host is `nikitapiazenko.com`. Wrangler manages its apex and www custom domains and their Cloudflare-issued certificates. The Worker redirects www and plain HTTP to the corresponding HTTPS apex path, preserving the query string. The public workers.dev URL and version previews are disabled.

The deployment uses the parent repository’s pinned Wrangler. Build the site first, then run these commands from the repository root. They explicitly select the personal portfolio configuration.

```sh
node_modules/.bin/wrangler deploy --dry-run --config personal-portfolio/wrangler.jsonc
node_modules/.bin/wrangler deploy --config personal-portfolio/wrangler.jsonc
node_modules/.bin/wrangler deployments list --config personal-portfolio/wrangler.jsonc
```

Check the published homepage, a gallery, the contact page and the www redirect after every release. To revert an update, find the previous version ID in the deployment list, inspect it and roll back using the same configuration. A rollback restores the Worker and its versioned assets. Manage DNS, Email Routing and A4T migration redirects separately.

```sh
node_modules/.bin/wrangler rollback VERSION_ID --config personal-portfolio/wrangler.jsonc
```

## Enquiries and email

The portfolio Worker uses a private service binding to the existing `askfortask` Worker for form delivery. The personal Worker holds no mail provider credentials. Domain email is a separate incoming forwarding route. Manage it under Cloudflare Email Routing for the personal domain. The `hello` rule forwards to the account’s existing verified studio administration inbox. A test from a separate Gmail account reached that Outlook inbox on 7 December 2026 after the rule propagated. Reply from the existing sending mailbox. Sending as the new address would require configuring an outbound provider.

The pre-launch zone had no Workers routes or custom domains. Authoritative DNS answered with no A, AAAA or CNAME for the apex or www, and no existing MX, apex TXT, DMARC, or Cloudflare routing-selector DKIM record. The Wrangler OAuth grant could read the zone and routing resources. It did not grant access to the full DNS-record export or zone-level SSL settings. New Email Routing added three Cloudflare MX hosts, one SPF record and a DKIM TXT record. To retire forwarding, disable the specific alias first; before disabling zone email routing, review all current mail rules for later dependants.

## Measuring enquiries

The Worker records page views on successfully served HTML, Instagram redirects and confirmed enquiry responses. Daily totals live in the dedicated `nikita_portfolio_daily_metrics` table in the existing Cloudflare D1 database. Each row represents a day, event, public path, referral category and device category. The personal Worker updates its counters after returning the response and prunes data older than 90 days daily. HTTP redirects, image requests and form validation failures do not count as page views. Page views count requests and may include crawlers. Unique people are not measured. Tracking skips Do Not Track and Global Privacy Control requests. Request queries, email addresses, submitted text, raw referrers, IPs and user agents are excluded from this dataset.

To read daily activity, run the following query in the D1 dashboard for `askfortask_messages`:

```sql
SELECT day, event, SUM(total) AS count
FROM nikita_portfolio_daily_metrics
WHERE day >= date('now', '-30 days')
GROUP BY day, event
ORDER BY day DESC;
```

The versioned schema is `personal-portfolio/sql/metrics.sql`. On recovery, create that table with its idempotent schema before deploying the Worker. Analytics recovery is independent of commercial enquiry data. The personal Worker references the dedicated table exclusively.
