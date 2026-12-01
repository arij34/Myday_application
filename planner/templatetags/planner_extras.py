from django import template

register = template.Library()

MONTHS = (
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
)
DAYS = (
    "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche",
)
CATEGORY_NAMES = {
    "university": "Études",
    "personal": "Personnel",
    "housework": "Maison",
    "health & sport": "Santé et sport",
    "health and sport": "Santé et sport",
    "sport": "Sport",
    "health": "Santé",
}


@register.filter
def french_date(value, style="long"):
    if not value:
        return ""
    day = f"{value.day:02d}"
    month = MONTHS[value.month - 1]
    if style == "day":
        return DAYS[value.weekday()]
    if style == "short":
        return f"{day}/{value.month:02d}"
    if style == "numeric":
        return f"{day}/{value.month:02d}/{value.year}"
    if style == "month":
        return f"{month} {value.year}"
    return f"{DAYS[value.weekday()]} {day} {month} {value.year}"


@register.filter
def french_now(value=""):
    from datetime import date
    return french_date(date.today(), "numeric")


@register.filter
def french_weekdays(value=""):
    return DAYS


@register.filter
def dict_get(mapping, key):
    return mapping.get(key, []) if mapping else []


@register.filter
def category_label(value):
    name = getattr(value, "name", value)
    return CATEGORY_NAMES.get(str(name).strip().lower(), name)


@register.filter
def category_tone(value):
    name = str(getattr(value, "name", value)).strip().lower()
    if name == "university":
        return "lavender"
    if name == "personal":
        return "pink"
    if name in {"sport", "health & sport", "health and sport"}:
        return "sage"
    if name == "health":
        return "beige"
    return "blue"
