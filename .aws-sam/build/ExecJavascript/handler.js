const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

exports.handler = async (event) => {
  const code = (event && event.code) ? event.code : '';
  if (!code.trim()) {
    return { status: 'FAILED', output: 'No code provided' };
  }

  const timeoutMs = event && event.timeoutMs ? event.timeoutMs : 5000;
  const filePath = path.join('/tmp', 'main.js');
  fs.writeFileSync(filePath, code, 'utf8');
  const start = Date.now();

  return new Promise((resolve) => {
    exec(`node ${filePath}`, { timeout: timeoutMs }, (error, stdout, stderr) => {
      const elapsed = Date.now() - start;
      if (error) {
        resolve({
          status: 'RUNTIME_ERROR',
          output: stderr || error.message,
          executionTimeMs: elapsed,
        });
        return;
      }
      resolve({
        status: 'COMPLETED',
        output: stdout,
        executionTimeMs: elapsed,
      });
    });
  });
};
