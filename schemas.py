"""Tool schemas (what the model reads) and how each tool maps to the API."""

# name: (description, JSON schema of the arguments, API path, {argument: API parameter}, fixed parameters)
TOOLS = {
    'veille_check_email': (
        'Check an email address before accepting it: syntax, MX and SPF/DMARC records, disposable or temporary provider, role account, alias, typo suggestion and a 0-100 risk score. For an SMTP inbox check, use veille_qualify_email. Costs 3 credits per call.',
        {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "Email address to check."
                }
            },
            "required": [
                "email"
            ]
        },
        '/v1/intelligence/email',
        {'email': 'query'},
        {},
    ),
    'veille_qualify_email': (
        'Deep email verification: everything veille_check_email returns, plus an SMTP check that the inbox exists, catch-all detection and a verdict (valid, invalid, risky, disposable or unknown). Use it before sending to a list or accepting a high-value signup. Costs 5 credits per call.',
        {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "Email address to qualify."
                }
            },
            "required": [
                "email"
            ]
        },
        '/v1/intelligence/emailq',
        {'email': 'query'},
        {},
    ),
    'veille_check_domain': (
        'Check a domain: MX records and mail provider, disposable or temporary domain, age and risk signals. Costs 2 credits per call.',
        {
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "Domain name, for example example.com."
                }
            },
            "required": [
                "domain"
            ]
        },
        '/v1/intelligence/domain',
        {'domain': 'query'},
        {},
    ),
    'veille_check_ip': (
        'Check an IP address: country, network owner, and whether it is a VPN, proxy, Tor exit node or data center. Costs 2 credits per call.',
        {
            "type": "object",
            "properties": {
                "ip": {
                    "type": "string",
                    "description": "IPv4 or IPv6 address."
                }
            },
            "required": [
                "ip"
            ]
        },
        '/v1/intelligence/ip',
        {'ip': 'query'},
        {},
    ),
    'veille_check_phone': (
        'Check a phone number: validity, country, line type and carrier. Costs 1 credit per call.',
        {
            "type": "object",
            "properties": {
                "phone": {
                    "type": "string",
                    "description": "Phone number in international format, for example +33612345678."
                }
            },
            "required": [
                "phone"
            ]
        },
        '/v1/intelligence/phone',
        {'phone': 'query'},
        {},
    ),
    'veille_check_vat': (
        'Validate a European VAT number and return the registered company name and address. Costs 1 credit per call.',
        {
            "type": "object",
            "properties": {
                "vat_number": {
                    "type": "string",
                    "description": "VAT number with its country prefix, for example FR40303265045."
                }
            },
            "required": [
                "vat_number"
            ]
        },
        '/v1/vat',
        {'vat_number': 'query'},
        {},
    ),
    'veille_check_iban': (
        'Validate an IBAN and return its country and bank details. Costs 1 credit per call.',
        {
            "type": "object",
            "properties": {
                "iban": {
                    "type": "string",
                    "description": "IBAN, with or without spaces."
                }
            },
            "required": [
                "iban"
            ]
        },
        '/v1/vat/iban',
        {'iban': 'query'},
        {},
    ),
    'veille_exchange_rates': (
        'Current exchange rates from the European Central Bank, updated daily, for any base currency. Optionally only for some target currencies. Costs 1 credit per call.',
        {
            "type": "object",
            "properties": {
                "base": {
                    "type": "string",
                    "description": "Base currency, ISO 4217 code such as EUR, USD or GBP. Default: EUR."
                },
                "symbols": {
                    "type": "string",
                    "description": "Comma-separated target currencies, for example USD,GBP,JPY. All supported currencies when omitted."
                }
            },
            "required": []
        },
        '/v1/vat/rates',
        {'base': 'base', 'symbols': 'symbols'},
        {},
    ),
    'veille_usage': (
        'Your Veille account: plan, credits used, credits left, renewal date and rate limit. Free.',
        {
            "type": "object",
            "properties": {},
            "required": []
        },
        '/v1/usage',
        {},
        {},
    ),
}
