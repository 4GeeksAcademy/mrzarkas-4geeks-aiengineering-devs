"""Monthly board-readable Markdown from verified synthetic reporting output."""
from healthcore_business_performance.metrics import decimal_text
from app.reporting.schemas import MonthlyReport
from app.reporting.service import monthly_pack


def render_board_pack(report):
    """Formatting only; callers cannot infer publication from an arbitrary DTO."""
    value = MonthlyReport.model_validate(report)
    if value.month_start.day != 1 or not value.clinics:
        raise ValueError('Invalid monthly pack')
    ids = set()
    for row in value.clinics:
        if (row.clinic_id in ids or row.currency != ('USD' if row.country == 'US' else 'GBP')
                or not row.total_supply_cost.is_finite() or row.total_supply_cost < 0):
            raise ValueError('Invalid monthly pack')
        ids.add(row.clinic_id)
    if {row.country for row in value.clinics} != {'US', 'UK'}:
        raise ValueError('Both reporting countries required')
    lines = ['# Monthly Clinic Supply Performance Report', '', 'Month: ' + value.month_start.isoformat(), '']
    for country, currency in [('US', 'USD'), ('UK', 'GBP')]:
        lines += ['## ' + country + ' — ' + currency, '',
            '| Clinic | Supply cost (' + currency + ') | Consumption events | Critical stockouts | Expiry-risk batches |',
            '|---|---:|---:|---:|---:|']
        for row in sorted((row for row in value.clinics if row.country == country), key=lambda row: row.clinic_id):
            clinic = row.clinic_id.replace('\\', '\\\\').replace('|', '\\|').replace('\n', ' ').replace('\r', ' ')
            lines.append('| ' + clinic + ' | ' + decimal_text(row.total_supply_cost) + ' | ' +
                str(row.supply_consumption_count) + ' | ' + str(row.critical_stockout_count) + ' | ' +
                str(row.expiry_risk_count) + ' |')
        lines.append('')
    return '\n'.join(lines)


async def prepare_board_pack(factory, environment, month_start=None):
    """Trusted local synthetic operator; existing monthly service owns completeness."""
    if environment not in ('development', 'test'):
        raise ValueError('Synthetic pack preparation required')
    return render_board_pack(await monthly_pack(factory, environment, month_start))
