#!/usr/bin/env node
'use strict';

/**
 * Cross-platform MCP stdio launcher for TemplateVid (requires Node.js >= 18).
 *
 * Locates Python >= 3.10 across Windows, Ubuntu/Linux, and macOS (with or
 * without a `python` alias), skips older Python versions (< 3.10), supports
 * explicit overrides with spaces/Unicode via `--python <path>` or
 * `TEMPLATEVID_PYTHON`, keeps stdout strictly JSON-RPC, and prints actionable
 * guidance to stderr if no compatible Python runtime is available.
 *
 * Direct Python invocation without Node remains supported:
 *   python3 -B -X utf8 "<path>/skills/templatevid/scripts/mcp_server.py"
 */

const { spawn, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const MIN_PYTHON_MAJOR = 3;
const MIN_PYTHON_MINOR = 10;
const VERSION_PROBE_CODE =
  'import sys; sys.stdout.write("TVPY:%d.%d.%d\\n" % sys.version_info[:3])';
const VERSION_PROBE_RE = /TVPY:(\d+)\.(\d+)\.(\d+)/;
const PROBE_TIMEOUT_MS = 5000;

function isSupportedPythonVersion(major, minor) {
  return (
    Number.isInteger(major) &&
    Number.isInteger(minor) &&
    (major > MIN_PYTHON_MAJOR ||
      (major === MIN_PYTHON_MAJOR && minor >= MIN_PYTHON_MINOR))
  );
}

function parseVersionProbeOutput(stdout) {
  if (typeof stdout !== 'string' || !stdout) {
    return null;
  }
  const match = VERSION_PROBE_RE.exec(stdout);
  if (!match) {
    return null;
  }
  const major = Number.parseInt(match[1], 10);
  const minor = Number.parseInt(match[2], 10);
  const patch = Number.parseInt(match[3], 10);
  return {
    major,
    minor,
    patch,
    version: `${major}.${minor}.${patch}`,
  };
}

function getDefaultCandidates(platform = process.platform) {
  if (platform === 'win32') {
    return [
      { command: 'python', prefixArgs: [], label: 'python' },
      { command: 'py', prefixArgs: ['-3'], label: 'py -3' },
      { command: 'python3', prefixArgs: [], label: 'python3' },
    ];
  }
  return [
    { command: 'python3', prefixArgs: [], label: 'python3' },
    { command: 'python', prefixArgs: [], label: 'python' },
  ];
}

function parseCliArgs(argv = process.argv.slice(2), env = process.env) {
  let cliPython = null;
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--python') {
      if (i + 1 >= argv.length || !argv[i + 1] || !argv[i + 1].trim()) {
        return {
          ok: false,
          error: 'Thiếu đường dẫn sau cờ --python (Missing path after --python).',
        };
      }
      cliPython = argv[i + 1];
      i += 1;
    } else if (arg.startsWith('--python=')) {
      const value = arg.slice('--python='.length);
      if (!value || !value.trim()) {
        return {
          ok: false,
          error: 'Đường dẫn --python không được rỗng (Empty --python path).',
        };
      }
      cliPython = value;
    } else {
      return {
        ok: false,
        error: `Tham số không được hỗ trợ cho mcp_launcher.cjs: ${arg}`,
      };
    }
  }

  if (cliPython !== null) {
    return {
      ok: true,
      explicit: {
        command: cliPython,
        prefixArgs: [],
        label: `--python (${cliPython})`,
        source: '--python',
      },
    };
  }

  const envPython =
    env && typeof env.TEMPLATEVID_PYTHON === 'string'
      ? env.TEMPLATEVID_PYTHON.trim()
      : '';
  if (envPython) {
    return {
      ok: true,
      explicit: {
        command: envPython,
        prefixArgs: [],
        label: `TEMPLATEVID_PYTHON (${envPython})`,
        source: 'TEMPLATEVID_PYTHON',
      },
    };
  }

  return { ok: true, explicit: null };
}

function probeCandidate(candidate, options = {}) {
  const spawnSyncFn = options.spawnSyncFn || spawnSync;
  const env = options.env || process.env;
  const timeout = options.timeoutMs || PROBE_TIMEOUT_MS;

  let res;
  try {
    res = spawnSyncFn(
      candidate.command,
      [...candidate.prefixArgs, '-c', VERSION_PROBE_CODE],
      {
        encoding: 'utf8',
        timeout,
        windowsHide: true,
        shell: false,
        env,
        stdio: ['ignore', 'pipe', 'pipe'],
      }
    );
  } catch (err) {
    return {
      ok: false,
      candidate,
      reason: err && err.code === 'ENOENT' ? 'not_found' : 'failed',
      detail: err ? String(err.message || err) : 'spawn error',
    };
  }

  if (res && res.error) {
    return {
      ok: false,
      candidate,
      reason: res.error.code === 'ENOENT' ? 'not_found' : 'failed',
      detail: String(res.error.message || res.error),
    };
  }

  if (!res || res.status !== 0) {
    const errText =
      res && typeof res.stderr === 'string' ? res.stderr.trim().slice(0, 160) : '';
    return {
      ok: false,
      candidate,
      reason: 'failed',
      detail: errText || `exit code ${res ? res.status : 'unknown'}`,
    };
  }

  const parsed = parseVersionProbeOutput(res.stdout);
  if (!parsed) {
    return {
      ok: false,
      candidate,
      reason: 'failed',
      detail: 'không đọc được phiên bản Python',
    };
  }

  if (!isSupportedPythonVersion(parsed.major, parsed.minor)) {
    return {
      ok: false,
      candidate,
      reason: 'too_old',
      version: parsed.version,
      major: parsed.major,
      minor: parsed.minor,
    };
  }

  return {
    ok: true,
    candidate,
    version: parsed.version,
    major: parsed.major,
    minor: parsed.minor,
  };
}

