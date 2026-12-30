"""Run the installed business performance pipeline from the monorepo root."""


if __name__ == '__main__':
    try:
        from healthcore_business_performance.cli import main
    except ModuleNotFoundError:
        import sys
        print('Use the configured central API Python environment.', file=sys.stderr)
        raise SystemExit(2) from None
    raise SystemExit(main())
