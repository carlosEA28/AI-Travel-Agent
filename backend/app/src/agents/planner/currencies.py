"""ISO 4217 currencies accepted for travel budgets."""

from typing import Literal

# SIX List One, published 2026-09-17. Keep non-fund entries with numeric minor units.
# https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-one.xml
# fmt: off
type CurrencyCode = Literal[
    "AED", "AFN", "ALL", "AMD", "AOA", "ARS", "AUD", "AWG", "AZN", "BAM",
    "BBD", "BDT", "BHD", "BIF", "BMD", "BND", "BOB", "BRL", "BSD", "BTN",
    "BWP", "BYN", "BZD", "CAD", "CDF", "CHF", "CLP", "CNY", "COP", "CRC",
    "CUP", "CVE", "CZK", "DJF", "DKK", "DOP", "DZD", "EGP", "ERN", "ETB",
    "EUR", "FJD", "FKP", "GBP", "GEL", "GHS", "GIP", "GMD", "GNF", "GTQ",
    "GYD", "HKD", "HNL", "HTG", "HUF", "IDR", "ILS", "INR", "IQD", "IRR",
    "ISK", "JMD", "JOD", "JPY", "KES", "KGS", "KHR", "KMF", "KPW", "KRW",
    "KWD", "KYD", "KZT", "LAK", "LBP", "LKR", "LRD", "LSL", "LYD", "MAD",
    "MDL", "MGA", "MKD", "MMK", "MNT", "MOP", "MRU", "MUR", "MVR", "MWK",
    "MXN", "MYR", "MZN", "NAD", "NGN", "NIO", "NOK", "NPR", "NZD", "OMR",
    "PAB", "PEN", "PGK", "PHP", "PKR", "PLN", "PYG", "QAR", "RON", "RSD",
    "RUB", "RWF", "SAR", "SBD", "SCR", "SDG", "SEK", "SGD", "SHP", "SLE",
    "SOS", "SRD", "SSP", "STN", "SVC", "SYP", "SZL", "THB", "TJS", "TMT",
    "TND", "TOP", "TRY", "TTD", "TWD", "TZS", "UAH", "UGX", "USD", "UYU",
    "UZS", "VED", "VES", "VND", "VUV", "WST", "XAF", "XCD", "XCG", "XOF",
    "XPF", "YER", "ZAR", "ZMW", "ZWG",
]
# fmt: on

_ALIASES = {
    "R$": "BRL",
    "REAL": "BRL",
    "REAIS": "BRL",
    "BRAZILIAN REAL": "BRL",
    "BRAZILIAN REAIS": "BRL",
    "US$": "USD",
    "US DOLLAR": "USD",
    "US DOLLARS": "USD",
    "DÓLAR AMERICANO": "USD",
    "DÓLARES AMERICANOS": "USD",
    "€": "EUR",
    "EURO": "EUR",
    "EUROS": "EUR",
    "£": "GBP",
    "LIBRA ESTERLINA": "GBP",
    "LIBRAS ESTERLINAS": "GBP",
    "POUND STERLING": "GBP",
    "BRITISH POUNDS": "GBP",
    "IENE": "JPY",
    "IENES": "JPY",
    "YEN": "JPY",
    "JAPANESE YEN": "JPY",
}


def normalize_currency(value: object) -> object:
    """Resolve known names and symbols before Pydantic checks the ISO code."""
    if not isinstance(value, str):
        return value
    key = " ".join(value.upper().split())
    if key in {
        "",
        "$",
        "¥",
        "DOLLAR",
        "DOLLARS",
        "DÓLAR",
        "DÓLARES",
        "UNKNOWN",
        "DESCONHECIDA",
    }:
        return None
    return _ALIASES.get(key, key)
