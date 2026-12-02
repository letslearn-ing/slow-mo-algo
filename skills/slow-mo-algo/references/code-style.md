# Code style

**If the user names a style, a library (e.g. STL, `vector`, `collections`) or a language feature, follow the user and set `"style": "user"` in `verify`.** Everything below is the default when the user says nothing.

## 1. "Basic" code (all languages)

The default code is basic, so a beginner can follow every line:

- Allowed: variables, numbers, strings, arrays (fixed-size arrays in C++; plain lists/slices/arrays in other languages, used like arrays), `if`, loops, functions (including recursion), reading input and printing output.
- Small helpers are fine: `max`, `min`, `swap`, `abs` (in C++ they need `<algorithm>` / `<cstdlib>`; name the header in one sentence the first time).
- Not by default: containers and library algorithms beyond plain arrays (C++ `vector`, `map`, `set`, `queue`, `sort`…; Python `dict`, `set`, `deque`, `heapq`, `sorted`…; the same kinds in other languages), classes/structs, pointers, lambdas, generics, iterators, comprehensions.
- If the problem truly cannot be solved reasonably without one of them (e.g. a priority queue for Dijkstra on large graphs), use it, and add one sentence in the `code` section explaining what it does in plain words.
- Short, meaningful names: `n`, `m`, `a`, `f`, `dist`, `ans`, `cnt`. No comments in the code: the subtitles explain it.
- Reading input exactly as the problem gives it; printing exactly what the problem asks.

## 2. C++ (default language)

- Headers: write each header you use, in the order the code first needs it (`<iostream>` for `cin`/`cout`, `<string>` for `string`, `<algorithm>` for `max`/`min`/`swap`). Then `using namespace std;`.
- Global arrays and global variables, declared above `main`. Array size = the upper limit from the problem plus a little (limit `100000` → `100010`). Global arrays start at 0, which you may rely on and say so.
- `x = x + y` instead of `x += y` (also `-`, `*`); `i++` is fine.
- `cin >>` and `cout <<`; `endl` at the end of the output.
- `int` by default; `long long` when values can exceed about 2.1×10⁹, and say why in one sentence.
- `main` ends with `return 0;`.
- Layout: Google style (2-space indent, `{` on the same line, spaces around binary operators). `check.py` runs `clang-format` with `assets/google.clang-format`; format your file with it:
  `clang-format --style=file:<skill>/assets/google.clang-format -i solution.cpp`

```cpp
#include <iostream>
using namespace std;

int a[100010];
int n;
long long sum;

int main() {
  cin >> n;
  for (int i = 1; i <= n; i++) {
    cin >> a[i];
    sum = sum + a[i];
  }
  cout << sum << endl;
  return 0;
}
```

## 3. Other languages: Google style guides

| language | guide | notes |
|---|---|---|
| Python | Google Python Style Guide | 4-space indent; `snake_case`; a `main()` function and `if __name__ == "__main__":`; read with `input()` or `sys.stdin`; lists used as arrays (`f = [0] * (n + 1)`) |
| Go | Google Go Style Guide | `gofmt` layout (checked by `check.py` when `gofmt` exists); `bufio` reader + `fmt.Fscan` for input; slices used as arrays |
| Java | Google Java Style Guide | 2-space indent; one public class `Main`; `Scanner` (or `BufferedReader` for large input); arrays |
| JavaScript | Google JavaScript Style Guide | 2-space indent; `const`/`let`, never `var`; read all of stdin with `require('fs').readFileSync(0, 'utf8')`; arrays |
| TypeScript | Google TypeScript Style Guide | as JavaScript, with types on function parameters; runs with Node's type stripping (see INSTALL.md) |
| PHP | no Google guide | 4-space indent (PSR-12 layout); read with `fgets(STDIN)` / `fscanf`; arrays |

The same "basic" rules apply. Index from 1 when the walkthrough does (allocate `n + 1` and leave index 0 unused), or from 0 when that is more natural; walkthrough and code must agree (see the teaching rules, "Indexing").

## 4. Every program you write

- `solution.*`: the final code exactly as shown on screen.
- `brute.*`: the slowest obviously-correct way (try everything). Python is fine whatever `codeLang` is.
- `gen.*`: prints one random **small** input for the seed in `argv[1]`; small enough that `brute` finishes instantly, varied enough to hit edge cases (n = 1, equal values, no answer…).
- `trace.*`: prints the JSON of the values the walkthrough draws (see components.md §5).
- Code in `mistake` / `naive` steps is shown but not run; keep it short (a few lines) and consistent with the final style.
