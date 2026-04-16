"""Disposable/temporary email domain detection.

Checks if an email domain is a known disposable email provider.
These are throwaway addresses, not real business emails.
"""

# Top 200 disposable email domains (curated from multiple sources)
DISPOSABLE_DOMAINS = frozenset({
    "10minutemail.com", "33mail.com", "guerrillamail.com", "guerrillamail.net",
    "guerrillamail.org", "mailinator.com", "maildrop.cc", "dispostable.com",
    "throwaway.email", "temp-mail.org", "tempmail.com", "tempail.com",
    "fakeinbox.com", "sharklasers.com", "guerrillamailblock.com",
    "grr.la", "guerrillamail.info", "spam4.me", "trashmail.com",
    "trashmail.me", "trashmail.net", "yopmail.com", "yopmail.fr",
    "mailnesia.com", "mailtothis.com", "mailcatch.com", "mailscrap.com",
    "tempr.email", "discard.email", "discardmail.com", "discardmail.de",
    "emailondeck.com", "getnada.com", "mintemail.com", "mohmal.com",
    "tempinbox.com", "burnermail.io", "inboxbear.com", "mailsac.com",
    "receiveee.com", "tempmailo.com", "tmails.net", "emailfake.com",
    "crazymailing.com", "harakirimail.com", "jetable.org", "throwam.com",
    "tmail.ws", "tmpmail.net", "tmpmail.org", "wegwerfmail.de",
    "wegwerfmail.net", "mailnull.com", "spamfree24.org", "trashymail.com",
    "spamgourmet.com", "mytemp.email", "mt2015.com", "thankyou2010.com",
    "trash-mail.at", "trash-mail.com", "trashmail.at", "binkmail.com",
    "bobmail.info", "chammy.info", "devnullmail.com", "dingbone.com",
    "fudgerub.com", "lookugly.com", "mailinater.com", "mailismagic.com",
    "nomail.xl.cx", "nospamfor.us", "nowmymail.com", "ownmail.net",
    "pjjkp.com", "rmqkr.net", "royal.net", "sharklasers.com",
    "slaskpost.se", "slipry.net", "spambox.us", "spamcero.com",
    "superrito.com", "teleworm.us", "trashdevil.com", "trashdevil.de",
    "tittbit.in", "uggsrock.com", "vomoto.com", "whatpaas.com",
    "zippymail.info", "mailforspam.com", "safetymail.info", "filzmail.com",
    "mailexpire.com", "tempsky.com", "tempomail.fr", "nwldx.com",
    "spamcowboy.com", "spamcowboy.net", "spamcowboy.org", "grr.la",
})


def is_disposable_domain(domain: str) -> bool:
    """Check if a domain is a known disposable email provider."""
    return domain.lower().strip() in DISPOSABLE_DOMAINS


def is_disposable_email(email: str) -> bool:
    """Check if an email uses a disposable domain."""
    if "@" not in email:
        return False
    domain = email.split("@")[1].lower().strip()
    return is_disposable_domain(domain)
