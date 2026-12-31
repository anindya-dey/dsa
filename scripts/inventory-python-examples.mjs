// Catalog-backed inventory for the Python migration. Reports every topic,
// including placeholders and pages with no programming fences.
import fs from "node:fs";
import { systemDesignTopics } from "../lib/catalog/system-design.ts";
import { aiMlTopics } from "../lib/catalog/ai-ml.ts";

function inspect(base, topic) {
  const path = `content/${base}/${topic.track}/${topic.slug}/index.mdx`;
  if (!fs.existsSync(path)) return { path, status: "placeholder" };

  const lines = fs.readFileSync(path, "utf8").split(/\r?\n/);
  const fences = [];
  const cppReferences = [];
  let open = null;
  for (const [index, line] of lines.entries()) {
    if (open) {
      if (new RegExp(`^ {0,3}${open.character}{${open.length},}\\s*$`).test(line)) open = null;
      continue;
    }
    const start = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
    if (start) {
      open = { character: start[1][0], length: start[1].length };
      fences.push({ line: index + 1, language: start[2].trim().split(/\s+/)[0] || "text" });
    } else if (/C\+\+|std::|\]\(\/cpp\//i.test(line)) {
      cppReferences.push({ line: index + 1, text: line.trim() });
    }
  }
  return { path, status: "published", fences, cppReferences };
}

const pages = [
  ...systemDesignTopics.map((topic) => inspect("system-design", topic)),
  ...aiMlTopics.map((topic) => inspect("ai-ml", topic)),
];
console.log(JSON.stringify({ cataloged: pages.length, pages }, null, 2));
