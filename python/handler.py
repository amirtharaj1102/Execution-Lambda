import os
import tempfile
import subprocess
import time


def handler(event, context):
    code = event.get('code', '') if event else ''
    if not code.strip():
        return {"status": "FAILED", "output": "No code provided"}

    timeout_ms = event.get('timeoutMs', 5000) if event else 5000

    fd, path = tempfile.mkstemp(suffix='.py')
    with os.fdopen(fd, 'w') as f:
        f.write(code)

    start = time.time()
    try:
        result = subprocess.run(
            ['python3', path],
            capture_output=True,
            text=True,
            timeout=timeout_ms / 1000
        )
        output = (result.stdout or '') + (result.stderr or '')
        status = 'COMPLETED' if result.returncode == 0 else 'RUNTIME_ERROR'
    except Exception as exc:
        status = 'RUNTIME_ERROR'
        output = str(exc)

    return {
        'status': status,
        'output': output,
        'executionTimeMs': int((time.time() - start) * 1000)
    }
