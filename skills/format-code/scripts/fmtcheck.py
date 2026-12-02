#!/usr/bin/env python3
"""Prove that a reformat changed layout only.

Each changed file is compared with its baseline in a language-aware way:
the code must lex (or parse) to the same thing, and comment text must
survive. Exit status is 1 if any file fails.

    fmtcheck.py                      # working tree vs HEAD
    fmtcheck.py --base main          # working tree vs another revision
    fmtcheck.py --against BACKUP/    # non-git: compare with a copy of the tree
    fmtcheck.py OLD NEW              # two single files
"""
import argparse
import ast
import difflib
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tokenize

from pygments.lexers import get_lexer_by_name
from pygments.token import Token

C_EXT = {'.c', '.h', '.cc', '.cpp', '.cxx', '.hpp', '.hh', '.hxx', '.inl', '.ipp',
         '.m', '.mm', '.ino', '.cs', '.java', '.glsl', '.vert', '.frag', '.hlsl'}
JS_LOADER = {'.js': 'js', '.mjs': 'js', '.cjs': 'js', '.jsx': 'jsx', '.ts': 'ts',
             '.mts': 'ts', '.cts': 'ts', '.tsx': 'tsx'}
PY_EXT = {'.py', '.pyw', '.pyi'}
SHELL_EXT = {'.sh', '.bash', '.zsh'}
PYGMENTS_FREEFORM = {'.lua': 'lua', '.php': 'php', '.rs': 'rust'}


class Mismatch(Exception):
    pass


def first_diff(old, new, what):
    """Raise at the first differing (line, value) pair of two token lists."""
    for i, (a, b) in enumerate(zip(old, new)):
        if a[1] != b[1]:
            raise Mismatch(f"{what} differs at old:{a[0]} new:{b[0]}: {a[1]!r} became {b[1]!r}")
    if len(old) != len(new):
        side, extra = ('old', old[len(new)]) if len(old) > len(new) else ('new', new[len(old)])
        raise Mismatch(f"{what}: {side} side has extra content from line {extra[0]}: {extra[1]!r}")


def comment_key(texts):
    # Reflowing a comment is fine; rewording or dropping one is not.
    return re.sub(r'[\s/*#]+', '', ''.join(texts))


def check_comments(old, new):
    a, b = comment_key(old), comment_key(new)
    if a != b:
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise Mismatch(
            f"comment text changed near {a[max(0, i - 30):i + 30]!r} "
            f"-> {b[max(0, i - 30):i + 30]!r}"
        )


# --- C family -------------------------------------------------------------

C_TOKEN = re.compile(r'''
    (?P<nl>\r?\n)
  | (?P<ws>[ \t\f\v\r]+|\\\r?\n)
  | (?P<lcom>//(?:\\\r?\n|[^\n])*)
  | (?P<bcom>/\*.*?\*/)
  | (?P<raw>(?:u8|u|U|L)?R"(?P<delim>[^ ()\\\t\n]{0,16})\(.*?\)(?P=delim)")
  | (?P<str>(?:u8|u|U|L|@)?"(?:\\.|[^"\\\n])*")
  | (?P<chr>(?:u8|u|U|L)?'(?:\\.|[^'\\\n])*')
  | (?P<num>\.?\d(?:[eEpP][+-]|[\w.])*)
  | (?P<id>[A-Za-z_$][\w$]*)
  | (?P<op>%:%:|\.\.\.|<<=|>>=|->\*|<=>|\#\#|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||
            \+=|-=|\*=|/=|%=|&=|\|=|\^=|::|\.\*|\S)
  | (?P<other>.)
''', re.X | re.S)


