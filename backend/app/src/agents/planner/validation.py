"""Reconcile a parsed plan with the original request before returning it."""

import re
from typing import NamedTuple

from src.agents.planner.dependencies import resolve_plan_dependencies
from src.agents.planner.schemas import (
    PlannerResponse,
    PlannerTask,
    PlannerTurn,
    TaskTypes,
    TravelPreferences,
)


def _reconcile_dates(
    previous: TravelPreferences, changes: TravelPreferences, merged: TravelPreferences
) -> None:
    """Update dependent dates on the new plan, preserving explicit conflicts."""
    if changes.duration_days is not None:
        if (
            changes.duration_days != previous.duration_days
            and changes.return_date is None
            and merged.departure_date
        ):
            merged.return_date = None
        return

    # A newly supplied date may complete a partial trip with a known duration.
    # Recompute only when correcting a previously complete date range.
    if (
        merged.duration_days
        and previous.departure_date
        and previous.return_date
        and merged.departure_date
        and merged.return_date
        and (previous.departure_date, previous.return_date)
        != (merged.departure_date, merged.return_date)
    ):
        days = (merged.return_date - merged.departure_date).days
        merged.duration_days = max(1, days) if days >= 0 else None


def _merge_preferences(
    previous: TravelPreferences, turn: PlannerTurn
) -> TravelPreferences:
    """Apply supplied values and explicit clears without mutating the checkpoint."""
    changes = turn.preferences.model_dump(exclude_none=True, exclude_defaults=True)
    values = previous.model_dump(exclude_none=True, exclude_defaults=True)
    lodging = values.pop("accommodation", None) or {}
    lodging.update(changes.pop("accommodation", None) or {})
    values.update(changes)

    cleared = set(turn.clear_fields)
    if "budget" in cleared:
        cleared.update({"currency", "budget_scope"} - changes.keys())
    for key in cleared:
        if key.startswith("accommodation."):
            lodging.pop(key.removeprefix("accommodation."), None)
        else:
            values.pop(key, None)
    if "accommodation" not in cleared and lodging:
        values["accommodation"] = lodging
    merged = TravelPreferences.model_validate(values)
    _reconcile_dates(previous, turn.preferences, merged)
    return merged


def consolidate_turn(
    turn: PlannerTurn, previous: PlannerResponse | None
) -> PlannerResponse:
    """Keep only the consolidated plan and discard turn-specific instructions."""
    plan = PlannerResponse.model_validate(turn.model_dump())
    selected: dict[TaskTypes, PlannerTask] = {}
    if previous is not None and not turn.new_trip:
        plan.preferences = _merge_preferences(previous.preferences, turn)
        if not turn.replace_tasks:
            selected = {task.task_type: task for task in previous.tasks}

    # Incremental turns can add, refresh and cancel services together.
    selected.update((task.task_type, task) for task in plan.tasks)
    for task_type in turn.cancelled_tasks:
        selected.pop(task_type, None)
    plan.tasks = list(selected.values())
    return plan


def _date_conflict(prefs: TravelPreferences) -> list[str]:
    if not prefs.departure_date or not prefs.return_date:
        return []
    days = (prefs.return_date - prefs.departure_date).days
    if days < 0:
        return ["departure_date", "return_date"]
    # Use elapsed days, with one day for a same-day visit.
    if prefs.duration_days and prefs.duration_days != max(1, days):
        return ["duration_days"]
    return []


