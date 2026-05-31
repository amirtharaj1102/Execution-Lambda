import os
import tempfile
import subprocess
import time


def handler(event, context):
    code = event.get('code', '') if event else ''
    if not code.strip():
        return {"status": "FAILED", "output": "No code provided"}

    timeout_ms = event.get('timeoutMs', 5000) if event else 5000
    work_dir = tempfile.mkdtemp(prefix='coderank-')
    java_file = os.path.join(work_dir, 'Main.java')

    with open(java_file, 'w', encoding='utf-8') as f:
        f.write(code)

    start = time.time()

    try:
        compile_result = subprocess.run(
            ['javac', java_file],
            capture_output=True,
            text=True,
            timeout=timeout_ms / 1000
        )
    except Exception as exc:
        return {
            'status': 'COMPILE_ERROR',
            'output': str(exc),
            'executionTimeMs': int((time.time() - start) * 1000)
        }

    if compile_result.returncode != 0:
        output = (compile_result.stdout or '') + (compile_result.stderr or '')
        return {
            'status': 'COMPILE_ERROR',
            'output': output or 'Compilation failed',
            'executionTimeMs': int((time.time() - start) * 1000)
        }

    try:
        run_result = subprocess.run(
            ['java', '-cp', work_dir, 'Main'],
            capture_output=True,
            text=True,
            timeout=timeout_ms / 1000
        )
        output = (run_result.stdout or '') + (run_result.stderr or '')
        status = 'COMPLETED' if run_result.returncode == 0 else 'RUNTIME_ERROR'
    except Exception as exc:
        return {
            'status': 'RUNTIME_ERROR',
            'output': str(exc),
            'executionTimeMs': int((time.time() - start) * 1000)
        }

    return {
        'status': status,
        'output': output,
        'executionTimeMs': int((time.time() - start) * 1000)
    }
