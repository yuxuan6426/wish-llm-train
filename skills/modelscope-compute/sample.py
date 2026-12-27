from pathlib import Path
import json
values = json.loads(Path('input.json').read_text())
print('MS_CPU_RESULT=' + str(sum(v*v for v in values)))