def _missing_fields(plan: PlannerResponse, prefs: TravelPreferences) -> list[str]:
    """Check the selected tasks without requiring a complete trip for every service."""
    tasks = {task.task_type for task in plan.tasks}
    fields = []
    for reported in plan.missing_information:
        key = reported.strip().casefold()
        if key in {"dates", "travel_dates"}:
            fields.extend(["departure_date", "return_date"])
        else:
            fields.append(key)
    if tasks - {TaskTypes.VALIDATE_BUDGET}:
        fields.append("destination")
    if TaskTypes.SEARCH_FLIGHTS in tasks:
        fields.extend(["origin", "departure_date", "travelers"])
    if TaskTypes.SEARCH_HOTELS in tasks:
        fields.extend(["departure_date", "travelers"])
        if not prefs.duration_days:
            fields.append("return_date")
    if TaskTypes.BUILD_ITINERARY in tasks and not prefs.duration_days:
        fields.extend(["departure_date", "return_date"])
    if TaskTypes.VALIDATE_BUDGET in tasks:
        fields.extend(["budget", "currency"])

    missing = []
    for field in dict.fromkeys(fields):
        if field not in _TOPICS:
            continue
        if field == "duration_days" and prefs.departure_date and prefs.return_date:
            continue
        if tasks == {TaskTypes.RESEARCH_DESTINATION} and field in {
            "origin",
            "departure_date",
            "return_date",
            "duration_days",
            "travelers",
        }:
            continue
        if field == "travel_request" and tasks:
            continue
        value = getattr(prefs, field, None)
        if not value or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    return missing


class _Topic(NamedTuple):
    english: str
    portuguese: str
    pattern: str


# Keep a relevant question in the user's words whenever possible.
_TOPICS = {
    "origin": _Topic(
        "departure city",
        "cidade de origem",
        r"origin|from|departure city|origem|de onde|saindo",
    ),
    "destination": _Topic(
        "destination",
        "destino",
        r"destin|where (?!.*from)|para onde|pra onde|qual cidade",
    ),
    "departure_date": _Topic(
        "departure date",
        "data de ida",
        r"departure date|departing|check.in|partida|\bida\b|vai e volta",
    ),
    "return_date": _Topic(
        "return date",
        "data de volta",
        r"return|check.out|volta|retorno",
    ),
    "duration_days": _Topic(
        "trip length in days",
        "duração em dias",
        r"duration|duração|how long|days|dias|noites|nights",
    ),
    "travelers": _Topic(
        "number of travelers",
        "número de viajantes",
        r"travell?ers|people|passenger|viajante|pessoas|passageir",
    ),
    "budget": _Topic("budget", "orçamento", r"budget|spend|orçamento|gastar"),
    "currency": _Topic("currency", "moeda", r"currency|moeda"),
    "budget_scope": _Topic(
        "expenses covered by the budget",
        "despesas cobertas pelo orçamento",
        r"cover|scope|inclu|cobre",
    ),
    "accommodation": _Topic(
        "accommodation preferences",
        "preferências de hospedagem",
        r"hotel|accommodation|lodging|hospedagem",
    ),
    "interests": _Topic(
        "interests", "interesses", r"interest|interesse|activities|atividades"
    ),
    "travel_purpose": _Topic(
        "purpose of travel",
        "motivo da viagem",
        r"purpose|reason|motivo|objetivo|finalidade",
    ),
    "travel_pace": _Topic("travel pace", "ritmo da viagem", r"pace|rhythm|ritmo"),
    "ambiguous_change": _Topic(
        "intended change", "alteração desejada", r"change|alterar|mudar"
    ),
    "travel_request": _Topic(
        "travel plans", "planos de viagem", r"trip|travel|viagem|viajar"
    ),
}


def _language(text: str) -> str | None:
    """Use language hints only for checking and repairing questions."""
    text = text.casefold()
    if re.search(
        r"\b(qual|quais|onde|quando|você|quero|viagem|viajar|praias|roteiro|voos|"
        r"hotéis|quantos|pode|datas?|orçamento|dias|hospedagem|preciso|não|destino|"
        r"esclarecer|praia|detalhes|passagens|cultura|gast[oa]s)\b",
        text,
    ):
        return "pt"
    if re.search(
        r"\b(what|which|when|where|how|you|could|i|my|trip|travel|flights|hotels|"
        r"find|itinerary|days|please|dates?|budget|can|is|are|the|clarify|details|"
        r"destination|beaches|food|history|music)\b",
        text,
    ):
        return "en"
    return None