def c_tokens(src):
    code, comments = [], []
    line, at_line_start, in_directive = 1, True, False
    define_state = None  # tracks '#define NAME' so a function-like '(' can be told apart
    for m in C_TOKEN.finditer(src):
        kind, val = m.lastgroup, m.group()
        start_line = line
        line += val.count('\n')
        if kind == 'nl':
            if in_directive:
                code.append((start_line, '<end-directive>'))
                in_directive = False
            at_line_start = True
            continue
        if kind == 'ws':
            if define_state == 'name':
                define_state = None
            continue
        if kind in ('lcom', 'bcom'):
            comments.append(val)
            continue
        if at_line_start and val in ('#', '%:'):
            in_directive = True
            define_state = 'hash'
            code.append((start_line, '<directive>'))
            at_line_start = False
            continue
        at_line_start = False
        if define_state == 'hash':
            define_state = 'define' if val == 'define' else None
        elif define_state == 'define':
            define_state = 'name'
        elif define_state == 'name':
            if val == '(':
                code.append((start_line, '<function-like>'))
            define_state = None
        code.append((start_line, val))
    if in_directive:
        code.append((line, '<end-directive>'))
    return code, comments


def check_c(old, new, path):
    oc, ocom = c_tokens(old)
    nc, ncom = c_tokens(new)
    # A trailing comma before '}' can only end an initializer or enum, where it is inert.
    first_diff(drop_trailing_commas(oc, '}'), drop_trailing_commas(nc, '}'), 'code token')
    check_comments(ocom, ncom)
    return 'c-tokens'


# --- Python ---------------------------------------------------------------

def py_dump(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                body[0].value.value = inspect.cleandoc(body[0].value.value)
    return ast.dump(tree, include_attributes=False, indent=1)


def py_comments(src):
    return [t.string for t in tokenize.generate_tokens(io.StringIO(src).readline)
            if t.type == tokenize.COMMENT]


def check_python(old, new, path):
    try:
        a = py_dump(old)
    except SyntaxError:
        raise Mismatch("baseline does not parse; cannot verify")
    try:
        b = py_dump(new)
    except SyntaxError as e:
        raise Mismatch(f"new version does not parse: {e}")
    if a != b:
        diff = list(difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm='', n=2))[2:12]
        raise Mismatch("AST differs:\n      " + "\n      ".join(diff))
    check_comments(py_comments(old), py_comments(new))
    return 'python-ast'


# --- Pygments-based languages --------------------------------------------

def pyg_tokens(src, lexer_name, newline_outside_brackets=False):
    lexer = get_lexer_by_name(lexer_name, stripnl=False, ensurenl=False, stripall=False)
    code, comments = [], []
    line, depth, pending_nl = 1, 0, False
    for ttype, val in lexer.get_tokens(src):
        start_line = line
        line += val.count('\n')
        if (
            ttype in Token.Comment
            and ttype not in (Token.Comment.Preproc, Token.Comment.PreprocFile)
        ):
            comments.append(val)
            pending_nl = pending_nl or '\n' in val
            continue
        if not val.strip() and (ttype in Token.Text or ttype in Token.Whitespace):
            pending_nl = pending_nl or '\n' in val
            continue
        if newline_outside_brackets and pending_nl and depth == 0 and code:
            code.append((start_line, '<newline>'))
        pending_nl = False
        if ttype in Token.Punctuation or ttype in Token.Operator:
            depth += sum(val.count(c) for c in '([') - sum(val.count(c) for c in ')]')
            depth = max(depth, 0)
        code.append((start_line, val))
    return code, comments


def check_pygments(old, new, lexer_name, newline_outside_brackets=False):
    oc, ocom = pyg_tokens(old, lexer_name, newline_outside_brackets)
    nc, ncom = pyg_tokens(new, lexer_name, newline_outside_brackets)
    first_diff(oc, nc, 'code token')
    check_comments(ocom, ncom)


_esbuild = None


def esbuild_bin():
    global _esbuild
    if _esbuild is None:
        _esbuild = shutil.which('esbuild') or ''
        if not _esbuild and shutil.which('npx') and not os.environ.get('FMTCHECK_NO_ESBUILD'):
            r = subprocess.run(['npx', '--yes', '-p', 'esbuild', '-c', 'command -v esbuild'],
                               capture_output=True, text=True, timeout=300)
            _esbuild = r.stdout.strip() if r.returncode == 0 else ''
    return _esbuild


