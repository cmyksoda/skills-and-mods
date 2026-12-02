# Legibility rules, with examples

Every example below changes only layout and passes `fmtcheck.py`.

## One statement per line

```c
// before
static void sound(Game *g,int ch,int seq){
    if(g->sound_count<32){g->sound_channel[g->sound_count]=ch;g->sound_queue[g->sound_count++]=seq;}
}

// after
static void sound(Game *g, int ch, int seq) {
    if (g->sound_count < 32) {
        g->sound_channel[g->sound_count] = ch;
        g->sound_queue[g->sound_count++] = seq;
    }
}
```

A single short guard may stay on one line, because that is the idiom:
`if (!f) return;` or `if not data: return None`.

## Paragraphs inside functions

Separate the steps of a long function with single blank lines, the way
prose has paragraphs. Good seams to break at:

- after the guard clauses at the top;
- before and after a loop or a block that does one job;
- before the final `return` when the code above it is long;
- between a group of declarations and the code that uses them.

```python
# before
def export(rom, out):
    data = rom.read()
    if not data:
        raise ValueError("empty rom")
    slots = parse_slots(data)
    for s in slots:
        s.validate()
        s.normalise()
    header = build_header(slots)
    out.write(header)
    out.write(data)
    return len(header) + len(data)

# after
def export(rom, out):
    data = rom.read()
    if not data:
        raise ValueError("empty rom")

    slots = parse_slots(data)
    for s in slots:
        s.validate()
        s.normalise()

    header = build_header(slots)
    out.write(header)
    out.write(data)
    return len(header) + len(data)
```

Don't blank-line every statement, and don't split a three-line function.
One blank line inside a function is enough; between top-level definitions,
follow the language norm (two blank lines in Python, one elsewhere).

## Breaking long lines

Break at the outermost seam first, then indent the continuation one level
(or align it with the open bracket if the file already does that).

```js
// before
db.run("INSERT INTO users (username, data) VALUES (?, ?)", [username, JSON.stringify(data || {})], (err) => {

// after
db.run(
  "INSERT INTO users (username, data) VALUES (?, ?)",
  [username, JSON.stringify(data || {})],
  (err) => {
```

Long conditions break before the operator, one clause per line:

```c
if (p < SCENE + 0x10020
    || p >= g->heap
    || rd(g, p - 8) != BLOCK_MAGIC)
    return;
```

Long chains break before each `.`:

```js
const names = items
  .filter((i) => i.enabled)
  .map((i) => i.name)
  .join(", ");
```

Chained or nested ternaries go one branch per line:

```js
const label = n === 0
  ? "none"
  : n === 1
    ? "one"
    : "many";
```

A long string literal stays whole. Don't split it into concatenated
pieces unless the language makes adjacent literals one literal (C, C++,
or Python inside parentheses), and even then only at word boundaries.

## Tables

```c
// before
static const struct {const char *name;int id;} names[]={{"kyoro.ncl",3},{"kyoro_blue.ncl",5},{"kyoro_red.ncl",7},{"kyoro.nsc",22}};

// after
static const struct {
    const char *name;
    int id;
} names[] = {
    {"kyoro.ncl", 3},
    {"kyoro_blue.ncl", 5},
    {"kyoro_red.ncl", 7},
    {"kyoro.nsc", 22},
};
```

When entries are tiny (byte values, short pairs), several entries per line
in aligned columns read better than one per line. Use 8 or 16 per line for
byte tables.

## Comments

Trailing comments that make a line too long, or that sit on a line being
split, move onto their own line directly above, at the code's indentation:

```c
// before
uint32_t addr = base + slot * 0x40 + hdr->offset; // slots are 64 bytes; offset is relative to the slot

// after
// slots are 64 bytes; offset is relative to the slot
uint32_t addr = base + slot * 0x40 + hdr->offset;
```

Never edit the words. A comment that runs past the width may be re-wrapped
across lines at the same words, using the same comment style.

## Vertical alignment

Align only where it shows structure the eye should compare: a block of
`#define`s, a table, or a run of similar assignments. Don't hand-align
code that changes often, and don't break alignment the author built on
purpose.

## Things that look like formatting but aren't

These change tokens, so they are out of scope even if they would help:

- adding braces to a brace-less `if`, `for`, or `while` body;
- turning a ternary into `if`/`else`, or extracting a function;
- renaming, reordering includes or imports, or sorting anything;
- changing quote style or adding or removing semicolons (outside what
  esbuild proves equivalent);
- adding, removing, or rewording comments.

If something like this would be a real improvement, mention it in the
report as a suggestion instead.
