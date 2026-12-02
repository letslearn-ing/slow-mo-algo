/*! slow-mo-algo player · https://github.com/letslearn-ing/slow-mo-algo
 *
 * MIT License
 *
 * Copyright (c) 2026 LetsLearning
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 *
 * Bundled fonts in this page are not covered by the MIT License: Smiley Sans,
 * Noto Sans SC, Instrument Sans and JetBrains Mono, each under the SIL Open Font
 * License 1.1, embedded unmodified.
 */
/* slow-mo-algo player.
 * Plays precomputed beats (built by scripts/build.py). Each press of Space plays one
 * action (a few beats); a sentence can take several presses. P plays the rest of the
 * sentence by itself. The layout is fixed per scene: every component keeps the largest
 * size it has in that scene, so nothing shifts while values grow. The page keeps the same elements between beats,
 * so every change is animated: things glide to their new place (magic move), values
 * roll, cells and lines type in, paths draw, values fly. */
(function () {
  "use strict";
  var L = window.LESSON;
  var SECTION_NAMES = {
    zh: {problem: "题意", naive: "直接做法", derive: "推导", mistake: "常见错误", rule: "规律", code: "编写代码", test: "测试"},
    en: {problem: "Problem", naive: "First try", derive: "Step by step", mistake: "Common mistake", rule: "The rule", code: "Code", test: "Test"}
  };
  var UI = {
    zh: {hint: "空格 / → 下一个动作　← 退回　P 自动演完这一句", theme: "浅色", themeDark: "深色", start: "按空格或点击开始"},
    en: {hint: "Space / → next action   ← back   P play the rest of the sentence", theme: "Light", themeDark: "Dark", start: "Press Space or click to start"}
  };
  var lang = L.lang === "en" ? "en" : "zh";
  var KW = {
    cpp: "alignas auto bool break case char class const constexpr continue default delete do double else enum explicit extern false float for friend if inline int long namespace new nullptr operator private protected public return short signed sizeof static struct switch template this true typedef typename union unsigned using virtual void volatile while include define",
    python: "and as assert break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield",
    go: "break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var true false nil int int64 string bool byte rune float64",
    java: "abstract boolean break byte case catch char class const continue default do double else enum extends final finally float for if implements import instanceof int interface long new null package private protected public return short static super switch this throw throws true false try void while var String",
    js: "async await break case catch class const continue default delete do else export extends false finally for function if import in instanceof let new null of return super switch this throw true try typeof undefined var void while yield",
    ts: "async await break case catch class const continue default delete do else enum export extends false finally for function if implements import in instanceof interface let new null number of private public readonly return string boolean super switch this throw true try type typeof undefined var void while yield",
    php: "and array as break case class const continue default do echo else elseif endfor endforeach endif endwhile false for foreach function if include new null or print private public require return static switch true use var while"
  };
  var EASE_MOVE = "cubic-bezier(0.45, 0, 0.2, 1)";
  var EASE_OUT = "cubic-bezier(0.2, 0.8, 0.2, 1)";
  var EASE_SPRING = "cubic-bezier(0.34, 1.4, 0.64, 1)";

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function inlineCode(s) { return esc(s).replace(/`([^`]+)`/g, "<code>$1</code>"); }
  function show(v) { return v === null || v === undefined ? "" : String(v); }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }
  var SVGNS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function anim(e, frames, opts) {
    if (!e || !e.animate || !ANIM) return null;
    LONGEST = Math.max(LONGEST, (opts.delay || 0) + (opts.duration || 0));
    try { return e.animate(frames, opts); } catch (x) { return null; }
  }
  function later(fn, ms) { var t = setTimeout(fn, ms); timers.push(t); return t; }
  // Movement time follows the distance moved (canvas px): short moves are quick, long ones take longer.
  function moveMs(px) { return Math.round(Math.max(320, Math.min(1150, 300 + 0.55 * Math.abs(px)))); }
  var LONGEST = 0;   // end time (ms) of the longest animation started in the current beat

  function highlight(line, lng) {
    var kws = {};
    (KW[lng] || KW.cpp).split(" ").forEach(function (k) { kws[k] = 1; });
    var out = "", i = 0, n = line.length;
    var cmt = lng === "python" ? "#" : "//";
    while (i < n) {
      var ch = line[i];
      if (line.substr(i, cmt.length) === cmt && !(lng === "cpp" && /^\s*#/.test(line))) {
        out += '<span class="tk-cmt">' + esc(line.slice(i)) + "</span>"; break;
      }
      if (lng === "cpp" && ch === "#" && /^\s*$/.test(line.slice(0, i))) {
        var m0 = /^#\s*\w+/.exec(line.slice(i)) || ["#"];
        out += '<span class="tk-kw">' + esc(m0[0]) + "</span>"; i += m0[0].length; continue;
      }
      if (ch === '"' || ch === "'" || ch === "`") {
        var j = i + 1;
        while (j < n && line[j] !== ch) { if (line[j] === "\\") j++; j++; }
        out += '<span class="tk-str">' + esc(line.slice(i, j + 1)) + "</span>"; i = j + 1; continue;
      }
      if (/[0-9]/.test(ch)) {
        var m1 = /^[0-9][0-9_.xXa-fA-FlLuU]*/.exec(line.slice(i));
        out += '<span class="tk-num">' + esc(m1[0]) + "</span>"; i += m1[0].length; continue;
      }
      if (/[A-Za-z_$]/.test(ch)) {
        var m2 = /^[A-Za-z_$][A-Za-z0-9_$]*/.exec(line.slice(i));
        out += '<span class="' + (kws[m2[0]] ? "tk-kw" : "tk-id") + '">' + esc(m2[0]) + "</span>"; i += m2[0].length; continue;
      }
      if (/\s/.test(ch)) { out += ch; i++; continue; }
      out += '<span class="tk-p">' + esc(ch) + "</span>"; i++;
    }
    return out;
  }

  // ---------- global drawing state ----------
  var nodes = {};          // cid -> root element
  var slots = {};
  var canvas, ghosts, overlay;
  var ANIM = false;        // true while a beat is being animated
  var noRoll = {};         // "cid|key" of values that arrive by flying
  var timers = [];
  function markClass(m) { return m ? " is-" + m : ""; }
  function scaleOf() { var r = canvas.getBoundingClientRect(); return {s: r.width / 1920, x: r.left, y: r.top}; }
  function toCanvas(r) {
    var c = scaleOf();
    return {x: (r.left - c.x) / c.s, y: (r.top - c.y) / c.s, w: r.width / c.s, h: r.height / c.s};
  }

  // A value holder (.vh) shows its text in an inner span; changes roll like an odometer.
  function holder(cls) { var h = el("div", "vh " + cls); h.appendChild(el("span", "v")); h._t = ""; return h; }
  function setVal(h, text, rollKey) {
    text = show(text);
    if (h._t === text) return;
    var old = h._t;
    h._t = text;
    var v = h.querySelector(".v");
    v.innerHTML = inlineCode(text);
    if (!ANIM || noRoll[rollKey]) return;
    if (old !== "") {
      var g = el("span", "v old", inlineCode(old));
      h.appendChild(g);
      var a = anim(g, [{transform: "translateY(0)", opacity: 1}, {transform: "translateY(-70%)", opacity: 0}], {duration: 420, easing: EASE_OUT, fill: "forwards"});
      if (a) a.onfinish = function () { g.remove(); }; else g.remove();
    }
    if (text !== "") anim(v, [{transform: "translateY(70%)", opacity: 0}, {transform: "none", opacity: 1}], {duration: 460, easing: EASE_OUT});
  }

  function sizeFor(count, maxW, maxCell) {
    var w = Math.floor((maxW - (count - 1) * 6) / Math.max(count, 1));
    return Math.max(34, Math.min(maxCell, w));
  }
  function addLabel(root, c) {
    var lb = root.querySelector(":scope > .clabel");
    if (c.label) {
      if (!lb) { lb = el("div", "clabel"); root.insertBefore(lb, root.firstChild); }
      lb.innerHTML = inlineCode(c.label);
    } else if (lb) lb.remove();
  }

  // ---------- array / string ----------
  function buildCells() { var r = el("div", "comp"); var row = el("div", "cells"); r.appendChild(row); return r; }
  function updateCells(root, c, cid) {
    addLabel(root, c);
    var row = root.querySelector(".cells");
    var n = c.values.length;
    var cw = sizeFor(Math.max(n, 1), c.slot === "side" ? 900 : 1700, 84);
    row.style.setProperty("--cw", cw + "px");
    row.style.setProperty("--cf", Math.round(cw * 0.42) + "px");
    var have = {};
    Array.prototype.forEach.call(row.querySelectorAll(":scope > .cellwrap"), function (w) { have[w.dataset.fid] = w; });
    var want = {};
    c.ids.forEach(function (fid) { want[fid] = 1; });
    Object.keys(have).forEach(function (fid) { if (!want[fid]) { exitGhost(have[fid]); have[fid].remove(); } });
    var prevEl = null;
    c.ids.forEach(function (fid, i) {
      var w = have[fid], fresh = false;
      if (!w) {
        w = el("div", "cellwrap"); w.dataset.fid = fid;
        w.appendChild(el("div", "idx"));
        w.appendChild(holder("cell"));
        fresh = true;
      }
      var want = prevEl ? prevEl.nextSibling : row.firstChild;
      if (want !== w) row.insertBefore(w, want);
      prevEl = w;
      var idx = w.querySelector(".idx");
      idx.textContent = c.showIndex === false ? "" : String(i + (c.base || 0));
      idx.style.display = c.showIndex === false ? "none" : "";
      var cell = w.querySelector(".cell");
      cell.dataset.key = String(i);
      var v = c.values[i];
      setVal(cell, v, cid + "|" + i);
      cell.className = "vh cell" + (v === null || v === undefined ? " empty" : "") + markClass(c.marks[String(i)]);
      if (fresh && ANIM && !root.classList.contains("hidden") && root._shown) {
        anim(w, [{opacity: 0, transform: "translateY(-30px) scale(0.6)"}, {opacity: 1, transform: "none"}], {duration: 500, easing: EASE_SPRING});
      }
    });
    // pointers: one element per name, gliding under the cells
    var ptrBox = row.querySelector(":scope > .ptrlayer");
    if (!ptrBox) { ptrBox = el("div", "ptrlayer"); row.appendChild(ptrBox); }
    var ps = {};
    Array.prototype.forEach.call(ptrBox.children, function (p) { ps[p.dataset.name] = p; });
    var names = Object.keys(c.pointers || {}).sort();
    var stack = {};
    Object.keys(ps).forEach(function (nm) { if (!(nm in c.pointers)) ps[nm].remove(); });
    names.forEach(function (nm) {
      var i = c.pointers[nm];
      var p = ps[nm], fresh = false;
      if (!p) { p = el("div", "ptr", "<b>▲</b><span>" + esc(nm) + "</span>"); p.dataset.name = nm; ptrBox.appendChild(p); fresh = true; }
      var w = row.querySelector('.cellwrap[data-fid="' + c.ids[i] + '"]');
      p._cell = w;
      p._level = stack[i] = (stack[i] || 0) + 1;
      p._fresh = fresh;
    });
    row._placePtrs = function () {
      Array.prototype.forEach.call(ptrBox.children, function (p) {
        if (!p._cell) return;
        var nl = p._cell.offsetLeft + p._cell.offsetWidth / 2, ol = parseFloat(p.style.left);
        var ms = isNaN(ol) ? 0 : moveMs(nl - ol);
        p.style.transitionDuration = ms + "ms, 400ms";
        if (ANIM && ms && Math.abs(nl - ol) > 1) LONGEST = Math.max(LONGEST, ms);
        p.style.left = nl + "px";
        p.style.top = ((p._level - 1) * 44) + "px";
        if (p._fresh && ANIM) anim(p, [{opacity: 0, transform: "translate(-50%, 14px)"}, {opacity: 1, transform: "translate(-50%, 0)"}], {duration: 380, easing: EASE_OUT});
        p._fresh = false;
      });
    };
    row.classList.toggle("has-ptr", names.length > 0);
  }

  // ---------- grid ----------
  function buildGrid(c) {
    var root = el("div", "comp");
    var rows = c.values.length, cols = c.values[0].length;
    var cw = sizeFor(cols + (c.rowHeaders ? 1 : 0), c.slot === "side" ? 900 : 1600, 80);
    var ch = Math.max(30, Math.min(64, Math.floor((c.slot === "top" ? 300 : 640) / (rows + 1)) - 6));
    var t = el("table", "gridt");
    t.style.setProperty("--cw", cw + "px");
    t.style.setProperty("--ch", ch + "px");
    t.style.setProperty("--cf", Math.round(Math.min(cw, ch) * 0.5) + "px");
    if (c.colHeaders) {
      var tr0 = el("tr");
      if (c.rowHeaders) tr0.appendChild(el("th"));
      c.colHeaders.forEach(function (h) { tr0.appendChild(el("th", "", inlineCode(show(h)))); });
      t.appendChild(tr0);
    }
    for (var r = 0; r < rows; r++) {
      var tr = el("tr");
      if (c.rowHeaders) tr.appendChild(el("th", "", inlineCode(show(c.rowHeaders[r]))));
      for (var k = 0; k < cols; k++) {
        var td = el("td"), cell = holder("cell");
        cell.dataset.key = r + "," + k;
        td.appendChild(cell); tr.appendChild(td);
      }
      t.appendChild(tr);
    }
    root.appendChild(t);
    return root;
  }
  function updateGrid(root, c, cid) {
    addLabel(root, c);
    root.querySelectorAll(".cell").forEach(function (cell) {
      var p = cell.dataset.key.split(",");
      var v = c.values[+p[0]][+p[1]];
      setVal(cell, v, cid + "|" + cell.dataset.key);
      cell.className = "vh cell" + (v === null || v === undefined ? " empty" : "") + markClass(c.marks[cell.dataset.key]);
    });
  }

  // ---------- graph / tree ----------
  function graphGeom(c) {
    var W = c.width || (c.slot === "side" ? 820 : 1100), H = c.height || 560;
    var pos = {};
    c.nodes.forEach(function (nd) { pos[nd.id] = [40 + (W - 80) * nd.x / 100, 50 + (H - 100) * nd.y / 100]; });
    return {W: W, H: H, R: 30, pos: pos};
  }
  function buildGraph(c, cid) {
    var root = el("div", "comp graph");
    var G = graphGeom(c), R = G.R, pos = G.pos;
    var s = svg("svg", {width: G.W, height: G.H, viewBox: "0 0 " + G.W + " " + G.H});
    var defs = svg("defs", {});
    var mk = svg("marker", {id: "ah-" + cid, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse"});
    mk.appendChild(svg("path", {d: "M0,0 L10,5 L0,10 z", "class": "arrowhead"}));
    defs.appendChild(mk); s.appendChild(defs);
    var ge = svg("g", {"class": "edges"}), gp = svg("g", {"class": "paths"}), gn = svg("g", {"class": "nodes"}), gw = svg("g", {"class": "walkers"});
    c.edges.forEach(function (e) {
      var a = pos[e.from], b = pos[e.to];
      var g = svg("g", {"class": "gedge"}); g.dataset.key = "e:" + e.from + "-" + e.to;
      var dx = b[0] - a[0], dy = b[1] - a[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
      var ux = dx / len, uy = dy / len;
      var directed = e.directed !== undefined ? e.directed : c.directed;
      var ln = svg("line", {x1: a[0] + ux * R, y1: a[1] + uy * R, x2: b[0] - ux * (R + (directed ? 4 : 0)), y2: b[1] - uy * (R + (directed ? 4 : 0))});
      if (directed) ln.setAttribute("marker-end", "url(#ah-" + cid + ")");
      g.appendChild(ln);
      if (e.w !== undefined && e.w !== null && e.w !== "") {
        var mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, txt = String(e.w);
        var bw = 16 + txt.length * 14;
        g.appendChild(svg("rect", {x: mx - bw / 2, y: my - 17, width: bw, height: 34, rx: 8, "class": "elbg"}));
        var t = svg("text", {x: mx, y: my + 8, "text-anchor": "middle", "class": "elabel"});
        t.textContent = txt; g.appendChild(t);
      }
      ge.appendChild(g);
    });
    c.nodes.forEach(function (nd) {
      var p = pos[nd.id];
      var g = svg("g", {"class": "gnode"}); g.dataset.key = "n:" + nd.id;
      g.appendChild(svg("circle", {cx: p[0], cy: p[1], r: R}));
      var t = svg("text", {x: p[0], y: p[1], "class": "nlabel"}); t.textContent = nd.label; g.appendChild(t);
      var note = svg("text", {x: p[0], y: p[1] - R - 12, "class": "nnote"}); g.appendChild(note);
      gn.appendChild(g);
    });
    s.appendChild(gp); s.appendChild(ge); s.appendChild(gn); s.appendChild(gw);
    root.appendChild(s);
    root._geom = G;
    return root;
  }
  function pathD(G, ids) {
    var pts = ids.map(function (id) { return G.pos[id]; });
    var d = "";
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i];
      if (i === 0 || i === pts.length - 1) {
        var q = pts[i === 0 ? 1 : i - 1];
        var dx = q[0] - p[0], dy = q[1] - p[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
        p = [p[0] + dx / len * (G.R + 4), p[1] + dy / len * (G.R + 4)];
      }
      d += (i ? " L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1);
    }
    return d;
  }
  function updateGraph(root, c) {
    addLabel(root, c);
    root.querySelectorAll(".gedge").forEach(function (g) { g.setAttribute("class", "gedge" + markClass(c.marks[g.dataset.key])); });
    root.querySelectorAll(".gnode").forEach(function (g) {
      g.setAttribute("class", "gnode" + markClass(c.marks[g.dataset.key]));
      var note = g.querySelector(".nnote"), txt = show(c.notes[g.dataset.key.slice(2)]);
      if (note.textContent !== txt) {
        note.textContent = txt;
        if (ANIM && txt) anim(note, [{opacity: 0, transform: "translateY(10px)"}, {opacity: 1, transform: "none"}], {duration: 420, easing: EASE_OUT});
      }
    });
    var gp = root.querySelector(".paths"), have = {};
    Array.prototype.forEach.call(gp.children, function (p) { have[p.dataset.name] = p; });
    var want = {};
    (c.paths || []).forEach(function (p) {
      want[p.name] = 1;
      var e = have[p.name];
      if (!e) {
        e = svg("path", {d: pathD(root._geom, p.nodes)}); e.dataset.name = p.name; gp.appendChild(e);
        e._fresh = true;
      }
      e.setAttribute("class", "gpath is-" + p.mark);
    });
    Object.keys(have).forEach(function (nm) {
      if (want[nm]) return;
      var e = have[nm];
      var a = anim(e, [{opacity: 1}, {opacity: 0}], {duration: 380, fill: "forwards"});
      if (a) a.onfinish = function () { e.remove(); }; else e.remove();
    });
  }

  // ---------- vars, list ----------
  function buildVars() { var r = el("div", "comp"); r.appendChild(el("div", "vars")); return r; }
  function updateVars(root, c, cid) {
    addLabel(root, c);
    var box = root.querySelector(".vars");
    var have = {};
    Array.prototype.forEach.call(box.children, function (v) { have[v.dataset.key] = v; });
    c.items.forEach(function (it) {
      var v = have[it[0]];
      if (!v) {
        v = el("div", "var"); v.dataset.key = it[0];
        v.appendChild(el("span", "vn", esc(it[0])));
        v.appendChild(holder("vv"));
        box.appendChild(v);
      }
      v.className = "var" + markClass(c.marks[it[0]]);
      setVal(v.querySelector(".vv"), it[1], cid + "|" + it[0]);
    });
  }
  function buildList() { var r = el("div", "comp"); r.appendChild(el("div", "rows")); return r; }
  function updateList(root, c, cid) {
    addLabel(root, c);
    var box = root.querySelector(".rows");
    var have = {};
    Array.prototype.forEach.call(box.children, function (r) { have[r.dataset.head] = r; });
    c.rows.forEach(function (r) {
      var row = have[r.head], fresh = !row;
      if (!row) {
        row = el("div", "row"); row.dataset.head = r.head;
        var h = el("div", "rhead", esc(r.head)); h.dataset.key = r.head + "#h"; row.appendChild(h);
        box.appendChild(row);
        if (ANIM && root._shown) anim(row, [{opacity: 0, transform: "translateX(-20px)"}, {opacity: 1, transform: "none"}], {duration: 420, easing: EASE_OUT});
      }
      row.querySelector(".rhead").className = "rhead" + markClass(c.marks[r.head + "#h"]);
      var cells = row.querySelectorAll(".cell");
      for (var k = r.items.length; k < cells.length; k++) cells[k].remove();
      r.items.forEach(function (x, k) {
        var cell = cells[k];
        if (!cell) {
          cell = holder("cell"); cell.dataset.key = r.head + "#" + k; row.appendChild(cell);
          if (ANIM && root._shown && !fresh) anim(cell, [{opacity: 0, transform: "translateX(-24px) scale(0.7)"}, {opacity: 1, transform: "none"}], {duration: 460, delay: 0, easing: EASE_SPRING});
        }
        setVal(cell, x, cid + "|" + r.head + "#" + k);
        cell.className = "vh cell" + markClass(c.marks[r.head + "#" + k]);
      });
    });
  }

  // ---------- formula ----------
  function buildFormula(c) { var r = el("div", "comp formula" + (c.mono !== false ? " mono" : "") + (c.calc ? " calc" : "")); return r; }
  function updateFormula(root, c, cid) {
    var lb = root.querySelector(":scope > .clabel");
    if (c.calc) {
      if (c.label && !lb) { lb = el("div", "clabel"); root.insertBefore(lb, root.firstChild); }
      if (lb) { lb.innerHTML = inlineCode(c.label || ""); lb.style.display = c.label ? "" : "none"; }
    }
    var parts = root.querySelectorAll(":scope > .part");
    for (var k = c.parts.length; k < parts.length; k++) parts[k].remove();
    c.parts.forEach(function (p, i) {
      var s = parts[i];
      if (!s) { s = holder("part"); s.dataset.key = String(i); root.appendChild(s); }
      setVal(s, p, cid + "|" + i);
      s.className = "vh part" + markClass(c.marks[String(i)]);
    });
  }

  // ---------- card, code, term ----------
  function buildCard() { var r = el("div", "comp card"); r.appendChild(el("div", "ctitle")); r.appendChild(el("div", "cbody")); return r; }
  // card text; pieces of it can be marked: white = an underline drawn left to right, pink = pink words
  function updateCard(root, c) {
    root.querySelector(".ctitle").innerHTML = inlineCode(c.title || "");
    root.querySelector(".ctitle").style.display = c.title ? "" : "none";
    var b = root.querySelector(".cbody");
    var text = String(c.text);
    var keys = Object.keys(c.marks).filter(function (k) { return k.indexOf("t:") === 0; });
    var known = b._keys || [];
    keys.forEach(function (k) { if (known.indexOf(k) < 0) known.push(k); });
    known = known.filter(function (k) { return text.indexOf(k.slice(2)) >= 0; });
    var sig = text + "\u0000" + known.join("\u0000");
    if (b._sig !== sig) {
      var textChanged = b._t !== undefined && b._t !== text;
      var before = {};
      Array.prototype.forEach.call(b.querySelectorAll(".tm"), function (e) { before[e.dataset.key] = e.className; });
      // wrap each marked piece (first place it occurs, no overlaps) in a span
      var spans = [];
      known.forEach(function (k) {
        var piece = k.slice(2), at = text.indexOf(piece);
        if (at >= 0 && !spans.some(function (q) { return at < q[1] && at + piece.length > q[0]; })) spans.push([at, at + piece.length, k]);
      });
      spans.sort(function (x, y) { return x[0] - y[0]; });
      var html = "", pos = 0;
      spans.forEach(function (q) {
        html += inlineCode(text.slice(pos, q[0])) + '<span class="tm" data-key="' + esc(q[2]).replace(/"/g, "&quot;") + '">' + inlineCode(text.slice(q[0], q[1])) + "</span>";
        pos = q[1];
      });
      b.innerHTML = html + inlineCode(text.slice(pos));
      // marks that were already there stay drawn (no new animation)
      Array.prototype.forEach.call(b.querySelectorAll(".tm"), function (e) {
        if (before[e.dataset.key]) { e.style.transition = "none"; e.className = before[e.dataset.key]; void e.offsetWidth; e.style.transition = ""; }
      });
      if (textChanged && ANIM) anim(b, [{opacity: 0}, {opacity: 1}], {duration: 450});
      b._t = text; b._sig = sig; b._keys = known;
      void b.offsetWidth;
    }
    Array.prototype.forEach.call(b.querySelectorAll(".tm"), function (e) {
      var cls = "tm" + markClass(c.marks[e.dataset.key]);
      if (e.className === cls) return;
      var ms = moveMs(e.offsetWidth * 1.2);
      e.style.transitionDuration = ANIM ? ms + "ms" : "0ms";
      if (ANIM && /is-(white|green)/.test(cls)) LONGEST = Math.max(LONGEST, ms);
      e.className = cls;
    });
  }
  function buildCode() { var r = el("div", "comp"); r.appendChild(el("div", "code")); return r; }
  function updateCode(root, c) {
    addLabel(root, c);
    var box = root.querySelector(".code");
    var have = {};
    Array.prototype.forEach.call(box.children, function (d) { have[d.dataset.lid] = d; });
    var want = {};
    c.lines.forEach(function (l) { want[l.id] = 1; });
    Object.keys(have).forEach(function (lid) {
      if (want[lid]) return;
      if (ANIM && root._shown) exitGhost(have[lid]);
      have[lid].remove();
    });
    var prevEl = null;
    root._typed = [];
    c.lines.forEach(function (l, i) {
      var n = i + 1;
      var d = have[l.id];
      if (!d) {
        if (root._shown) root._typed.push(i);
        d = el("div", "ln", '<span class="no"></span><span class="tx">' + (highlight(l.text, c.lang) || " ") + "</span>");
        d.dataset.lid = l.id;
      }
      var w = prevEl ? prevEl.nextSibling : box.firstChild;
      if (w !== d) box.insertBefore(d, w);
      prevEl = d;
      d.querySelector(".no").textContent = n;
      d.dataset.key = "L" + n;
      var cls = "ln";
      if (c.hl && n >= c.hl[0] && n <= c.hl[1]) cls += " hl";
      if (c.faded && n >= c.faded[0] && n <= c.faded[1]) cls += " faded";
      d.className = cls;
    });
  }
  function buildTerm() { return el("div", "comp term"); }
  function updateTerm(root, c) {
    var ds = root.querySelectorAll(":scope > div");
    for (var k = c.lines.length; k < ds.length; k++) ds[k].remove();
    c.lines.forEach(function (l, i) {
      var d = ds[i];
      if (!d) { d = el("div"); root.appendChild(d); }
      d.className = l.kind === "in" ? "in" : "out";
      if (d.textContent !== l.text) d.innerHTML = '<span class="tx">' + (esc(l.text) || " ") + "</span>";
    });
    root.classList.toggle("empty", !c.lines.length);
  }

  var KIND = {
    array: [buildCells, updateCells], string: [buildCells, updateCells], grid: [buildGrid, updateGrid],
    graph: [buildGraph, updateGraph], tree: [buildGraph, updateGraph], vars: [buildVars, updateVars],
    list: [buildList, updateList], formula: [buildFormula, updateFormula], card: [buildCard, updateCard],
    code: [buildCode, updateCode], term: [buildTerm, updateTerm]
  };

  // ---------- ghosts (things leaving) ----------
  function exitGhost(e) {
    if (!ANIM || !e || !e.isConnected || !e.offsetWidth) return;
    var r = toCanvas(e.getBoundingClientRect());
    var g = e.cloneNode(true);
    g.classList.add("ghost");
    g.style.left = r.x + "px"; g.style.top = r.y + "px";
    g.style.width = e.offsetWidth + "px"; g.style.height = e.offsetHeight + "px";
    var k = r.w / (e.offsetWidth || 1);
    g.style.transform = "scale(" + k + ")";
    ghosts.appendChild(g);
    var a = anim(g, [{opacity: 1, transform: "scale(" + k + ")"}, {opacity: 0, transform: "translateY(-10px) scale(" + (k * 0.94) + ")"}], {duration: 420, easing: EASE_OUT, fill: "forwards"});
    if (a) a.onfinish = function () { g.remove(); }; else g.remove();
  }

  // ---------- render ----------
  function measure() {
    var m = {comps: {}, items: {}};
    L.order.forEach(function (cid) {
      var r = nodes[cid];
      if (!r || r.classList.contains("hidden") || r.classList.contains("reserved") || !r.isConnected) return;
      m.comps[cid] = r.getBoundingClientRect();
      r.querySelectorAll("[data-fid], [data-lid]").forEach(function (it) {
        m.items[cid + "|" + (it.dataset.fid || it.dataset.lid)] = {r: it.getBoundingClientRect(), p: m.comps[cid]};
      });
    });
    return m;
  }
  function flip(before) {
    L.order.forEach(function (cid) {
      var r = nodes[cid];
      if (!r || r.classList.contains("hidden") || r.classList.contains("reserved")) return;
      var nb = r.getBoundingClientRect();
      var ob = before.comps[cid];
      var k = nb.width / (r.offsetWidth || 1);  // screen px per local px
      if (ob && k) {
        var dx = (ob.left - nb.left) / k, dy = (ob.top - nb.top) / k;
        var sx = ob.width / (nb.width || 1), sy = ob.height / (nb.height || 1);
        if (Math.abs(dx) > 1 || Math.abs(dy) > 1 || Math.abs(sx - 1) > 0.01 || Math.abs(sy - 1) > 0.01) {
          if (Math.abs(sx - sy) < 0.08) sy = sx;
          var cs = scaleOf().s || 1;
          var dist = Math.max(Math.hypot(ob.left - nb.left, ob.top - nb.top), Math.abs(ob.width - nb.width), Math.abs(ob.height - nb.height)) / cs;
          anim(r, [{transformOrigin: "0 0", transform: "translate(" + dx + "px," + dy + "px) scale(" + sx + "," + sy + ")"},
                   {transformOrigin: "0 0", transform: "none"}], {duration: moveMs(dist), easing: EASE_MOVE});
        }
      }
      if (!ob) return;
      r.querySelectorAll("[data-fid], [data-lid]").forEach(function (it) {
        var o = before.items[cid + "|" + (it.dataset.fid || it.dataset.lid)];
        if (!o) return;
        var ni = it.getBoundingClientRect();
        var ddx = ((o.r.left - o.p.left) - (ni.left - nb.left)) / k;
        var ddy = ((o.r.top - o.p.top) - (ni.top - nb.top)) / k;
        if (Math.abs(ddx) > 1 || Math.abs(ddy) > 1)
          anim(it, [{transform: "translate(" + ddx + "px," + ddy + "px)"}, {transform: "none"}], {duration: moveMs(Math.hypot(ddx, ddy) * k / (scaleOf().s || 1)), easing: EASE_MOVE});
      });
    });
  }

  function enterAnim(cid, per) {
    var r = nodes[cid], c = curState[cid];
    anim(r, [{opacity: 0, transform: "translateY(18px) scale(0.97)"}, {opacity: 1, transform: "none"}], {duration: 520, easing: EASE_OUT});
    if (per === undefined) per = 0.05;
    var items = [];
    if (c.type === "array" || c.type === "string") items = r.querySelectorAll(".cellwrap");
    else if (c.type === "grid") items = r.querySelectorAll(".gridt td .cell");
    else if (c.type === "formula") items = r.querySelectorAll(":scope > .part");
    else if (c.type === "code") items = r.querySelectorAll(".ln");
    else if (c.type === "list") items = r.querySelectorAll(".row");
    else if (c.type === "vars") items = r.querySelectorAll(".var");
    var n = items.length;
    if (c.type === "graph" || c.type === "tree") {
      var ns = r.querySelectorAll(".gnode"), es = r.querySelectorAll(".gedge");
      var p = Math.min(per, 1.5 / Math.max(ns.length, 1)) * 1000;
      ns.forEach(function (g, i) {
        anim(g, [{opacity: 0, transform: "scale(0.4)"}, {opacity: 1, transform: "none"}], {duration: 420, delay: i * p, easing: EASE_SPRING, fill: "backwards"});
      });
      var t0 = ns.length * p;
      var pe = Math.min(per, 1.5 / Math.max(es.length, 1)) * 1000;
      es.forEach(function (g, i) {
        var ln = g.querySelector("line"); if (!ln) return;
        var len = ln.getTotalLength ? ln.getTotalLength() : 200;
        anim(ln, [{strokeDasharray: len, strokeDashoffset: len}, {strokeDasharray: len, strokeDashoffset: 0}], {duration: 420, delay: t0 + i * pe, easing: EASE_OUT, fill: "backwards"});
        var rest = g.querySelectorAll("rect, text");
        rest.forEach(function (x) { anim(x, [{opacity: 0}, {opacity: 1}], {duration: 300, delay: t0 + i * pe + 300, fill: "backwards"}); });
      });
      return;
    }
    if (!n) return;
    var pp = Math.min(per, 3 / n) * 1000;
    Array.prototype.forEach.call(items, function (it, i) {
      var from = c.type === "formula" ? "translateY(12px)" : (c.type === "code" ? "translateX(-8px)" : "translateY(-16px) scale(0.85)");
      anim(it, [{opacity: 0, transform: from}, {opacity: 1, transform: "none"}], {duration: 420, delay: i * pp, easing: EASE_OUT, fill: "backwards"});
    });
  }

  var curState = null;
  var MEASURING = false;
  var CUR_SC = null;      // scene being drawn (its column shares)
  var GROW = 1.3;         // the larger golden share may enlarge its content up to this  // true while sizes are measured (no reserved sizes, no zoom)
  var RES = null;         // reserved sizes of the current scene: {cid: {w, h}}
  function render(state, animate, fx, sc) {
    ANIM = !!animate && !MEASURING;
    RES = MEASURING || !sc ? null : (sc.res || null);
    // columns: the slot with more animation in this scene gets the larger golden-ratio share
    var cols = sc && sc.cols ? sc.cols : "minmax(0, 1fr) minmax(0, 1fr)";
    CUR_SC = sc || null;
    noRoll = {};
    (fx || []).forEach(function (f) { if (f.kind === "fly") noRoll[f.to[0] + "|" + f.to[1]] = 1; });
    var before = ANIM ? measure() : null;
    var prev = curState;
    curState = state;
    var entering = [];
    L.order.forEach(function (cid) {
      var c = state[cid];
      if (c.type === "overlay") return;
      if (!nodes[cid]) {
        var fresh = KIND[c.type][0](c, cid);
        fresh.dataset.cid = cid;
        fresh.classList.add("hidden");
        nodes[cid] = fresh;
        slots[c.slot].appendChild(fresh);
      }
      var root = nodes[cid];
      var wasHidden = root.classList.contains("hidden") || root.classList.contains("reserved");
      if (c.hidden && !wasHidden && ANIM) exitGhost(root);
      if (c.type === "grid" && root._sig && root._sig !== c.values.length + "x" + c.values[0].length) {
        var nr = KIND[c.type][0](c, cid); nr.dataset.cid = cid; root.replaceWith(nr); nodes[cid] = root = nr;
      }
      root._sig = c.type === "grid" ? c.values.length + "x" + c.values[0].length : "";
      // keep the scene's largest size; a component that shows later in this scene keeps its room
      var rv = RES && RES[cid];
      var reserve = !!(c.hidden && rv);
      root.classList.toggle("hidden", !!c.hidden && !reserve);
      root.classList.toggle("reserved", reserve);
      root.classList.toggle("res", !!rv);
      root.style.minWidth = rv ? rv.w + "px" : "";
      root.style.minHeight = rv && c.type !== "code" ? rv.h + "px" : "";
      root.style.width = reserve ? rv.w + "px" : "";
      root.style.height = reserve ? rv.h + "px" : "";
      if (!c.hidden) {
        if (root._c !== c || ANIM) KIND[c.type][1](root, c, cid);
        root._c = c;
        if (wasHidden) { entering.push(cid); }
        root._shown = true;
      } else {
        root._shown = false;
      }
      root.classList.toggle("is-dim", c.marks["*"] === "dim");
    });
    // slot membership and order (only touch the DOM when it changed)
    ["top", "main", "side"].forEach(function (s) {
      var want = L.order.filter(function (cid) { return nodes[cid] && state[cid].slot === s; }).map(function (cid) { return nodes[cid]; });
      var cur = Array.prototype.slice.call(slots[s].children);
      var same = want.length === cur.length && want.every(function (e, i) { return cur[i] === e; });
      if (!same) want.forEach(function (e) { slots[s].appendChild(e); });
    });
    var anySide = L.order.some(function (cid) { return state[cid].slot === "side" && (!state[cid].hidden || (RES && RES[cid])) && state[cid].type !== "overlay"; });
    var stg = document.getElementById("stage");
    stg.classList.toggle("no-side", !anySide);
    stg.style.gridTemplateColumns = cols;
    ["top", "main", "side"].forEach(function (s) {
      var vis = Array.prototype.some.call(slots[s].children, function (e) { return !e.classList.contains("hidden"); });
      slots[s].style.display = vis ? "" : "none";
    });
    fitSlots();
    document.querySelectorAll(".cells").forEach(function (row) { if (row._placePtrs) row._placePtrs(); });
    if (MEASURING) return;
    drawArrows(state, fx);
    if (ANIM) {
      flip(before);
      var perOf = {};
      (fx || []).forEach(function (f) { if (f.kind === "enter") perOf[f.id] = f.per; });
      entering.forEach(function (cid) { enterAnim(cid, perOf[cid]); });
    }
  }

  // Shrink a slot's content when it does not fit. Long code keeps its size and scrolls
  // (to the highlighted lines, or to the lines just typed) instead of shrinking.
  function fitSlots() {
    ["top", "main", "side"].forEach(function (s) {
      var slot = slots[s];
      slot.style.zoom = "";
      var kids = Array.prototype.filter.call(slot.children, function (e) { return !e.classList.contains("hidden"); });
      if (MEASURING) {
        kids.forEach(function (k) { var b = k.querySelector && k.querySelector(".code"); if (b) { b.style.maxHeight = ""; b.style.minHeight = ""; b.classList.remove("scrolling"); } });
        return;
      }
      if (slot.style.display === "none") return;
      kids.forEach(function (k) {
        var box = k.querySelector && k.querySelector(".code");
        if (!box) return;
        box.style.maxHeight = ""; box.classList.remove("scrolling");
        var others = 28 * (kids.length - 1);
        kids.forEach(function (o) { if (o !== k) others += o.offsetHeight; });
        var chrome = k.offsetHeight - box.offsetHeight;
        var room = slot.clientHeight - others - chrome;
        var rv = RES && RES[k.dataset.cid];
        box.style.minHeight = rv ? Math.max(0, Math.min(rv.h - chrome, room)) + "px" : "";
        if (box.scrollHeight <= room || room < 200) return;
        box.style.maxHeight = room + "px"; box.classList.add("scrolling");
        var lines = box.querySelectorAll(".ln"), first, last;
        var hl = box.querySelectorAll(".ln.hl");
        if (hl.length) { first = hl[0]; last = hl[hl.length - 1]; }
        else if (k._typed && k._typed.length) { first = lines[k._typed[0]]; last = lines[k._typed[k._typed.length - 1]]; }
        else { first = box._first; last = box._last; }
        if (!first || !last || !first.isConnected) { first = lines[lines.length - 1]; last = first; }
        box._first = first; box._last = last;
        var mid = (first.offsetTop + last.offsetTop + last.offsetHeight) / 2;
        var top = Math.max(0, Math.min(box.scrollHeight - room, mid - room / 2));
        if (ANIM && box.scrollTo) box.scrollTo({top: top, behavior: "smooth"}); else box.scrollTop = top;
      });
      var gap = 28, needH = gap * Math.max(kids.length - 1, 0), needW = 0;
      kids.forEach(function (k) { needH += k.offsetHeight; needW = Math.max(needW, k.scrollWidth); });
      var availH = slot.clientHeight, availW = slot.clientWidth;
      // the slot with the larger golden share fills it (up to GROW); the others only shrink when needed
      var two = !document.getElementById("stage").classList.contains("no-side");
      var bigSlot = CUR_SC ? (CUR_SC.mainBig ? "main" : "side") : null;
      var cap = two && s === bigSlot ? GROW : 1;
      var z = Math.min(cap, availH / Math.max(needH, 1), availW / Math.max(needW, 1));
      if (Math.abs(z - 1) > 0.001) slot.style.zoom = String(Math.max(z, 0.4));
    });
  }

  function visibleBox(e) { var r = e.getBoundingClientRect(); return r.width > 0 || r.height > 0; }
  function find(cid, key) {
    var root = nodes[cid];
    if (!root) return null;
    if (key === "*") return root;
    return root.querySelector('[data-key="' + key + '"]');
  }

  // ---------- overlay arrows ----------
  function drawArrows(state, fx) {
    var o = state._overlay;
    var fresh = {};
    (fx || []).forEach(function (f) { if (f.kind === "arrow") fresh[f.name] = 1; });
    var have = {};
    Array.prototype.forEach.call(overlay.querySelectorAll("g.arrow"), function (g) { have[g.dataset.name] = g; });
    var want = {};
    (o ? o.arrows : []).forEach(function (a) {
      var A = find(a.from[0], a.from[1]), B = find(a.to[0], a.to[1]);
      if (!A || !B || !visibleBox(A) || !visibleBox(B)) return;
      want[a.name] = 1;
      if (A.tagName.toLowerCase() === "g" && A.querySelector("rect")) A = A.querySelector("rect");
      if (B.tagName.toLowerCase() === "g" && B.querySelector("rect")) B = B.querySelector("rect");
      var ra = toCanvas(A.getBoundingClientRect()), rb = toCanvas(B.getBoundingClientRect());
      var ax = ra.x + ra.w / 2, ay = ra.y + ra.h / 2, bx = rb.x + rb.w / 2, by = rb.y + rb.h / 2;
      var x1, y1, x2, y2, cx, cy;
      var sameComp = a.from[0] === a.to[0];
      if (sameComp && Math.abs(ay - by) < Math.max(ra.h, rb.h) / 2) {
        // same row: leave from the top of one, arc over, land on the top of the other
        var dist = Math.abs(bx - ax);
        x1 = ax; y1 = ra.y - 4; x2 = bx; y2 = rb.y - 8;
        cx = (x1 + x2) / 2; cy = Math.min(y1, y2) - Math.max(60, dist * 0.5);
      } else {
        var dx = bx - ax, dy = by - ay, len = Math.sqrt(dx * dx + dy * dy) || 1;
        var ux = dx / len, uy = dy / len;
        var sa = Math.min(ra.w, ra.h) / 2 + 6, sb = Math.min(rb.w, rb.h) / 2 + 10;
        x1 = ax + ux * sa; y1 = ay + uy * sa; x2 = bx - ux * sb; y2 = by - uy * sb;
        var bend = Math.min(len * 0.12, 90);
        cx = (x1 + x2) / 2 + uy * bend; cy = (y1 + y2) / 2 - ux * bend;
      }
      var g = have[a.name];
      if (!g) {
        g = svg("g", {"class": "arrow"}); g.dataset.name = a.name;
        g.appendChild(svg("path", {"marker-end": "url(#ovh)"}));
        g.appendChild(svg("text", {"class": "alabel", "text-anchor": "middle"}));
        overlay.appendChild(g);
      }
      g.setAttribute("class", "arrow is-" + a.mark);
      var p = g.querySelector("path");
      p.setAttribute("d", "M" + x1 + "," + y1 + " Q" + cx + "," + cy + " " + x2 + "," + y2);
      var t = g.querySelector("text");
      t.textContent = a.label || "";
      t.setAttribute("x", (x1 + 2 * cx + x2) / 4); t.setAttribute("y", (y1 + 2 * cy + y2) / 4 - 12);
      if (fresh[a.name] && ANIM) {
        var L2 = p.getTotalLength();
        var ad = moveMs(L2);
        anim(p, [{strokeDasharray: L2, strokeDashoffset: L2}, {strokeDasharray: L2, strokeDashoffset: 0}], {duration: ad, easing: EASE_OUT});
        anim(t, [{opacity: 0}, {opacity: 1}], {duration: 300, delay: ad * 0.7, fill: "backwards"});
      }
    });
    Object.keys(have).forEach(function (nm) {
      if (want[nm]) return;
      var g = have[nm];
      var a2 = ANIM ? anim(g, [{opacity: 1}, {opacity: 0}], {duration: 300, fill: "forwards"}) : null;
      if (a2) a2.onfinish = function () { g.remove(); }; else g.remove();
    });
  }

  // ---------- effects ----------
  function restart(e, cls, ms) {
    if (!e) return;
    e.classList.remove(cls); void e.getBoundingClientRect(); e.classList.add(cls);
    later(function () { e.classList.remove(cls); }, ms || 1700);
  }
  function runEffects(effects) {
    effects.forEach(function (fx) {
      if (fx.kind === "blink") {
        restart(find(fx.id, fx.key), "blink");
      } else if (fx.kind === "pop") {
        var e = find(fx.id, fx.key);
        anim(e, [{transform: "scale(1)"}, {transform: "scale(1.15)"}, {transform: "scale(1)"}], {duration: 380, easing: EASE_OUT});
      } else if (fx.kind === "type") {
        var acc = 0, per = (fx.per || 0.022) * 1000;
        fx.lines.forEach(function (lid) {
          var d = nodes[fx.id].querySelector('.ln[data-lid="' + lid + '"]'); if (!d) return;
          var tx = d.querySelector(".tx"), n = Math.max(d.textContent.replace(/^\d+/, "").trim().length, 1);
          var ind = (tx.textContent.match(/^\s*/) || [""])[0].length;
          var total = tx.textContent.length || 1;
          var dur = n * per;
          anim(d.querySelector(".no"), [{opacity: 0}, {opacity: 1}], {duration: 150, delay: acc, fill: "backwards"});
          anim(tx, [{clipPath: "inset(0 " + (100 - 100 * ind / total) + "% 0 0)"}, {clipPath: "inset(0 0 0 0)"}],
               {duration: dur, delay: acc, easing: "steps(" + n + ", end)", fill: "backwards"});
          acc += dur + 60;
        });
      } else if (fx.kind === "typeterm") {
        var r = nodes[fx.id], last = r && r.lastElementChild;
        if (!last) return;
        var tx2 = last.querySelector(".tx") || last, n2 = Math.max(tx2.textContent.length, 1);
        anim(tx2, [{clipPath: "inset(0 100% 0 0)"}, {clipPath: "inset(0 0 0 0)"}], {duration: n2 * (fx.per || 0.03) * 1000, easing: "steps(" + n2 + ", end)", fill: "backwards"});
      } else if (fx.kind === "write") {
        fx.keys.forEach(function (k, i) {
          var e = find(fx.id, k);
          anim(e, [{opacity: 0, transform: "translateY(14px)"}, {opacity: 1, transform: "none"}], {duration: 380, delay: i * (fx.per || 0.3) * 1000, easing: EASE_OUT, fill: "backwards"});
        });
      } else if (fx.kind === "draw") {
        var p = nodes[fx.id].querySelector('.gpath[data-name="' + fx.name + '"]'); if (!p) return;
        // drawn at one steady speed, so a longer route takes longer
        var len = p.getTotalLength(), segs = Math.max((p.getAttribute("d").match(/L/g) || []).length, 1);
        anim(p, [{strokeDasharray: len, strokeDashoffset: len}, {strokeDasharray: len, strokeDashoffset: 0}], {duration: Math.max(segs * 320, len * 1.9), easing: "linear"});
      } else if (fx.kind === "walk") {
        var root = nodes[fx.id], G = root._geom;
        var dot = svg("circle", {r: 13, "class": "walker", cx: 0, cy: 0});
        root.querySelector(".walkers").appendChild(dot);
        // steady speed: each leg gets time in proportion to its length
        var pts = fx.path.map(function (id) { return G.pos[id]; }), acc2 = [0];
        for (var q = 1; q < pts.length; q++) acc2.push(acc2[q - 1] + Math.hypot(pts[q][0] - pts[q - 1][0], pts[q][1] - pts[q - 1][1]));
        var tot = acc2[acc2.length - 1] || 1;
        var kf = pts.map(function (pt, q) { return {transform: "translate(" + pt[0] + "px," + pt[1] + "px)", offset: acc2[q] / tot}; });
        var a = anim(dot, kf, {duration: Math.max(450, tot * 1.9), easing: "linear", fill: "forwards"});
        if (a) a.onfinish = function () { var b = anim(dot, [{opacity: 1}, {opacity: 0}], {duration: 300, fill: "forwards"}); if (b) b.onfinish = function () { dot.remove(); }; else dot.remove(); };
        else dot.remove();
      } else if (fx.kind === "fly") {
        fly(fx);
      }
    });
  }
  function fly(fx) {
    var a = find(fx.from[0], fx.from[1]), b = find(fx.to[0], fx.to[1]);
    if (!b) return;
    var rb = toCanvas(b.getBoundingClientRect());
    var ra = a && visibleBox(a) ? toCanvas(a.getBoundingClientRect()) : rb;
    if (a && a.tagName.toLowerCase() === "g") {  // a graph edge: start from its weight label
      var lab = a.querySelector("rect") || a; ra = toCanvas(lab.getBoundingClientRect());
    }
    var f = el("div", "fly", esc(show(fx.value)));
    var fs = parseFloat(getComputedStyle(b).fontSize) || 30;
    var kb = rb.w / (b.offsetWidth || rb.w);
    f.style.fontSize = (fs * kb) + "px";
    f.style.left = ra.x + "px"; f.style.top = ra.y + "px";
    f.style.width = ra.w + "px"; f.style.height = ra.h + "px";
    ghosts.appendChild(f);
    b.classList.add("await");
    var dx = rb.x + rb.w / 2 - (ra.x + ra.w / 2), dy = rb.y + rb.h / 2 - (ra.y + ra.h / 2);
    var sw = Math.max(0.7, Math.min(1.3, rb.h / ra.h)), sh = sw;
    var lift = -Math.min(120, 30 + Math.sqrt(dx * dx + dy * dy) * 0.15);
    var an = anim(f, [
      {transform: "translate(0,0) scale(1)"},
      {transform: "translate(" + dx * 0.5 + "px," + (dy * 0.5 + lift) + "px) scale(1.12)", offset: 0.5},
      {transform: "translate(" + dx + "px," + dy + "px) scale(" + sw + "," + sh + ")"}
    ], {duration: moveMs(Math.hypot(dx, dy)), easing: EASE_MOVE, fill: "forwards"});
    function land() {
      f.remove(); b.classList.remove("await");
      anim(b, [{transform: "scale(1)"}, {transform: "scale(1.12)"}, {transform: "scale(1)"}], {duration: 320, easing: EASE_OUT});
    }
    if (an) an.onfinish = land; else land();
  }

  // ---------- playing ----------
  // A press = one Space = one action. finals[p] = full state after press p (finals[0] = initial).
  // A scene = consecutive beats with the same visible components in the same slots
  // (the working-out box of compute does not count: it keeps its room for the whole scene).
  var P = L.presses.length;
  var finals = [], scenes = [], initScene = null, stepPresses = [];
  function merge(s, diff) { var o = {}; for (var k in s) o[k] = s[k]; for (var d in diff) o[d] = diff[d]; return o; }
  function sceneSig(state) {
    return L.order.filter(function (cid) {
      var c = state[cid];
      return c.type !== "overlay" && !c.hidden && !(c.type === "formula" && c.calc);
    }).map(function (cid) { return cid + "@" + state[cid].slot; }).join(",");
  }
  function prepare() {
    var s = L.init, sc = null;
    function add(st, b) {
      var g = sceneSig(st);
      if (!sc || sc.sig !== g) { sc = {sig: g, states: [], res: null, act: {}}; scenes.push(sc); }
      sc.states.push(st);
      if (b) {   // count what moves in this scene, per component
        var hit = function (cid) { if (cid && cid !== "_calc" && cid !== "_overlay") sc.act[cid] = (sc.act[cid] || 0) + 1; };
        Object.keys(b.diff).forEach(hit);
        (b.fx || []).forEach(function (f) { hit(f.id); if (f.from) hit(f.from[0]); if (f.to) hit(f.to[0]); });
      }
      return sc;
    }
    finals = [s];
    initScene = add(s);
    L.steps.forEach(function () { stepPresses.push([]); });
    L.presses.forEach(function (pr, i) {
      pr.scenes = [];
      pr.beats.forEach(function (b) { s = merge(s, b.diff); pr.scenes.push(add(s, b)); });
      if (!pr.beats.length) pr.scenes.push(sc);
      finals.push(s);
      stepPresses[pr.step].push(i + 1);
    });
    var BIG = "minmax(0, 1.618fr)", SMALL = "minmax(0, 1fr)";
    scenes.forEach(function (sc) {
      var last = sc.states[sc.states.length - 1], m = 0, sd = 0;
      Object.keys(sc.act).forEach(function (cid) {
        var c = last[cid]; if (!c) return;
        if (c.slot === "main") m += sc.act[cid]; else if (c.slot === "side") sd += sc.act[cid];
      });
      sc.mainBig = m >= sd;
      sc.cols = sc.mainBig ? BIG + " " + SMALL : SMALL + " " + BIG;
      sc.actMain = m; sc.actSide = sd;
    });
  }
  // Render every state of a scene once, without reserved sizes, and keep each component's largest size.
  function measureScenes() {
    MEASURING = true;
    canvas.classList.add("noanim");
    scenes.forEach(function (sc) {
      var res = {};
      sc.states.forEach(function (st) {
        render(st, false, [], {res: null, cols: sc.cols});
        L.order.forEach(function (cid) {
          var c = st[cid], r = nodes[cid];
          if (!r || c.hidden || c.type === "overlay") return;
          var o = res[cid] || (res[cid] = {w: 0, h: 0});
          o.w = Math.max(o.w, Math.ceil(r.offsetWidth));
          o.h = Math.max(o.h, Math.ceil(r.offsetHeight));
        });
      });
      sc.res = res;
    });
    // one size per component (and slot) for the whole lesson: a component never changes its own size,
    // it only moves when the scene changes
    var big = {};
    scenes.forEach(function (sc) {
      sc.states.length && Object.keys(sc.res).forEach(function (cid) {
        var k = cid + "@" + sc.states[sc.states.length - 1][cid].slot + (sc.mainBig ? "M" : "S"), o = big[k] || (big[k] = {w: 0, h: 0});
        o.w = Math.max(o.w, sc.res[cid].w); o.h = Math.max(o.h, sc.res[cid].h);
      });
    });
    scenes.forEach(function (sc) {
      Object.keys(sc.res).forEach(function (cid) { sc.res[cid] = big[cid + "@" + sc.states[sc.states.length - 1][cid].slot + (sc.mainBig ? "M" : "S")]; });
    });
    MEASURING = false;
    canvas.classList.remove("noanim");
  }
  function sceneAfter(p) { if (p === 0) return initScene; var sc = L.presses[p - 1].scenes; return sc[sc.length - 1]; }

  var cur = 0;           // press shown (0 = before the first sentence)
  var playing = false, auto = false;
  var sub, dots, shownStep = -2;
  function stepOf(p) { return p === 0 ? -1 : L.presses[p - 1].step; }
  function subHTML(text, span) {
    if (!span) return inlineCode(text);
    var A = "\u0001", B = "\u0002";
    var t = text.slice(0, span[0]) + A + text.slice(span[0], span[1]) + B + text.slice(span[1]);
    return inlineCode(t).replace(A, "<mark>").replace(B, "</mark>");
  }
  function setSub(p) {
    var st = stepOf(p);
    var text = st < 0 ? UI[lang].start : L.steps[st].say;
    var span = p > 0 ? L.presses[p - 1].span : null;
    if (st !== shownStep) {
      sub.innerHTML = '<span class="s enter">' + subHTML(text, span) + "</span>";
      var s = sub.firstChild; requestAnimationFrame(function () { s.classList.remove("enter"); });
      shownStep = st;
    } else {
      sub.firstChild.innerHTML = subHTML(text, span);
    }
    sub.classList.toggle("focus", !!span);
    var mine = st < 0 ? [] : stepPresses[st];
    dots.innerHTML = "";
    if (mine.length > 1) mine.forEach(function (q) { dots.appendChild(el("i", q < p ? "done" : (q === p ? "now" : ""))); });
    document.getElementById("count").textContent = (st + 1) + " / " + L.steps.length;
    document.getElementById("progress").firstChild.style.width = (100 * p / P) + "%";
    var sec = st < 0 ? L.steps[0].section : L.steps[st].section;
    document.getElementById("section").textContent = (SECTION_NAMES[lang][sec] || sec);
    document.getElementById("autoBadge").classList.toggle("on", auto);
  }
  function stopAll() {
    timers.forEach(clearTimeout); timers = [];
    if (document.getAnimations) document.getAnimations().forEach(function (a) { try { a.cancel(); } catch (e) {} });
    ghosts.innerHTML = "";
    document.querySelectorAll(".await").forEach(function (e) { e.classList.remove("await"); });
    document.querySelectorAll(".vh .old").forEach(function (e) { e.remove(); });
    document.querySelectorAll(".walker").forEach(function (e) { e.remove(); });
    playing = false;
    document.body.classList.remove("playing");
  }
  function still(state, sc) {
    canvas.classList.add("noanim");
    render(state, false, [], sc);
    void canvas.offsetWidth;
    canvas.classList.remove("noanim");
  }
  function go(p) {   // jump without animation
    stopAll();
    p = Math.max(0, Math.min(P, p));
    still(finals[p], sceneAfter(p));
    cur = p; setSub(p);
    try { history.replaceState(null, "", "#" + p); } catch (e) {}
  }
  function play(p) { // play press p (1-based) from the end of press p-1
    stopAll();
    if (curState !== finals[p - 1]) still(finals[p - 1], sceneAfter(p - 1));
    cur = p; setSub(p);
    try { history.replaceState(null, "", "#" + p); } catch (e) {}
    var pr = L.presses[p - 1], beats = pr.beats, k = 0, state = finals[p - 1];
    playing = true;
    document.body.classList.add("playing");
    function stepBeat() {
      if (k >= beats.length) {
        playing = false; document.body.classList.remove("playing"); curState = finals[p];
        if (auto && p < P && L.presses[p].step === pr.step) later(function () { if (auto) play(p + 1); }, 450);
        else { auto = false; setSub(cur); }
        return;
      }
      var b = beats[k], sc = pr.scenes[k];
      k++;
      state = merge(state, b.diff);
      LONGEST = 0;
      render(state, true, b.fx, sc);
      runEffects(b.fx);
      ANIM = true;
      later(stepBeat, Math.max(b.dur * 1000, LONGEST + 150));
    }
    stepBeat();
  }
  function next() {
    if (playing) { auto = false; go(cur); return; }   // finish this action at once
    if (cur < P) play(cur + 1);
  }
  function prev() { auto = false; if (cur > 0) go(cur - 1); }
  function toggleAuto() {
    if (auto) { auto = false; setSub(cur); return; }   // the current action still finishes
    auto = true;
    if (!playing) {
      if (cur < P && (cur === 0 || L.presses[cur].step === stepOf(cur))) play(cur + 1);
      else if (cur < P) play(cur + 1);
      else auto = false;
    }
    setSub(cur);
  }

  function fit() {
    var s = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    canvas.style.transform = "scale(" + s + ")";
  }
  function setTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    document.getElementById("theme").textContent = t === "light" ? UI[lang].themeDark : UI[lang].theme;
    try { localStorage.setItem("smaTheme", t); } catch (e) {}
  }

  window.addEventListener("DOMContentLoaded", function () {
    canvas = document.getElementById("canvas"); sub = document.getElementById("sub"); dots = document.getElementById("dots");
    ghosts = document.getElementById("ghosts");
    overlay = document.getElementById("overlay");
    slots = {top: document.getElementById("slot-top"), main: document.getElementById("slot-main"), side: document.getElementById("slot-side")};
    document.title = L.title;
    document.getElementById("title").textContent = L.title;
    document.getElementById("hint").textContent = UI[lang].hint;
    if (L.unverified) {
      var u = el("div", "", lang === "en" ? "Not verified by running" : "未经运行验证");
      u.id = "unverified";
      document.getElementById("bar").insertBefore(u, document.getElementById("spacer"));
    }
    var t = "dark";
    try { t = localStorage.getItem("smaTheme") || "dark"; } catch (e) {}
    setTheme(t);
    document.getElementById("theme").addEventListener("click", function (e) {
      e.stopPropagation();
      setTheme(document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light");
    });
    fit();
    window.addEventListener("resize", function () { fit(); if (!playing) go(cur); });
    prepare();
    // measure only after every font is in (FontFaceSet is a set, not an array)
    var faces = [];
    if (document.fonts && document.fonts.forEach) document.fonts.forEach(function (f) { faces.push(f); });
    var fontsLoaded = Promise.all(faces.map(function (f) { return f.load().catch(function () {}); }))
      .then(function () { return document.fonts ? document.fonts.ready : null; });
    window.__smaReady = fontsLoaded.then(function () {
      var t0 = Date.now();
      var fontsAtMeasure = faces.map(function (f) { return f.family + ":" + f.status; }).join(" ");
      measureScenes();
      var start = 0;
      var h = parseInt((location.hash || "").slice(1), 10);
      if (!isNaN(h)) start = h;
      go(start);
      document.addEventListener("keydown", function (e) {
        if (e.key === " " || e.key === "ArrowRight" || e.key === "PageDown" || e.key === "Enter") { e.preventDefault(); next(); }
        else if (e.key === "ArrowLeft" || e.key === "PageUp" || e.key === "Backspace") { e.preventDefault(); prev(); }
        else if (e.key === "p" || e.key === "P") { e.preventDefault(); toggleAuto(); }
        else if (e.key === "Home") { auto = false; go(0); }
        else if (e.key === "End") { auto = false; go(P); }
      });
      document.getElementById("viewport").addEventListener("click", function (e) {
        if (e.target.closest && e.target.closest(".btn")) return;
        next();
      });
      window.__sma = {go: go, play: play, next: next, prev: prev, auto: toggleAuto, count: P, sentences: L.steps.length,
                      measureMs: Date.now() - t0, scenes: scenes.length, fontsAtMeasure: fontsAtMeasure,
                      playing: function () { return playing; },
                      isAuto: function () { return auto; },
                      stepOf: function (p) { return stepOf(p); },
                      probe: function (p) {   // natural sizes of the components after press p (for tests)
                        MEASURING = true; canvas.classList.add("noanim"); render(finals[p], false, [], {res: null, cols: sceneAfter(p).cols});
                        var o = {}; L.order.forEach(function (cid) { var r = nodes[cid]; if (r && !finals[p][cid].hidden && finals[p][cid].type !== "overlay") o[cid] = [r.offsetWidth, r.offsetHeight]; });
                        MEASURING = false; canvas.classList.remove("noanim"); go(cur);
                        return JSON.stringify({natural: o, reserved: sceneAfter(p).res});
                      },
                      sceneOf: function (p) { return scenes.indexOf(sceneAfter(p)) + ":" + sceneAfter(p).sig; },
                      columns: function (p) { var sc = sceneAfter(p); return JSON.stringify({main: sc.actMain, side: sc.actSide, big: sc.mainBig ? "main" : "side"}); },
                      stepTime: function (i) { return L.presses[i - 1].beats.reduce(function (s, b) { return s + b.dur; }, 0); }};
    });
  });
})();
