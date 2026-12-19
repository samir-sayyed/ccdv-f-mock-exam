#!/usr/bin/env python3
"""Check the question files, then build index.html (one self-contained page). Standard library only."""
import json, random, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUIDE = "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf"
P, C, M = "https://platform.claude.com/docs/en/", "https://code.claude.com/docs/en/", "https://modelcontextprotocol.io/"
SOURCES = {
    "guide": ("Official CCDV-F exam guide v1.1", GUIDE),
    "agents": ("Building effective agents", "https://www.anthropic.com/engineering/building-effective-agents"),
    "managed": ("Managed Agents overview", P + "managed-agents/overview"),
    "parallel": ("Parallel tool use", P + "agents-and-tools/tool-use/parallel-tool-use"),
    "handle_tools": ("Handle tool calls", P + "agents-and-tools/tool-use/handle-tool-calls"),
    "define_tools": ("Define tools", P + "agents-and-tools/tool-use/define-tools"),
    "tool_search": ("Tool search", P + "agents-and-tools/tool-use/tool-search-tool"),
    "tools_overview": ("Tool use overview", P + "agents-and-tools/tool-use/overview"),
    "skills_api": ("Agent Skills overview", P + "agents-and-tools/agent-skills/overview"),
    "mcp_connector": ("MCP connector", P + "agents-and-tools/mcp-connector"),
    "stop_reasons": ("Handling stop reasons", P + "build-with-claude/handling-stop-reasons"),
    "context_windows": ("Context windows", P + "build-with-claude/context-windows"),
    "context_editing": ("Context editing", P + "build-with-claude/context-editing"),
    "compaction": ("Compaction", P + "build-with-claude/compaction"),
    "batch": ("Batch processing", P + "build-with-claude/batch-processing"),
    "adaptive": ("Adaptive thinking", P + "build-with-claude/adaptive-thinking"),
    "effort": ("Effort", P + "build-with-claude/effort"),
    "files": ("Files API", P + "build-with-claude/files"),
    "streaming": ("Streaming", P + "build-with-claude/streaming"),
    "caching": ("Prompt caching", P + "build-with-claude/prompt-caching"),
    "structured": ("Structured outputs", P + "build-with-claude/structured-outputs"),
    "citations": ("Citations", P + "build-with-claude/citations"),
    "token_counting": ("Token counting", P + "build-with-claude/token-counting"),
    "vision": ("Vision", P + "build-with-claude/vision"),
    "workspaces": ("Workspaces", P + "build-with-claude/workspaces"),
    "admin_api": ("Admin API", P + "build-with-claude/administration-api"),
    "api_keys": ("API keys", P + "manage-claude/api-keys"),
    "prompting": ("Prompting best practices", P + "build-with-claude/prompt-engineering/claude-prompting-best-practices"),
    "errors": ("API errors", P + "api/errors"),
    "rate_limits": ("Rate limits", P + "api/rate-limits"),
    "models": ("Models overview", P + "about-claude/models/overview"),
    "migration": ("Migration guide", P + "about-claude/models/migration-guide"),
    "pricing": ("Pricing", P + "about-claude/pricing"),
    "develop_tests": ("Define success and build evaluations", P + "test-and-evaluate/develop-tests"),
    "jailbreaks": ("Mitigate jailbreaks and prompt injections", P + "test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks"),
    "hallucinations": ("Reduce hallucinations", P + "test-and-evaluate/strengthen-guardrails/reduce-hallucinations"),
    "sdk_overview": ("Agent SDK overview", C + "agent-sdk/overview"),
    "sdk_loop": ("How the agent loop works", C + "agent-sdk/agent-loop"),
    "sdk_hooks": ("Agent SDK hooks", C + "agent-sdk/hooks"),
    "sdk_permissions": ("Agent SDK permissions", C + "agent-sdk/permissions"),
    "sdk_subagents": ("Agent SDK subagents", C + "agent-sdk/subagents"),
    "sdk_sessions": ("Agent SDK sessions", C + "agent-sdk/sessions"),
    "sdk_features": ("Claude Code features in the SDK", C + "agent-sdk/claude-code-features"),
    "hooks": ("Hooks reference", C + "hooks"),
    "subagents": ("Subagents", C + "sub-agents"),
    "settings": ("Settings", C + "settings"),
    "permissions": ("Permissions", C + "permissions"),
    "permission_modes": ("Permission modes", C + "permission-modes"),
    "headless": ("Headless mode", C + "headless"),
    "model_config": ("Model configuration", C + "model-config"),
    "memory": ("CLAUDE.md and memory", C + "memory"),
    "skills": ("Skills", C + "skills"),
    "features": ("Choosing an extension mechanism", C + "features-overview"),
    "plugins": ("Plugins", C + "plugins"),
    "plugins_ref": ("Plugins reference", C + "plugins-reference"),
    "cc_mcp": ("MCP in Claude Code", C + "mcp"),
    "github_actions": ("Claude Code GitHub Actions", C + "github-actions"),
    "cc_sessions": ("Claude Code sessions", C + "sessions"),
    "checkpointing": ("Checkpointing", C + "checkpointing"),
    "mcp_concepts": ("MCP server concepts", M + "docs/learn/server-concepts"),
    "mcp_transports": ("MCP transports", M + "specification/2026-07-28/basic/transports/stdio"),
    "mcp_auth": ("MCP authorization", M + "specification/2026-07-28/basic/authorization"),
    "mcp_tools": ("MCP tools", M + "specification/2026-07-28/server/tools"),
    "mcp_security": ("MCP security best practices", M + "docs/tutorials/security/security_best_practices"),
}
DOMAINS = [  # name, official weight, items in a 70-item form, skills in guide order
    ("Agents and Workflows", 17, 12, ["Architecture and Runtime Selection", "Agent SDK Construction and Hooks", "Agent Pattern Diagnosis"]),
    ("Applications and Integration", 20, 14, ["Messages API Mechanics", "Application Boundary and Surface Behavior", "Configuration and SDLC Integration", "Integration Resilience"]),
    ("Claude Code", 8, 6, ["Claude Code Operation", "Claude Code Customization and Extension"]),
    ("Eval, Testing, and Debugging", 10, 7, ["Evaluation Design", "Failure-Mode Diagnosis"]),
    ("Model Selection and Optimization", 12, 8, ["Generation Mechanics and Model Options", "Model Tier Selection and Release Planning", "Cost Diagnosis and Optimization"]),
    ("Prompt and Context Engineering", 15, 10, ["Context Management for Long-Running Sessions", "Prompt Revision", "Structured Output and Defensive Parsing", "Grounding and Source Citation"]),
    ("Security and Safety", 8, 6, ["Prompt Injection and Jailbreak Defense", "Deterministic Guardrails and Least Privilege", "API Key and Credential Handling"]),
    ("Tools and MCP", 10, 7, ["Tool Design and Response Shaping", "MCP Server Development and Integration", "Capability Mechanism Selection"]),
]


