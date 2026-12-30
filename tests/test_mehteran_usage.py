"""Remaining usage when Antigravity has no report in the usage API."""

import shutil
import subprocess
import unittest
from pathlib import Path

LIVE_JS = Path(__file__).resolve().parents[1] / "mehteran" / "ui" / "live.js"


@unittest.skipUnless(shutil.which("node"), "Node.js is needed to test the usage interface")
class UsageDisplayTests(unittest.TestCase):
    def test_antigravity_without_quota_shows_a_message_instead_of_a_percentage(self):
        script = """
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const nodes = {"usage-chip": {setAttribute() {}}, "usage-pop": {}};
const text = (parts) => parts.flat(Infinity).filter(Boolean).map((part) => part.textContent ?? part).join(" ");
const page = vm.createContext({
  assert, setInterval() {}, matchMedia() { return {matches: false}; },
  document: {getElementById: (id) => nodes[id]},
  S: (key) => key, LANG: "en", INFO: null,
  providerInfo: (name) => name === "antigravity" ? {signed_in: true, label: "Antigravity CLI"} : null,
  chatTone: () => "", chatProvider: () => null,
  fmtTime: () => "12:30", duration: () => "30 minutes",
  h: (tag, props, ...parts) => ({textContent: text(parts), style: {}, querySelectorAll: () => []}),
  fill: (el, ...parts) => { el.textContent = text(parts); },
});
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), page);
vm.runInContext(`
  const entry = {provider: "antigravity", tool: "antigravity", configured: true, calls: 0, tool_reported: null};
  const message = "usage_antigravity_unavailable";
  usageState.data = {providers: [entry]};
  assert.equal(usageHintText("antigravity"), message);
  assert.equal(usageReport(entry, true).textContent, message);
  assert.equal(usageCell("antigravity").textContent, message);
  assert.match(usageBox("antigravity").textContent, new RegExp(message));
  drawUsageChip();
  const button = document.getElementById("usage-chip");
  const pop = document.getElementById("usage-pop");
  assert.equal(button.hidden, false);
  assert.match(button.textContent, /—/);
  assert.doesNotMatch(button.textContent, /0%/);
  assert.match(pop.textContent, new RegExp(message));
  assert.doesNotMatch(pop.textContent, /usage_refresh/);
  entry.resets_at = Date.now() / 1000 + 1800;
  assert.equal(usageHintText("antigravity"), "hint_limited");
  assert.equal(usageCell("antigravity").textContent, "hint_limited");
  assert.equal(usageLevel(entry), "bad");
  drawUsageChip();
  assert.match(pop.textContent, /hint_limited/);
  assert.doesNotMatch(pop.textContent, /usage_refresh/);
  const codex = {provider: "codex", tool: "codex", configured: true,
    tool_reported: {windows: [{name: "primary", used_percent: 25}]}};
  usageState.data.providers.push(codex);
  drawUsageChip();
  assert.match(button.textContent, /75%/);
  assert.match(pop.textContent, /usage_refresh/);
`, page);
"""
        result = subprocess.run(["node", "-e", script, str(LIVE_JS)], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
