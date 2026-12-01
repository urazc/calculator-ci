from time import perf_counter
from app_logger import record

for a, b in [(10, 2), (8, 4), (5, 0)]:
    start = perf_counter()
    try:
        result = a / b
    except ZeroDivisionError as exc:
        record('divide', 'ERROR', round((perf_counter()-start)*1000, 3), 'demo-v1', type(exc).__name__)
        print('Division failed')
    else:
        record('divide', 'INFO', round((perf_counter()-start)*1000, 3), 'demo-v1')
        print(result)
