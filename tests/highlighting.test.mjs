import assert from "node:assert/strict";
import test from "node:test";
import { createHighlighter } from "shiki";
import { codeLanguages } from "../lib/code-languages.ts";
import { paperCodeTheme } from "../lib/code-theme.ts";

test("Python is highlighted without changing the source text", async () => {
  const highlighter = await createHighlighter({ themes: [paperCodeTheme], langs: codeLanguages });
  const source = "def greet(name):\n    return name";
  const { tokens } = highlighter.codeToTokens(source, { lang: "python", theme: "paper" });

  assert.equal(tokens.map((line) => line.map((token) => token.content).join("")).join("\n"), source);
  assert.ok(new Set(tokens.flat().map((token) => token.color)).size > 1);
  assert.ok(highlighter.getLoadedLanguages().includes("cpp"));
  highlighter.dispose();
});