function formatMissingRuntimeError(attempts, options = {}) {
  const platform = options.platform || process.platform;
  const explicit = options.explicit || null;
  const serverPath =
    options.serverPath || path.join(__dirname, 'mcp_server.py');

  const lines = [];
  if (explicit) {
    lines.push(
      `[TemplateVid MCP] Không thể chạy Python >= ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR} từ ${explicit.source}: "${explicit.command}".`
    );
  } else {
    lines.push(
      `[TemplateVid MCP] Không tìm thấy Python >= ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR} trên hệ thống (${platform}).`
    );
  }

  if (attempts.length > 0) {
    lines.push('Các ứng viên đã kiểm tra:');
    for (const item of attempts) {
      if (item.reason === 'too_old') {
        lines.push(
          `  - ${item.candidate.label}: Python ${item.version} (bỏ qua vì nhỏ hơn ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR})`
        );
      } else if (item.reason === 'not_found') {
        lines.push(`  - ${item.candidate.label}: không tìm thấy trên PATH`);
      } else {
        lines.push(`  - ${item.candidate.label}: lỗi (${item.detail})`);
      }
    }
  }

  lines.push('Hướng dẫn khắc phục:');
  if (platform === 'win32') {
    lines.push(
      '  1. Cài Python 3.10+ từ https://www.python.org/downloads/ (chọn "Add python.exe to PATH" hoặc giữ trình khởi chạy `py -3`).'
    );
  } else if (platform === 'darwin') {
    lines.push(
      '  1. Cài Python 3.10+ bằng Homebrew (`brew install python@3.12`) hoặc bộ cài từ https://www.python.org/downloads/.'
    );
  } else {
    lines.push(
      '  1. Cài Python 3.10+ trên Linux/Ubuntu (ví dụ: `sudo apt update && sudo apt install -y python3`).'
    );
  }
  lines.push(
    '  2. Hoặc chỉ định đường dẫn Python cụ thể (hỗ trợ dấu cách & Unicode) qua biến môi trường `TEMPLATEVID_PYTHON` hoặc cờ `--python "<duong-dan-python>"`.'
  );
  const directBin = platform === 'win32' ? 'python' : 'python3';
  lines.push(
    `  3. Hoặc chạy trực tiếp máy chủ MCP bằng Python (không cần Node): ${directBin} -B -X utf8 "${serverPath}"`
  );

  return lines.join('\n') + '\n';
}

function resolvePythonCandidate(options = {}) {
  const platform = options.platform || process.platform;
  const argv = options.argv !== undefined ? options.argv : process.argv.slice(2);
  const env = options.env !== undefined ? options.env : process.env;
  const serverPath =
    options.serverPath || path.join(__dirname, 'mcp_server.py');

  const parsed = parseCliArgs(argv, env);
  if (!parsed.ok) {
    return {
      ok: false,
      attempts: [],
      errorMessage: `[TemplateVid MCP] ${parsed.error}\n`,
    };
  }

  const candidates = parsed.explicit
    ? [parsed.explicit]
    : getDefaultCandidates(platform);
  const attempts = [];

  for (const candidate of candidates) {
    const result = probeCandidate(candidate, {
      spawnSyncFn: options.spawnSyncFn,
      env,
      timeoutMs: options.timeoutMs,
    });
    attempts.push(result);
    if (result.ok) {
      return {
        ok: true,
        selected: candidate,
        version: result.version,
        attempts,
      };
    }
  }

  return {
    ok: false,
    attempts,
    errorMessage: formatMissingRuntimeError(attempts, {
      platform,
      explicit: parsed.explicit,
      serverPath,
    }),
  };
}

function launch(options = {}) {
  const serverPath =
    options.serverPath || path.join(__dirname, 'mcp_server.py');
  if (!fs.existsSync(serverPath)) {
    process.stderr.write(
      `[TemplateVid MCP] Không tìm thấy tệp máy chủ MCP: ${serverPath}\n`
    );
    process.exit(1);
  }

  const resolved = resolvePythonCandidate({
    ...options,
    serverPath,
  });
  if (!resolved.ok) {
    process.stderr.write(resolved.errorMessage);
    process.exit(1);
  }

  const childArgs = [
    ...resolved.selected.prefixArgs,
    '-B',
    '-X',
    'utf8',
    serverPath,
  ];
  const child = spawn(resolved.selected.command, childArgs, {
    stdio: 'inherit',
    shell: false,
    windowsHide: true,
    env: options.env || process.env,
  });

  const forwardSignal = (sig) => {
    if (!child.killed) {
      try {
        child.kill(sig);
      } catch (_) {
        // ignore
      }
    }
  };
  process.on('SIGINT', () => forwardSignal('SIGINT'));
  process.on('SIGTERM', () => forwardSignal('SIGTERM'));

  child.on('error', (err) => {
    process.stderr.write(
      `[TemplateVid MCP] Lỗi khi khởi chạy ${resolved.selected.label}: ${err.message}\n`
    );
    process.exit(1);
  });

  child.on('exit', (code, signal) => {
    if (code !== null) {
      process.exit(code);
    }
    process.exit(signal ? 1 : 0);
  });
}

module.exports = {
  MIN_PYTHON_MAJOR,
  MIN_PYTHON_MINOR,
  VERSION_PROBE_CODE,
  isSupportedPythonVersion,
  parseVersionProbeOutput,
  getDefaultCandidates,
  parseCliArgs,
  probeCandidate,
  formatMissingRuntimeError,
  resolvePythonCandidate,
  launch,
};

if (require.main === module) {
  launch();
}