def load(form):
    out = []

    def q(skill, title, stem, right, wrong, clue, src, code=None):
        out.append(dict(skill=skill, domain=int(skill[0]), title=title, stem=stem, right=right, wrong=wrong,
                        clue=clue, src=src, code=code, id=f"{form}{len(out) + 1:02d}"))
    for f in sorted((HERE / "questions").glob(f"{form.lower()}[0-9].py")):
        exec(compile(f.read_text(), str(f), "exec"), {"q": q})
    return out


def arrange(form, qs):
    """Balance the key position, then mix the domains. Seeded, so ids and positions are stable between builds."""
    rng = random.Random(f"ccdvf-{form}")
    singles = [x for x in qs if len(x["right"]) == 1]
    keys = [i % 4 for i in range(len(singles))]
    rng.shuffle(keys)
    key = {x["id"]: k for x, k in zip(singles, keys)}
    for x in qs:
        wrong = [dict(t=t, why=w, ok=0) for t, w in x.pop("wrong")]
        right = [dict(t=t, why=w, ok=1) for t, w in x.pop("right")]
        rng.shuffle(wrong)
        if len(right) == 1:
            wrong.insert(key[x["id"]], right[0])
            x["options"] = wrong
        else:
            x["options"] = wrong + right
            rng.shuffle(x["options"])
        x["select"] = len(right)
    left, order = {d: [x for x in qs if x["domain"] == d] for d in range(1, 9)}, []
    for v in left.values():
        rng.shuffle(v)
    while any(left.values()):  # largest remaining share first, never the same domain twice in a row
        last = order[-1]["domain"] if order else 0
        d = max((d for d in left if left[d] and d != last), key=lambda d: (len(left[d]) / DOMAINS[d - 1][2], rng.random()),
                default=last)
        order.append(left[d].pop())
    return order


