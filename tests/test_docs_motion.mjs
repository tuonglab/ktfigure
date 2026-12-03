import { readFile } from "node:fs/promises";
import { runInNewContext } from "node:vm";
import { test } from "node:test";
import assert from "node:assert/strict";

const source = await readFile(new URL("../docs/motion.js", import.meta.url), "utf8");

test("reveals sections even when they are much taller than the viewport", () => {
  const classes = new Set();
  const section = { classList: { add: (name) => classes.add(name) } };
  let observer;
  class IntersectionObserver {
    constructor(callback, options) {
      this.callback = callback;
      this.options = options;
      observer = this;
    }
    observe(element) { this.observed = element; }
    unobserve(element) { this.unobserved = element; }
  }
  const document = {
    documentElement: { classList: { add() {} } },
    querySelectorAll: () => [section],
    querySelector: () => null,
  };
  runInNewContext(source, {
    document, IntersectionObserver,
    window: { matchMedia: () => ({ matches: false }), IntersectionObserver },
  });

  assert.equal(observer.observed, section);
  assert.equal(observer.options.threshold, 0);
  observer.callback([{ target: section, isIntersecting: true }]);
  assert.ok(classes.has("is-visible"));
  assert.equal(observer.unobserved, section);
});
