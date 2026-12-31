import assert from "node:assert/strict";
import test from "node:test";
import { initializeMermaid } from "../lib/mermaid-config.ts";

test("diagram layout uses the page font after fonts have loaded", async () => {
  let finishLoading;
  const fonts = { ready: new Promise((resolve) => { finishLoading = resolve; }) };
  let config;
  const mermaid = { initialize: (value) => { config = value; } };
  const fontFamily = '"Nunito Variable", ui-sans-serif, sans-serif';

  const initialization = initializeMermaid(mermaid, fonts, () => fontFamily);
  assert.equal(config, undefined);
  finishLoading();
  await initialization;

  assert.deepEqual(config, {
    startOnLoad: false,
    securityLevel: "strict",
    theme: "neutral",
    fontFamily,
  });
});
