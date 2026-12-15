import pytest

from src.agents.planner.dependencies import resolve_task_dependencies
from src.agents.planner.schemas import PlannerTask, TaskTypes


def make_task(task_type: TaskTypes, *dependencies: str) -> PlannerTask:
    return PlannerTask(
        task_type=task_type,
        description=task_type.value,
        dependencies=list(dependencies),
    )


def test_complete_plan_is_independent_of_model_order():
    tasks = [make_task(task_type) for task_type in TaskTypes]
    resolved = resolve_task_dependencies(tasks[::-1])

    assert resolved == resolve_task_dependencies(tasks)
    assert [task.task_type for task in resolved] == list(TaskTypes)
    assert [task.dependencies for task in resolved] == [
        [],
        [],
        [],
        ["SEARCH_FLIGHTS", "SEARCH_HOTELS", "RESEARCH_DESTINATION"],
        ["SEARCH_FLIGHTS", "SEARCH_HOTELS", "BUILD_ITINERARY"],
    ]
    assert resolve_task_dependencies(resolved) == resolved


@pytest.mark.parametrize(
    ("selected", "expected"),
    [
        ([], []),
        ([TaskTypes.BUILD_ITINERARY], [[]]),
        ([TaskTypes.VALIDATE_BUDGET], [[]]),
        ([TaskTypes.SEARCH_HOTELS, TaskTypes.VALIDATE_BUDGET], [[], ["SEARCH_HOTELS"]]),
        ([TaskTypes.RESEARCH_DESTINATION, TaskTypes.VALIDATE_BUDGET], [[], []]),
        (
            [
                TaskTypes.SEARCH_FLIGHTS,
                TaskTypes.RESEARCH_DESTINATION,
                TaskTypes.BUILD_ITINERARY,
                TaskTypes.VALIDATE_BUDGET,
            ],
            [
                [],
                [],
                ["SEARCH_FLIGHTS", "RESEARCH_DESTINATION"],
                ["SEARCH_FLIGHTS", "BUILD_ITINERARY"],
            ],
        ),
    ],
)
def test_partial_plan_only_uses_selected_prerequisites(selected, expected):
    resolved = resolve_task_dependencies([make_task(kind) for kind in selected])

    assert [task.task_type for task in resolved] == selected
    assert [task.dependencies for task in resolved] == expected


def test_duplicates_keep_first_description_and_create_one_dependency():
    first = PlannerTask(task_type=TaskTypes.SEARCH_HOTELS, description="First search")
    duplicate = PlannerTask(
        task_type=TaskTypes.SEARCH_HOTELS, description="Second search"
    )
    itinerary = make_task(TaskTypes.BUILD_ITINERARY)

    resolved = resolve_task_dependencies([first, itinerary, duplicate, itinerary])

    assert resolved == [first, make_task(TaskTypes.BUILD_ITINERARY, "SEARCH_HOTELS")]


def test_discards_cycles_self_references_and_unknown_or_absent_dependencies():
    tasks = [
        make_task(TaskTypes.SEARCH_FLIGHTS, "BUILD_ITINERARY", "SEARCH_FLIGHTS"),
        make_task(
            TaskTypes.BUILD_ITINERARY,
            "SEARCH_FLIGHTS",
            "SEARCH_FLIGHTS",
            "SEARCH_HOTELS",
            "BUILD_ITINERARY",
            "UNKNOWN",
        ),
    ]
    original = [task.model_dump() for task in tasks]

    assert resolve_task_dependencies(tasks) == [
        make_task(TaskTypes.SEARCH_FLIGHTS),
        make_task(TaskTypes.BUILD_ITINERARY, "SEARCH_FLIGHTS"),
    ]
    assert [task.model_dump() for task in tasks] == original