def esbuild_min(src, loader):
    r = subprocess.run([esbuild_bin(), f'--loader={loader}', '--minify', '--log-level=error',
                        '--charset=utf8', '--legal-comments=none'],
                       input=src, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise Mismatch(f"esbuild could not parse it: {r.stderr.strip()[:300]}")
    return r.stdout


def check_esbuild(old, new, loader):
    a = esbuild_min(old, loader)
    b = esbuild_min(new, loader)
    if a != b:
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise Mismatch(f"minified output differs (semantic change, e.g. ASI or JSX text): "
                       f"{a[max(0, i - 40):i + 40]!r} -> {b[max(0, i - 40):i + 40]!r}")


def drop_trailing_commas(tokens, closers):
    return [t for i, t in enumerate(tokens)
            if not (t[1] == ',' and i + 1 < len(tokens) and tokens[i + 1][1] in closers
                    and i > 0 and tokens[i - 1][1] != ',')]


def check_js(old, new, path):
    loader = JS_LOADER[os.path.splitext(path)[1].lower()]
    lexer = {'js': 'javascript', 'jsx': 'jsx', 'ts': 'typescript', 'tsx': 'tsx'}[loader]
    if esbuild_bin():
        oc, ocom = pyg_tokens(old, lexer)
        nc, ncom = pyg_tokens(new, lexer)
        check_comments(ocom, ncom)
        # esbuild strips types, so TypeScript also needs its tokens compared.
        if loader in ('ts', 'tsx'):
            first_diff(
                drop_trailing_commas(oc, ')]}>'), drop_trailing_commas(nc, ')]}>'), 'code token'
            )
        check_esbuild(old, new, loader)
        return 'esbuild-semantic'
    if loader in ('jsx', 'tsx'):
        raise Mismatch("JSX needs esbuild to verify (install it or let npx fetch it)")
    check_pygments(old, new, lexer, newline_outside_brackets=True)
    return 'js-tokens(newlines fixed)'


def css_presence(src):
    # Whitespace is a descendant combinator in selectors, so only its form may change.
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    src = re.sub(r'\s*([{};,])\s*', r'\1', src)
    return re.sub(r'\s+', ' ', src).strip()


def check_css(old, new, path):
    ocom = re.findall(r'/\*.*?\*/', old, re.S)
    ncom = re.findall(r'/\*.*?\*/', new, re.S)
    check_comments(ocom, ncom)
    if path.lower().endswith('.css') and esbuild_bin():
        check_esbuild(old, new, 'css')
        return 'css-esbuild'
    a, b = css_presence(old), css_presence(new)
    if a != b:
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise Mismatch(
            f"css differs near {a[max(0, i - 40):i + 40]!r} -> {b[max(0, i - 40):i + 40]!r}"
        )
    return 'css-presence'


def check_qml(old, new, path):
    check_pygments(old, new, 'qml', newline_outside_brackets=True)
    return 'qml-tokens(newlines fixed)'


# --- HTML -----------------------------------------------------------------

HTML_SEG = re.compile(r'(<(script|style|pre|textarea)\b[^>]*>)(.*?)(</\2\s*>)', re.I | re.S)
HTML_PART = re.compile(r'<!--.*?-->|<[^>]*>|[^<]+|<', re.S)
TAG_PART = re.compile(r'"[^"]*"|\'[^\']*\'|\s+|[^\s"\']+')


def html_markup_key(src):
    out = []
    for part in HTML_PART.findall(src):
        if part.startswith('<') and not part.startswith('<!--') and len(part) > 1:
            out.append(''.join(' ' if p.isspace() else p for p in TAG_PART.findall(part)))
        else:
            out.append(re.sub(r'\s+', ' ', part))
    return ''.join(out)


def html_segments(src):
    segs, pos = [], 0
    for m in HTML_SEG.finditer(src):
        segs.append(('markup', src[pos:m.start()]))
        segs.append(('open', m.group(1)))
        segs.append((m.group(2).lower(), m.group(3)))
        segs.append(('close', m.group(4)))
        pos = m.end()
    segs.append(('markup', src[pos:]))
    return segs


def check_html(old, new, path):
    a, b = html_segments(old), html_segments(new)
    if [k for k, _ in a] != [k for k, _ in b]:
        raise Mismatch("the set of <script>/<style>/<pre>/<textarea> blocks changed")
    modes = set()
    opener = ''
    # Concatenate the markup around blocks so whitespace moving across a block edge is judged
    # fairly.
    markup_a = ''.join(v if k in ('markup', 'open', 'close') else '\0' for k, v in a)
    markup_b = ''.join(v if k in ('markup', 'open', 'close') else '\0' for k, v in b)
    ka, kb = html_markup_key(markup_a), html_markup_key(markup_b)
    if ka != kb:
        i = next((i for i, (x, y) in enumerate(zip(ka, kb)) if x != y), min(len(ka), len(kb)))
        raise Mismatch(f"markup whitespace presence or text changed near "
                       f"{ka[max(0, i - 40):i + 40]!r} -> {kb[max(0, i - 40):i + 40]!r}")
    for (kind, va), (_, vb) in zip(a, b):
        if kind == 'open':
            opener = va.lower()
        if kind == 'script':
            stype = re.search(r'\btype\s*=\s*["\']?([^"\'\s>]+)', opener)
            stype = stype.group(1) if stype else 'text/javascript'
            if 'json' in stype:
                if json.loads(va or 'null') != json.loads(vb or 'null'):
                    raise Mismatch("inline JSON changed")
            elif stype in ('module', 'text/javascript', 'application/javascript'):
                modes.add(check_js(va, vb, 'inline.js'))
            elif va != vb:
                raise Mismatch(f"<script type={stype}> body changed; leave non-JS scripts alone")
        elif kind == 'style':
            modes.add(check_css(va, vb, 'inline.css'))
        elif kind in ('pre', 'textarea') and va != vb:
            raise Mismatch(f"<{kind}> content changed; whitespace there is visible")
    return 'html(' + ','.join(sorted(modes) or ['markup']) + ')'


# --- line-based languages -------------------------------------------------

HEREDOC = re.compile(r'(?<!<)<<(-?)\s*([\'"]?)([A-Za-z_][\w]*)\2')


def shell_key(src):
    out, heredocs = [], []
    for n, raw in enumerate(src.splitlines(), 1):
        if heredocs:
            out.append((n, raw))
            if (raw.lstrip('\t') if heredocs[0][0] else raw) == heredocs[0][1]:
                heredocs.pop(0)
            continue
        s = raw.strip()
        if raw.rstrip().endswith('\\') and raw != raw.rstrip():
            s = raw.lstrip()
        if s:
            out.append((n, s))
        if not s.startswith('#'):
            heredocs.extend((dash == '-', word) for dash, _, word in HEREDOC.findall(raw))
    return out


def check_shell(old, new, path):
    first_diff(
        shell_key(old), shell_key(new), 'shell line (only indentation and blank lines may change)'
    )
    return 'shell-lines'


def check_json(old, new, path):
    if json.loads(old) != json.loads(new):
        raise Mismatch("JSON value changed")
    return 'json-value'


def check_go(old, new, path):
    if not shutil.which('gofmt'):
        raise Mismatch("Go needs gofmt to verify")
    fmt = lambda s: subprocess.run(['gofmt'], input=s, capture_output=True, text=True).stdout
    if fmt(old) != fmt(new):
        raise Mismatch("gofmt canonical forms differ")
    return 'gofmt'


def check_freeform(old, new, path):
    check_pygments(old, new, PYGMENTS_FREEFORM[os.path.splitext(path)[1].lower()])
    return 'tokens'


def checker_for(path, text):
    ext = os.path.splitext(path)[1].lower()
    if ext in C_EXT:
        return check_c
    if ext in PY_EXT:
        return check_python
    if ext in JS_LOADER:
        return check_js
    if ext in ('.css', '.scss', '.less'):
        return check_css
    if ext in ('.html', '.htm'):
        return check_html
    if ext == '.qml':
        return check_qml
    if ext == '.json':
        return check_json
    if ext == '.go':
        return check_go
    if ext in PYGMENTS_FREEFORM:
        return check_freeform
    first = text.split('\n', 1)[0]
    if ext in SHELL_EXT or re.match(r'#!.*\b(ba|z|da|k)?sh\b', first):
        return check_shell
    if re.match(r'#!.*\bpython', first):
        return check_python
    if re.match(r'#!.*\bnode', first):
        return lambda o, n, p: check_js(o, n, p + '.js')
    return None


def check_file(path, old_bytes, new_bytes):
    if old_bytes == new_bytes:
        return None
    if (b'\r\n' in old_bytes) != (b'\r\n' in new_bytes):
        raise Mismatch("CRLF line endings added or removed")
    if old_bytes.startswith(b'\xef\xbb\xbf') != new_bytes.startswith(b'\xef\xbb\xbf'):
        raise Mismatch("UTF-8 BOM added or removed")
    try:
        old, new = old_bytes.decode('utf-8'), new_bytes.decode('utf-8')
    except UnicodeDecodeError:
        old, new = old_bytes.decode('latin-1'), new_bytes.decode('latin-1')
    old, new = old.lstrip('﻿'), new.lstrip('﻿')
    fn = checker_for(path, old)
    if fn is None:
        raise Mismatch(
            "unsupported file type; formatting cannot be verified, so leave it unchanged"
        )
    return fn(old, new, path)


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, check=True).stdout