def _covers_fields(question: str, fields: list[str]) -> bool:
    text = question.casefold()
    topics = {key for key, topic in _TOPICS.items() if re.search(topic.pattern, text)}
    # A generic request for dates can cover both. A departure-only question
    # cannot resolve a missing return date, or vice versa.
    dates = {"departure_date", "return_date"}
    if not topics & dates and re.search(r"\b(when|dates?|quando|datas?)\b", text):
        topics.update(dates)
    if (
        topics.intersection({"budget", "currency", "travelers"}) - set(fields)
        and "budget_scope" not in fields
    ):
        return False
    return topics.issuperset(fields)


def _question(
    plan: PlannerResponse, fields: list[str], conflict: list[str], text: str
) -> str:
    question = (plan.clarification_question or "").strip()
    language = _language(text)
    question_language = _language(question)
    if (
        question.endswith(("?", "？", "؟"))
        and any(c.isalpha() for c in question)
        and (len(question.split()) > 1 or question.endswith("？"))
        and (not language or not question_language or language == question_language)
    ):
        # Preserve localized questions when neither language matches our templates.
        if (
            not language
            and not question_language
            and (text.strip() or not question.isascii())
        ):
            return question
        if not conflict and (
            fields == ["ambiguous_change"] or _covers_fields(question, fields)
        ):
            return question

    language = (
        language
        or question_language
        or _language(" ".join(t.description for t in plan.tasks))
    )
    pt = language == "pt"
    if fields == ["travel_request"]:
        return (
            "O que você gostaria de planejar para sua viagem?"
            if pt
            else "What would you like help planning for your trip?"
        )
    questions = []
    if conflict == ["duration_days"]:
        questions.append(
            "A duração não corresponde às datas. Devemos corrigir as datas ou o número de dias?"
            if pt
            else "The duration doesn't match the dates. Which should change, the dates or the number of days?"
        )
    elif conflict:
        questions.append(
            "A volta é anterior à ida. Quais são as datas corretas de ida e volta?"
            if pt
            else "The return date is before departure. What are the correct departure and return dates?"
        )
    labels = [
        _TOPICS[key].portuguese if pt else _TOPICS[key].english
        for key in fields
        if key not in conflict
    ]
    if labels:
        last = labels.pop()
        items = (
            ", ".join(labels) + (" e " if pt else " and ") + last if labels else last
        )
        questions.append(
            f"Pode informar {items}?" if pt else f"Could you provide your {items}?"
        )
    return " ".join(questions)


def validate_plan(
    plan: PlannerResponse,
    *,
    requested: TravelPreferences | None = None,
    user_text: str = "",
) -> PlannerResponse:
    """Keep explicit input, reconcile clarification, and retain the selected tasks."""
    prefs = plan.preferences
    if requested is not None:
        # Do not let the model silently change contradictory user-supplied values.
        supplied = {
            name: value
            for name, value in requested
            if value is not None and name != "interests"
        }
        prefs = prefs.model_copy(update=supplied)
        user_text = user_text or " ".join(requested.interests)
    user_text = user_text or " ".join(prefs.interests)
    conflict = _date_conflict(prefs)
    fields = conflict + _missing_fields(plan, prefs)
    if not plan.tasks and not fields:
        fields = [
            name
            for name in ("destination", "departure_date")
            if not getattr(prefs, name)
        ]
        if not fields:
            fields = ["travel_request"]
    question = _question(plan, fields, conflict, user_text) if fields else None
    return resolve_plan_dependencies(
        plan.model_copy(
            update={
                "preferences": prefs,
                "missing_information": fields,
                "requires_clarification": bool(fields),
                "clarification_question": question,
            }
        )
    )
