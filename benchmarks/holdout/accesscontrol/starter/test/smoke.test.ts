import { test } from "node:test";
import assert from "node:assert/strict";
import { handlers, initialState } from "../src/domain.ts";

test("domínio exporta handlers e estado inicial", () => {
  assert.equal(typeof handlers, "object");
  assert.equal(typeof initialState(), "object");
});
