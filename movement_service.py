"""Small Supabase operations for movement folios."""


def folio_exists(supabase, folio: str) -> bool:
    result = supabase.table("movimientos").select("Folio").eq("Folio", folio).limit(1).execute()
    return bool(result.data)


def create_movement(supabase, data: dict) -> None:
    supabase.table("movimientos").insert(data).execute()


def update_movement(supabase, folio: str, data: dict) -> None:
    supabase.table("movimientos").update(data).eq("Folio", folio).execute()


def soft_delete_movement(supabase, folio: str) -> None:
    update_movement(supabase, folio, {"Activo": 0})
