import json
import os
import platform
from datetime import datetime, timezone
from pathlib import Path

LOG = Path(os.environ.get('CALCULATOR_LOG', str(Path.home() / 'calculator-monitor' / 'application.jsonl')))

def record(operation, level='INFO', duration_ms=None, version='unknown', error_type=None):
    event = dict(timestamp=datetime.now(timezone.utc).isoformat(),
                 operation=operation, level=level, duration_ms=duration_ms,
                 version=version, os=platform.system(), error_type=error_type)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps(event) + '\n')
