from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from src.agents.planner.schemas import (
    AccommodationPreferences,
    AccommodationType,
    BudgetScope,
    PlannerResponse,
    PlannerTask,
    TaskTypes,
    TravelPace,
    TravelPreferences,
    TravelPurpose,
)


@pytest.fixture
def complete_preferences():
    return TravelPreferences.model_validate(
        {
            "origin": "São Paulo",
            "destination": "Recife",
            "departure_date": "2030-06-10",
            "return_date": "2030-06-15",
            "duration_days": 5,
            "budget": "4500.75",
            "budget_scope": "ACCOMMODATION",
            "currency": "BRL",
            "travelers": 2,
            "interests": ["praias", "história"],
            "accommodation": {
                "type": "hotel",
                "star_ratings": [4, 5],
                "location_preference": "Boa Viagem",
                "breakfast_included": False,
                "amenities": ["Wi-Fi", "piscina"],
            },
            "travel_purpose": "LEISURE",
            "travel_pace": "RELAXED",
        }
    )


def test_complete_preferences_parse_dates_and_decimal_budget(complete_preferences):
    assert complete_preferences.departure_date == date(2030, 6, 10)
    assert complete_preferences.return_date == date(2030, 6, 15)
    assert complete_preferences.budget == Decimal("4500.75")
    assert complete_preferences.budget_scope is BudgetScope.ACCOMMODATION
    assert complete_preferences.currency == "BRL"
    assert complete_preferences.travelers == 2
    assert complete_preferences.interests == ["praias", "história"]
    assert complete_preferences.travel_purpose is TravelPurpose.LEISURE
    assert complete_preferences.travel_pace is TravelPace.RELAXED


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ("R$", "BRL"),
        ("Reais", "BRL"),
        ("US$", "USD"),
        ("Euros", "EUR"),
        ("Libras esterlinas", "GBP"),
        ("Ienes", "JPY"),
        ("  brl ", "BRL"),
        ("CHF", "CHF"),
        ("CAD", "CAD"),
        ("Japanese yen", "JPY"),
        ("$", None),
        ("¥", None),
        (None, None),
    ],
)
def test_currency_is_normalized_before_serialization(raw, code):
    prefs = TravelPreferences.model_validate({"currency": raw, "budget": "100.50"})
    assert prefs.currency == code
    assert prefs.model_dump(mode="json")["currency"] == code
    assert prefs.budget == Decimal("100.50")


@pytest.mark.parametrize("kind", list(AccommodationType))
def test_accommodation_type_uses_lowercase_json_values(kind):
    accommodation = AccommodationPreferences.model_validate({"type": kind.name})
    assert accommodation.type is kind
    assert accommodation.model_dump(mode="json")["type"] == kind.name.lower()


def test_accommodation_type_rejects_placeholder():
    with pytest.raises(ValidationError) as exc:
        TravelPreferences.model_validate({"accommodation": {"type": "string"}})
    assert exc.value.errors()[0]["loc"] == ("accommodation", "type")


def test_purpose_and_pace_are_independently_optional():
    assert TravelPreferences(travel_purpose=TravelPurpose.LEISURE).travel_pace is None
    assert TravelPreferences(travel_pace=TravelPace.RELAXED).travel_purpose is None


@pytest.mark.parametrize(
    "scope", ["TOTAL_TRIP", "ACCOMMODATION", "FLIGHTS", "ACTIVITIES", "OTHER"]
)
def test_scoped_budget_preserves_decimal_precision_and_scope(scope):
    amount = "1234567890123456.78"
    preferences = TravelPreferences.model_validate(
        {"interests": [], "budget": amount, "budget_scope": scope}
    )

    assert isinstance(preferences.budget, Decimal)
    assert preferences.budget == Decimal(amount)
    assert preferences.budget_scope is BudgetScope[scope]
    data = preferences.model_dump(mode="json")
    assert data["budget"] == amount
    assert data["budget_scope"] == scope


