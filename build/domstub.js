/* Minimal DOM stub so wc-ui.js can be exercised in Node without a browser. */
function makeEl(tag) {
  var el = {
    tagName: (tag || "div").toUpperCase(),
    children: [], attrs: {}, style: {}, dataset: {}, listeners: {},
    _text: "", _html: "", value: "", type: "", id: "", className: "", hidden: false,
    disabled: false, selected: false, maxLength: 24, placeholder: "",
    appendChild: function (c) { this.children.push(c); c.parentNode = this; return c; },
    insertBefore: function (c) { this.children.unshift(c); c.parentNode = this; return c; },
    removeChild: function (c) { var i = this.children.indexOf(c); if (i > -1) { this.children.splice(i, 1); } return c; },
    setAttribute: function (k, v) { this.attrs[k] = v; if (k === "id") { this.id = v; } },
    getAttribute: function (k) { return this.attrs[k]; },
    addEventListener: function (t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); },
    fire: function (t, ev) { (this.listeners[t] || []).forEach(function (fn) { fn(ev || {}); }); },
    querySelector: function () { return null; },
    querySelectorAll: function () { return []; },
    classList: {
      _s: {}, add: function (c) { this._s[c] = 1; }, remove: function (c) { delete this._s[c]; },
      toggle: function (c, on) { if (on === undefined) { on = !this._s[c]; } if (on) { this._s[c] = 1; } else { delete this._s[c]; } },
      contains: function (c) { return !!this._s[c]; }
    }
  };
  Object.defineProperty(el, "textContent", {
    get: function () { return this._text; },
    set: function (v) { this._text = String(v); }
  });
  Object.defineProperty(el, "innerHTML", {
    get: function () { return this._html; },
    set: function (v) { this._html = String(v); this._text = String(v).replace(/<[^>]+>/g, ""); }
  });
  return el;
}

function makeDoc(rootAttrs) {
  var root = makeEl("div");
  Object.keys(rootAttrs || {}).forEach(function (k) { root.setAttribute(k, rootAttrs[k]); });
  var body = makeEl("body");
  var store = {};
  var doc = {
    body: body,
    _root: root,
    createElement: makeEl,
    querySelector: function (sel) { return sel === "[data-wc]" ? root : null; },
    querySelectorAll: function () { return []; },
    getElementById: function (id) {
      var found = null;
      (function walk(n) {
        if (found) { return; }
        if (n.id === id) { found = n; return; }
        (n.children || []).forEach(walk);
      })(root);
      if (found) { return found; }
      (function walk2(n) {
        if (found) { return; }
        if (n.id === id) { found = n; return; }
        (n.children || []).forEach(walk2);
      })(body);
      return found;
    }
  };
  var win = {
    document: doc,
    localStorage: {
      getItem: function (k) { return store[k] || null; },
      setItem: function (k, v) { store[k] = String(v); }
    },
    navigator: {},
    isSecureContext: true
  };
  return { win: win, doc: doc, root: root, body: body, store: store };
}

module.exports = { makeEl: makeEl, makeDoc: makeDoc };
