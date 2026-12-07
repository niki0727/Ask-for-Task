# Enquiries and email

The contact page collects a name, reply address, project description and permission to reply. Company, project type, location, date and budget are optional. The form works with a normal browser POST and adds an inline confirmation when JavaScript is available.

The personal Worker accepts same-origin URL-encoded POSTs at `/api/enquiry` and uses its `A4T_CONTACT` service binding to call the existing A4T contact handler. That handler stores the enquiry in the existing A4T D1 database and requests email delivery through the studio’s Resend account. Project type is prefixed with “Nikita Piazenko portfolio” so the team can recognise enquiries and measure them independently. A4T’s existing database retention and submission rate limits apply. The customer’s email is the reply-to address.

Browser retries reuse the same submission key while the form contents are unchanged. A provider failure leaves the customer’s fields intact and shows an error. The studio can inspect A4T’s existing contact records for failed notifications. Check the recipient mailbox when investigating delivery. A provider success alone only confirms acceptance.

Cloudflare forwards incoming mail to `hello@nikitapiazenko.com` to the studio’s verified `admin@askfortask.co.uk` inbox. The alias passed a real delivery test on 7 December 2026 after the initial routing rule propagated. Replies use the studio’s existing mailbox. Sending as the personal-domain alias requires separate outbound configuration.

Run `node --test personal-portfolio/contact-worker.test.mjs` to verify field mapping, native and JavaScript responses, duplicate conversion handling, retry guidance, spam handling, limits and failure behaviour. For a live check, submit an enquiry clearly labelled as a test through the canonical contact page, then confirm the same reference arrived in the studio inbox.
