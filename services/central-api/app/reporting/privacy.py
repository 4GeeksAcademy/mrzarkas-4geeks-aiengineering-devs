"""Keep technical HTTP access logs without arbitrary reporting query/path values."""
import logging


class ReportingAccessFilter(logging.Filter):
    def filter(self,record):
        args=record.args
        if isinstance(args,tuple) and len(args)>=3 and str(args[2]).startswith('/reporting/'):
            path=str(args[2]).split('?',1)[0]
            known={'/reporting/monthly-clinic-supply-performance','/reporting/pipeline-runs','/reporting/pipeline-runs/latest'}
            template=path if path in known else '/reporting/pipeline-runs/{run_id}' if path.startswith('/reporting/pipeline-runs/') else '/reporting/{route}'
            record.args=(*args[:2],template,*args[3:])
        return True
