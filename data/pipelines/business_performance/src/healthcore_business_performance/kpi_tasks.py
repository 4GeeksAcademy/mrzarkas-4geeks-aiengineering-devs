"""Supply KPI tasks reuse pure formulas; .fn keeps facts out of Prefect metadata."""
from prefect import task
from prefect.cache_policies import NO_CACHE

from healthcore_business_performance import metrics


@task(name='supply-cost-per-clinic', persist_result=False, cache_policy=NO_CACHE, log_prints=False)
def supply_cost_per_clinic_task(facts: dict) -> dict[str, str]:
    return metrics.supply_cost_per_clinic(facts)


@task(name='supply-consumption-volume', persist_result=False, cache_policy=NO_CACHE, log_prints=False)
def supply_consumption_volume_task(facts: dict) -> dict:
    return metrics.supply_consumption_volume(facts)


@task(name='critical-stockout-frequency', persist_result=False, cache_policy=NO_CACHE, log_prints=False)
def critical_stockout_frequency_task(facts: dict) -> dict[str, int]:
    return metrics.critical_stockout_frequency(facts)


@task(name='expiry-risk-count', persist_result=False, cache_policy=NO_CACHE, log_prints=False)
def expiry_risk_count_task(facts: dict) -> dict[str, int]:
    return metrics.expiry_risk_count(facts)


def calculate_clinic_supply_tasks(snapshot: dict) -> dict:
    """The cached calculation composes four tasks without serializing raw facts."""
    facts = metrics.prepare_clinic_supply_facts(snapshot)
    return metrics.assemble_clinic_supply_metrics(facts,
        supply_cost_per_clinic_task.fn(facts), supply_consumption_volume_task.fn(facts),
        critical_stockout_frequency_task.fn(facts), expiry_risk_count_task.fn(facts))