@pytest.mark.parametrize("fields", [{}, {"budget_scope": None}])
def test_positive_budget_does_not_imply_a_scope(fields):
    preferences = TravelPreferences(interests=[], budget=Decimal("0.01"), **fields)

    assert preferences.budget_scope is None
    assert preferences.model_dump(mode="json")["budget_scope"] is None


@pytest.mark.parametrize("amount", [Decimal("0.00"), Decimal("-0.01")])
def test_scoped_budget_must_be_positive(amount):
    with pytest.raises(ValidationError) as exc:
        TravelPreferences(interests=[], budget=amount, budget_scope=BudgetScope.FLIGHTS)

    assert exc.value.errors()[0]["loc"] == ("budget",)
    assert exc.value.errors()[0]["type"] == "greater_than"


def test_nested_accommodation_round_trips(complete_preferences):
    preferences = TravelPreferences.model_validate_json(
        complete_preferences.model_dump_json()
    )
    assert preferences.accommodation == AccommodationPreferences(
        type=AccommodationType.HOTEL,
        star_ratings=[4, 5],
        location_preference="Boa Viagem",
        breakfast_included=False,
        amenities=["Wi-Fi", "piscina"],
    )


def test_accommodation_defaults_preserve_unknowns_and_isolate_lists():
    first = AccommodationPreferences()
    second = AccommodationPreferences()
    first.star_ratings.append(5)
    first.amenities.append("Wi-Fi")

    assert second.model_dump(mode="json") == {
        "type": None,
        "star_ratings": [],
        "location_preference": None,
        "breakfast_included": None,
        "amenities": [],
    }


def test_accommodation_accepts_both_star_rating_limits():
    accommodation = AccommodationPreferences(star_ratings=[1, 5])

    assert accommodation.star_ratings == [1, 5]


@pytest.mark.parametrize("breakfast", [True, False, None])
def test_partial_accommodation_preserves_breakfast_preference(breakfast):
    preferences = TravelPreferences.model_validate(
        {"interests": [], "accommodation": {"breakfast_included": breakfast}}
    )
    assert preferences.accommodation is not None
    assert preferences.accommodation.breakfast_included is breakfast


@pytest.mark.parametrize("rating", [0, 6, 2.5, True, "3"])
def test_accommodation_rejects_invalid_star_ratings(rating):
    with pytest.raises(ValidationError) as exc:
        AccommodationPreferences(star_ratings=[4, rating])

    assert exc.value.errors()[0]["loc"] == ("star_ratings", 1)


def test_accommodation_rejects_non_string_amenities():
    with pytest.raises(ValidationError) as exc:
        AccommodationPreferences.model_validate({"amenities": [123]})

    assert exc.value.errors()[0]["loc"] == ("amenities", 0)


def test_incomplete_preferences_leave_unknown_fields_unset():
    preferences = TravelPreferences(destination="Recife", interests=[])

    assert preferences.model_dump(mode="json")["accommodation"] is None
    assert preferences.model_dump(exclude_none=True) == {
        "destination": "Recife",
        "interests": [],
    }


def test_empty_preferences_leave_unknown_values_unset():
    assert TravelPreferences().model_dump(exclude_none=True) == {"interests": []}


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("budget", 0, "greater_than"),
        ("budget", "-0.01", "greater_than"),
        ("budget", "NaN", "finite_number"),
        ("budget", "Infinity", "finite_number"),
        ("budget", "-Infinity", "finite_number"),
        ("budget", "expensive", "decimal_parsing"),
        ("budget_scope", "UNKNOWN", "enum"),
        ("budget_scope", "flights", "enum"),
        ("currency", "RLS", "literal_error"),
        ("currency", "ZZZ", "literal_error"),
        ("currency", "US", "literal_error"),
        ("currency", "USDD", "literal_error"),
        ("travel_purpose", "RELAXED", "enum"),
        ("travel_pace", "LEISURE", "enum"),
        ("travelers", 0, "greater_than"),
        ("travelers", -1, "greater_than"),
        ("travelers", 1.5, "int_type"),
        ("travelers", True, "int_type"),
        ("duration_days", 0, "greater_than"),
        ("duration_days", -1, "greater_than"),
        ("duration_days", 1.5, "int_type"),
        ("duration_days", True, "int_type"),
        ("departure_date", "2030-02-30", "date_from_datetime_parsing"),
        ("return_date", "2030-13-01", "date_from_datetime_parsing"),
    ],
)
def test_invalid_preference(field, value, error):
    with pytest.raises(ValidationError) as exc:
        TravelPreferences.model_validate({"interests": [], field: value})

    assert [(e["loc"], e["type"]) for e in exc.value.errors()] == [((field,), error)]


