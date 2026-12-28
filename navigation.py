"""Navigation policy shared by the Streamlit UI and its unit tests."""

OPERATIONS_PAGE = "Operaciones"
MOVEMENT_PAGES = frozenset({OPERATIONS_PAGE, "Calendario"})


def navigation_pages(is_admin: bool) -> list[str]:
    pages = [
        OPERATIONS_PAGE,
        "Calendario",
        "Dashboard",
        "Planeación",
        "Torre CEDIS",
        "ETL",
        "MDM",
        "Mi Perfil",
    ]
    if is_admin:
        pages.append("Panel Admin")
    return pages


def page_needs_movements(page: str) -> bool:
    return page in MOVEMENT_PAGES
