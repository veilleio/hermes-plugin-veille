# Veille for Hermes Agent

Fraud and validity checks for [Hermes Agent](https://hermes-agent.nousresearch.com), through the [Veille](https://www.veille.io) API.

Ask Hermes whether an email, domain, IP address, phone number, VAT number or IBAN can be trusted, and get the facts behind the answer: DNS records, disposable providers, VPN and Tor detection, carrier and line type, the company registered under a VAT number, the bank behind an IBAN, and a risk score.

## Contents

- [Install](#install)
- [How it works](#how-it-works)
- [Tools](#tools)
- [What each check returns](#what-each-check-returns)
- [Choosing between the two email checks](#choosing-between-the-two-email-checks)
- [Example prompts](#example-prompts)
- [Credits and errors](#credits-and-errors)
- [What it does on your machine](#what-it-does-on-your-machine)

## Install

```sh
hermes plugins install veille
```

Hermes asks for `VEILLE_API_KEY` during the install. Create a key in the [Veille dashboard](https://app.veille.io).

Answer yes to `Enable 'veille' now?`, or run `hermes plugins enable veille` later. The tools join the `veille` toolset, which is on by default; turn it on or off in `hermes tools` like any other toolset. They stay hidden from the model until the API key is set.

## How it works

Each tool is one HTTPS call to `https://api.veille.io`, authenticated with your key. Veille combines live lookups (DNS records, the mail server for SMTP checks, the EU VIES database for VAT numbers) with its own data on disposable providers, VPNs, proxies, Tor exit nodes and data centers, and sends back JSON with the verdict and the evidence. Hermes passes that JSON to the model, which can explain the result or decide what to do with a signup, an order or a payment.

```
Hermes  ──tool call──▶  plugin  ──GET /v1/...──▶  api.veille.io
        ◀──JSON──────          ◀──JSON─────────
```

## Tools

| Tool | What it checks | Input | Credits |
|---|---|---|---|
| `veille_check_email` | Syntax, MX, SPF and DMARC records, disposable or temporary provider, role account (contact@, sales@…), alias, public webmail, typo suggestion and a 0-100 risk score. | `email` | 3 |
| `veille_qualify_email` | Everything above, plus an SMTP check that the inbox exists, catch-all detection and a verdict: valid, invalid, risky, disposable or unknown. | `email` | 5 |
| `veille_check_domain` | DNS and mail setup, mail providers, WHOIS dates and registrar, domain age, disposable or relay domain, public webmail. | `domain` | 2 |
| `veille_check_ip` | Location, network owner (ASN), and whether the IP is a VPN, proxy, Tor exit node, data center, mobile network, crawler or known abuser, with a threat score. | `ip` | 2 |
| `veille_check_phone` | Validity, formats (E.164, national, international), country, timezone, carrier, line type (mobile, fixed, VoIP), virtual or disposable number, spam reports and a risk score. Pass the number in international format, for example +33612345678. | `phone` | 1 |
| `veille_check_vat` | Whether a European VAT number is valid in the EU VIES database, and the company name and address registered under it. | `vat_number` | 1 |
| `veille_check_iban` | Whether an IBAN is valid, its country, bank name, BIC, bank and branch codes, and whether it is in the SEPA zone. | `iban` | 1 |
| `veille_exchange_rates` | Today's European Central Bank exchange rates for a base currency (EUR by default), optionally only for some currencies. | none | 1 |
| `veille_usage` | Your plan, credits used, credits left, renewal date and rate limit. | none | free |

## What each check returns

| Check | Main fields |
|---|---|
| Email | `risk_score`, `disposable`, `role_account`, `role_type`, `is_alias`, `public_domain`, `relay_domain`, `did_you_mean`, `has_gravatar`, `dns` (`mx`, `spf`, `dmarc`, `mx_providers`) |
| Email qualification | the email fields, plus `smtp_valid` and `qualification` |
| Domain | `dns`, `whois` (`registrar`, `creation_date`, `expiration_date`), `domain_age_days`, `disposable`, `relay_domain`, `public_domain`, `first_seen`, `last_seen` |
| IP | `location` (city, country, coordinates, timezone), `asn` (owner, type, domain), `is_vpn`, `is_proxy`, `is_tor`, `is_datacenter`, `is_mobile`, `is_crawler`, `is_abuser`, `threat_score` |
| Phone | `is_valid`, `e164_format`, `country_name`, `carrier`, `line_type`, `is_virtual`, `is_disposable`, `is_spam`, `risk_score` |
| VAT | `valid`, `company_name`, `company_address`, `country_code` |
| IBAN | `valid`, `bank_name`, `bic`, `bank_code`, `branch_code`, `country_name`, `in_sepa_zone` |
| Exchange rates | `base`, `date`, `rates` |

## Choosing between the two email checks

- `veille_check_email` (3 credits) works from DNS records and Veille's data, without contacting the mail server. It catches typos, disposable inboxes and role accounts: use it on signup forms and to clean a list.
- `veille_qualify_email` (5 credits) also talks to the mail server to confirm the inbox exists, and tells you when the domain accepts every address (catch-all). Use it before an important send, or when a wrong address costs more than the check.

## Example prompts

- "Is john@mailinator.com a real person's email? Should I accept this signup?"
- "Check these 20 emails before I send the newsletter and tell me which ones to remove."
- "This order came from IP 185.220.101.1 with the phone +33 6 12 34 56 78. Does anything look like fraud?"
- "Validate the VAT number FR40303265045 and give me the company name and address for the invoice."
- "Is FR7630006000011234567890189 a valid IBAN? Which bank is it?"
- "How old is the domain example-shop.net and who is the registrar?"
- "Convert 1,250 EUR to USD and GBP at today's ECB rate."
- "How many Veille credits do I have left?"

## Credits and errors

- Each check uses the credits shown above; `veille_usage` is free. The cost is at the end of each tool's description, so the model knows it before it calls. Plans and prices: [veille.io/pricing](https://www.veille.io/pricing).
- Errors come back to the model as `{"error": "Veille: <message>"}` with the API's own message (invalid key, no credits left, bad input), so it can fix the input instead of stopping.
- Calls time out after 60 seconds.

## What it does on your machine

- **Network:** calls `https://api.veille.io` only, with your `VEILLE_API_KEY`. Calls use credits on your Veille account. The values you check (emails, IPs, phone numbers…) are sent to Veille for the check. A redirect to any other address is refused, so the key never leaves the API host.
- **Credentials:** reads the key only through Hermes's secret scope. It stores nothing.
- **Nothing else:** no files written, no processes started, no telemetry, no self-update. Standard library only, no dependencies.

## Development

```sh
python -m pytest
```

The tests mock the network and run without Hermes installed.

## Contact

- Source: https://github.com/veilleio/hermes-plugin-veille
- Veille: https://www.veille.io
- Issues: https://github.com/veilleio/hermes-plugin-veille/issues

## License

MIT
