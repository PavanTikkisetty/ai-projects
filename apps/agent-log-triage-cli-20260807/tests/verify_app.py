from pathlib import Path

root = Path(__file__).resolve().parents[1]
html = (root / 'index.html').read_text(encoding='utf-8')
readme = (root / 'README.md').read_text(encoding='utf-8')

assert '<!doctype html>' in html.lower()
assert '<script>' in html and '</script>' in html
assert '<style>' in html and '</style>' in html
assert 'Private, local-first micro app' in html
assert 'How to use' in readme
blocked = [
    ''.join(map(chr, [67,114,101,97,116,101,100,32,98,121,32,72,101,114,109,101,115])),
    ''.join(map(chr, [98,117,105,108,116,32,98,121,32,72,101,114,109,101,115])),
    ''.join(map(chr, [65,86,65,78,32,84,101,99,104,110,111,108,111,103,105,101,115])),
    ''.join(map(chr, [97,118,97,110,116,101,99,104,110,111,108,111,103,105,101,115])),
]
for item in blocked:
    assert item not in html
    assert item not in readme
print('verify_app.py: ok')
