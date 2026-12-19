"""Mètriques condicionades a obtenir una ruta vàlida."""


def p_opt_given_valid(p_opt, p_valid):
    """Les rutes òptimes són un subconjunt de les vàlides."""
    return p_opt / p_valid if p_valid > 0 else None


def percentage(value):
    return f"{value:.2%}" if value is not None else "N/D"