def check(form, qs):
    bad = []
    want = {i + 1: d[2] for i, d in enumerate(DOMAINS)}
    if Counter(x["domain"] for x in qs) != want:
        bad.append(f"domain counts {dict(Counter(x['domain'] for x in qs))} != {want}")
    skills = {f"{i + 1}.{j + 1}" for i, d in enumerate(DOMAINS) for j in range(len(d[3]))}
    if {k for k, n in Counter(x["skill"] for x in qs).items() if n >= 2} != skills:
        bad.append("a skill has fewer than 2 items")
    longest = shortest = 0
    lens = {0: [], 1: []}
    for x in qs:
        o = x["options"]
        n = [len(a["t"]) for a in o]
        for a in o:
            lens[a["ok"]].append(len(a["t"]))
        if len(o) != (4 if x["select"] == 1 else 5) or x["select"] not in (1, 2):
            bad.append(f"{x['id']}: option count")
        if x["select"] == 2 and "TWO" not in x["stem"]:
            bad.append(f"{x['id']}: stem does not say TWO")
        if max(n) > 1.35 * min(n):
            bad.append(f"{x['id']}: option lengths {n}")
        if len({a["t"] for a in o}) != len(o) or any(s not in SOURCES for s in x["src"]):
            bad.append(f"{x['id']}: duplicate option or unknown source")
        if re.search(r"\b(option|answer) [A-E]\b", x["clue"] + "".join(a["why"] for a in o)):
            bad.append(f"{x['id']}: refers to an option by letter")
        if x["select"] == 1:
            ok = next(a for a in o if a["ok"])["t"]
            longest += len(ok) == max(n)
            shortest += len(ok) == min(n)
    s = sum(x["select"] == 1 for x in qs)
    mean = lambda v: sum(v) / len(v)
    ratio = mean(lens[1]) / mean(lens[0])
    if not .95 <= ratio <= 1.05:
        bad.append(f"mean length of right/wrong options {ratio:.3f}")
    if longest > .36 * s or shortest > .36 * s:
        bad.append(f"key is longest in {longest}, shortest in {shortest} of {s}")
    pos = Counter(next(i for i, a in enumerate(x["options"]) if a["ok"]) for x in qs if x["select"] == 1)
    print(f"Form {form}: {len(qs)} items, {len(qs) - s} select-two, {sum(bool(x['code']) for x in qs)} with code or data; "
          f"keys {[pos[i] for i in range(4)]}; right/wrong length {ratio:.3f}; key longest {longest}, shortest {shortest} of {s}; "
          f"stem mean {mean([len(x['stem'].split()) for x in qs]):.0f} words, option mean {mean([len(a['t'].split()) for x in qs for a in x['options']]):.0f}")
    return bad


forms, problems = {}, []
for form in sorted({f.name[0].upper() for f in (HERE / "questions").glob("[a-z][0-9].py")}):
    qs = arrange(form, load(form))
    problems += check(form, qs)
    forms[form] = qs
if problems:
    sys.exit("\n".join(problems))
data = dict(version="2026-12-18", minutes=120, domains=[dict(name=n, weight=w, items=i, skills=s) for n, w, i, s in DOMAINS],
            sources=SOURCES, forms=forms)
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
page = (HERE / "template.html").read_text()
page = page.replace("/*EXAM_JS*/", (HERE / "exam.js").read_text()).replace("__DATA__", blob)
(HERE / "index.html").write_text(page)
print(f"index.html {len(page) // 1024} KB")