def test_reversed_dates_are_preserved_for_clarification():
    preferences = TravelPreferences(
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, 9),
    )
    assert preferences.return_date < preferences.departure_date


def test_same_day_trip_is_valid():
    day = date(2030, 6, 10)
    preferences = TravelPreferences(interests=[], departure_date=day, return_date=day)

    assert preferences.departure_date == preferences.return_date == day


@pytest.mark.parametrize(
    "task_type",
    [
        "SEARCH_FLIGHTS",
        "SEARCH_HOTELS",
        "RESEARCH_DESTINATION",
        "BUILD_ITINERARY",
        "VALIDATE_BUDGET",
    ],
)
def test_supported_task_types(task_type):
    task = PlannerTask.model_validate(
        {"task_type": task_type, "description": "Plan trip", "dependencies": []}
    )

    assert task.task_type is TaskTypes[task_type]
    assert task.dependencies == []


@pytest.mark.parametrize(
    ("overrides", "location", "error"),
    [
        ({"task_type": "BOOK_FLIGHT"}, ("task_type",), "enum"),
        ({"description": ""}, ("description",), "value_error"),
        ({"description": " \t\n"}, ("description",), "value_error"),
        ({"dependencies": "SEARCH_FLIGHTS"}, ("dependencies",), "list_type"),
        ({"dependencies": [123]}, ("dependencies", 0), "string_type"),
    ],
)
def test_invalid_task(overrides, location, error):
    data = {
        "task_type": "SEARCH_HOTELS",
        "description": "Find hotels",
        "dependencies": [],
    }
    with pytest.raises(ValidationError) as exc:
        PlannerTask.model_validate(data | overrides)

    assert [(e["loc"], e["type"]) for e in exc.value.errors()] == [(location, error)]


def test_complete_response_preserves_task_dependencies(complete_preferences):
    response = PlannerResponse.model_validate(
        {
            "preferences": complete_preferences,
            "tasks": [
                {
                    "task_type": "SEARCH_FLIGHTS",
                    "description": "Find flights",
                    "dependencies": [],
                },
                {
                    "task_type": "SEARCH_HOTELS",
                    "description": "Find hotels",
                    "dependencies": ["SEARCH_FLIGHTS"],
                },
                {
                    "task_type": "VALIDATE_BUDGET",
                    "description": "Check total cost",
                    "dependencies": ["SEARCH_FLIGHTS", "SEARCH_HOTELS"],
                },
            ],
            "missing_information": [],
            "requires_clarification": False,
        }
    )

    flights, hotels, budget = response.tasks
    assert flights.dependencies == []
    assert hotels.dependencies == [flights.task_type.value]
    assert budget.dependencies == [flights.task_type.value, hotels.task_type.value]
    assert response.clarification_question is None


def test_incomplete_response_can_ask_for_clarification():
    response = PlannerResponse(
        preferences=TravelPreferences(interests=[]),
        tasks=[],
        missing_information=["destination", "departure_date"],
        requires_clarification=True,
        clarification_question="Para onde e quando você quer viajar?",
    )

    assert response.requires_clarification is True
    assert response.missing_information == ["destination", "departure_date"]
    assert response.clarification_question == "Para onde e quando você quer viajar?"


def test_malformed_clarification_flag_is_rejected():
    with pytest.raises(ValidationError, match="requires_clarification"):
        PlannerResponse(
            preferences=TravelPreferences(interests=[]),
            tasks=[],
            missing_information=["destination"],
            requires_clarification="false",
        )
