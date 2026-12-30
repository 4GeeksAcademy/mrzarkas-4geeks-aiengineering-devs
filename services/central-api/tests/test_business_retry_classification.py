"""Permanent failures must not consume transient retry budgets."""
import asyncio

import pytest
from sqlalchemy.exc import OperationalError

from healthcore_business_performance.errors import is_transient_failure


@pytest.mark.parametrize('error', [ValueError('invalid contract'), RuntimeError('invalid configuration'),
                                  PermissionError('denied'), KeyError('missing field')])
def test_permanent_failures_are_not_retried(error):
    assert not is_transient_failure(error)


@pytest.mark.parametrize('error', [TimeoutError(), ConnectionError(), ConnectionResetError()])
def test_connection_and_timeout_failures_are_transient(error):
    assert is_transient_failure(error)


def test_sanitized_wrapper_keeps_transient_cause_without_message_matching():
    try:
        try:
            raise TimeoutError('synthetic unavailable IO')
        except TimeoutError:
            raise RuntimeError('EXTRACTION_UNAVAILABLE') from None
    except RuntimeError as error:
        assert is_transient_failure(error)
        assert str(error) == 'EXTRACTION_UNAVAILABLE'


@pytest.mark.parametrize('state,expected', [('08006', True), ('40001', True), ('40P01', True),
                                          ('42703', False), ('23505', False), ('42501', False)])
def test_postgresql_error_categories(state, expected):
    class DatabaseFailure(Exception):
        sqlstate = state
    assert is_transient_failure(DatabaseFailure()) is expected


def test_invalidated_connection_is_recoverable():
    assert is_transient_failure(OperationalError(None, None, Exception(), connection_invalidated=True))


def test_cancellation_is_not_retried_and_cyclic_causes_terminate():
    assert not is_transient_failure(asyncio.CancelledError())
    error = RuntimeError('permanent')
    error.__cause__ = error
    assert not is_transient_failure(error)


@pytest.mark.parametrize('error,expected', [(TimeoutError(), True), (RuntimeError('invalid'), False)])
def test_prefect_retry_callback_uses_failure_category(error, expected):
    from prefect.states import Failed
    from healthcore_business_performance.orchestration import retry_transient
    assert asyncio.run(retry_transient(None, None, Failed(data=error))) is expected


def test_parent_does_not_multiply_a_child_exhausted_retry_budget():
    from prefect.states import Failed
    from healthcore_business_performance.orchestration import CalculationRetryLimit, retry_transient
    try:
        try:
            raise CalculationRetryLimit('CALCULATION_RETRIES_EXHAUSTED')
        except CalculationRetryLimit:
            raise RuntimeError('TRANSFORMATION_UNAVAILABLE') from None
    except RuntimeError as error:
        assert is_transient_failure(error)  # Durable dispatcher can later resume.
        assert not asyncio.run(retry_transient(None, None, Failed(data=error)))
