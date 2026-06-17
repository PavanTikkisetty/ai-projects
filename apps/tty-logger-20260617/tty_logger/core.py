import argparse, sys, os, hashlib, datetime, getpass

def _key():
    passphrase = os.environ.get('TTYLOG_KEY', 'tty-logger')
    return hashlib.sha256(passphrase.encode()).digest()

def _xor(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

def encrypt(data: bytes) -> bytes:
    return _xor(data, _key())

def decrypt(data: bytes) -> bytes:
    return _xor(data, _key())

def _make_entry(tag: str, line: str) -> str:
    ts = datetime.datetime.now().isoformat(timespec='seconds')
    plain = f"{ts} [{tag}] {line}"
    h = hashlib.sha256(plain.encode()).hexdigest()
    return f"{plain}\t{h}"

def _write_log(path: str, entry: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'ab') as f:
        f.write(encrypt(entry.encode()) + b'\n')

def _read_log(path: str):
    if not os.path.exists(path):
        return []
    with open(path, 'rb') as f:
        for blob in f:
            blob = blob.rstrip(b'\n')
            if not blob:
                continue
            try:
                dec = decrypt(blob).decode()
            except Exception:
                continue
            if '\t' not in dec:
                continue
            content, h = dec.rsplit('\t', 1)
            if hashlib.sha256(content.encode()).hexdigest() == h:
                yield content
            # else ignore corrupted line

def _view_log(path: str):
    from sys import stdout
    for content in _read_log(path):
        ts_tag, line = content.split('] ', 1) if '] ' in content else (content, '')
        ts = ts_tag.split(' [', 1)[0] if ' [' in ts_tag else ts_tag
        tag = ts_tag.split('[',1)[1].rstrip(']') if '[' in ts_tag else ''
        # ANSI colors: timestamp green, tag blue, line default
        out = f"\033[32m{ts}\033[0m [\033[34m{tag}\033[0m] {line}"
        stdout.write(out + '\n')
        stdout.flush()

def _cmd_log(args):
    tag = os.environ.get('TTYLOG_TAG', args.tag or 'default')
    log_dir = os.path.expanduser(args.log_dir)
    log_file = os.path.join(log_dir, f"{tag}.log.enc")
    for raw in sys.stdin:
        line = raw.rstrip('\n')
        entry = _make_entry(tag, line)
        _write_log(log_file, entry)
        # echo to stdout so user sees input
        sys.stdout.write(line + '\n')
        sys.stdout.flush()

def _cmd_view(args):
    tag = args.tag or os.environ.get('TTYLOG_TAG', 'default')
    log_dir = os.path.expanduser(args.log_dir)
    log_file = os.path.join(log_dir, f"{tag}.log.enc")
    _view_log(log_file)

def build_parser():
    p = argparse.ArgumentParser(prog='tty-logger')
    p.add_argument('--log-dir', default='~/.tty_logger/logs', help='directory for log files')
    sub = p.add_subparsers(dest='cmd', required=True)
    logp = sub.add_parser('log', help='log stdin to encrypted file')
    logp.add_argument('--tag', help='session tag (overrides TTYLOG_TAG)')
    viewp = sub.add_parser('view', help='view a logged session')
    viewp.add_argument('--tag', help='session tag to view')
    return p

def run(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == 'log':
        _cmd_log(args)
        return 0
    elif args.cmd == 'view':
        _cmd_view(args)
        return 0
    else:
        return 1