def git_pairs(base, paths):
    root = git('rev-parse', '--show-toplevel').decode().strip()
    status = git('diff', '--name-status', '--no-renames', base, '--', *paths).decode().splitlines()
    untracked = git(
        'ls-files', '--others', '--exclude-standard', '--full-name', '--', *paths
    ).decode().splitlines()
    for row in status:
        flag, rel = row.split('\t', 1)
        if flag == 'M':
            yield (
                rel, git('show', f'{base}:{rel}'), open(os.path.join(root, rel), 'rb').read(), None
            )
        else:
            yield (
                rel, b'', b'', {'A': 'file added', 'D': 'file deleted'}.get(flag, f'status {flag}')
            )
    for rel in untracked:
        yield rel, b'', b'', 'new untracked file'


def walk(top):
    for dirpath, dirnames, filenames in os.walk(top):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'node_modules')]
        for f in filenames:
            yield os.path.relpath(os.path.join(dirpath, f), top)


def dir_pairs(base_dir, paths):
    for top in paths or ['.']:
        old_files = {
            os.path.normpath(os.path.join(top, r)) for r in walk(os.path.join(base_dir, top))
        }
        new_files = {os.path.normpath(os.path.join(top, r)) for r in walk(top)}
        for rel in sorted(old_files | new_files):
            if rel not in new_files:
                yield rel, b'', b'', 'file deleted'
            elif rel not in old_files:
                yield rel, b'', b'', 'file added'
            else:
                yield (
                    rel,
                    open(os.path.join(base_dir, rel), 'rb').read(),
                    open(rel, 'rb').read(),
                    None,
                )


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument('paths', nargs='*')
    ap.add_argument('--base', default='HEAD', help='git revision to compare against')
    ap.add_argument('--against', metavar='DIR', help='compare with a copied tree instead of git')
    ap.add_argument(
        '-q', '--quiet', action='store_true', help='print failures and the summary only'
    )
    args = ap.parse_args()

    if len(args.paths) == 2 and all(os.path.isfile(p) for p in args.paths) and not args.against:
        pairs = [
            (
                args.paths[1],
                open(args.paths[0], 'rb').read(),
                open(args.paths[1], 'rb').read(),
                None,
            )
        ]
    elif args.against:
        pairs = dir_pairs(args.against, args.paths)
    else:
        pairs = git_pairs(args.base, args.paths)

    ok = fail = 0
    for rel, old, new, problem in pairs:
        try:
            if problem:
                raise Mismatch(problem + "; formatting must not add or remove files")
            mode = check_file(rel, old, new)
            if mode is None:
                continue
            ok += 1
            if not args.quiet:
                print(f"OK    {rel}  [{mode}]")
        except Mismatch as e:
            fail += 1
            print(f"FAIL  {rel}: {e}")
        except Exception as e:
            fail += 1
            print(f"FAIL  {rel}: checker error {type(e).__name__}: {e}")
    print(f"\n{ok} verified, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
