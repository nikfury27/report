from datetime import timedelta


def format_duration(delta: timedelta | None) -> str | None:
    if delta is None:
        return None

    total_seconds = int(delta.total_seconds())
    if total_seconds < 0:
        return None

    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)

    parts = []
    if days:
        parts.append(f"{days} Day{'s' if days != 1 else ''}")
    if hours:
        parts.append(f"{hours} Hour{'s' if hours != 1 else ''}")
    if minutes or not parts:
        parts.append(f"{minutes} Minute{'s' if minutes != 1 else ''}")
    return " ".join(parts)
