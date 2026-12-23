"""Derive Planner dependencies from selected task types only."""



from src.agents.planner.schemas import PlannerResponse, PlannerTask, TaskTypes

# Prerequisites precede their dependents. Independent tasks can run in parallel.
_DEPENDENCIES = {
    TaskTypes.SEARCH_FLIGHTS: (),
    TaskTypes.SEARCH_HOTELS: (),
    TaskTypes.RESEARCH_DESTINATION: (),
    TaskTypes.BUILD_ITINERARY: (
        TaskTypes.SEARCH_FLIGHTS,
        TaskTypes.SEARCH_HOTELS,
        TaskTypes.RESEARCH_DESTINATION,
    ),
    TaskTypes.VALIDATE_BUDGET: (
        TaskTypes.SEARCH_FLIGHTS,
        TaskTypes.SEARCH_HOTELS,
        TaskTypes.BUILD_ITINERARY,
    ),
}


def resolve_task_dependencies(tasks: list[PlannerTask]) -> list[PlannerTask]:
    """Keep the first task of each type and replace all supplied dependencies."""
    selected: dict[TaskTypes, PlannerTask] = {}
    for task in tasks:
        selected.setdefault(task.task_type, task)

    resolved: dict[TaskTypes, PlannerTask] = {}
    for task_type, prerequisites in _DEPENDENCIES.items():
        if task_type not in selected:
            continue
        # Only earlier selected tasks can be referenced, ruling out cycles.
        dependencies = [dep.value for dep in prerequisites if dep in resolved]
        resolved[task_type] = selected[task_type].model_copy(
            update={"dependencies": dependencies}
        )
    return list(resolved.values())


def resolve_plan_dependencies(plan: PlannerResponse) -> PlannerResponse:
    """Return a new plan without modifying the structured model response."""
    return plan.model_copy(update={"tasks": resolve_task_dependencies(plan.tasks)})


