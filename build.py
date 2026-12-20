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
    "aws_platform": ("Claude Platform on AWS", P + "build-with-claude/claude-platform-on-aws"),
    "bedrock": ("Claude in Amazon Bedrock", P + "build-with-claude/claude-in-amazon-bedrock"),
    "vertex": ("Claude on Google Cloud", P + "build-with-claude/claude-on-vertex-ai"),
    "managed_sessions": ("Managed Agents sessions", P + "managed-agents/sessions"),
    "managed_env": ("Managed Agents environments", P + "managed-agents/environments"),
    "managed_events": ("Managed Agents event stream", P + "managed-agents/events-and-streaming"),
    "vaults": ("Managed Agents vaults", P + "managed-agents/vaults"),
    "pdf": ("PDF support", P + "build-with-claude/pdf-support"),
    "eager": ("Fine-grained tool streaming", P + "agents-and-tools/tool-use/fine-grained-tool-streaming"),
    "search_results": ("Search results", P + "build-with-claude/search-results"),
    "mid_system": ("Mid-conversation system messages", P + "build-with-claude/mid-conversation-system-messages"),
    "web_search": ("Web search tool", P + "agents-and-tools/tool-use/web-search-tool"),
    "code_exec": ("Code execution tool", P + "agents-and-tools/tool-use/code-execution-tool"),
    "memory_tool": ("Memory tool", P + "agents-and-tools/tool-use/memory-tool"),
    "programmatic": ("Programmatic tool calling", P + "agents-and-tools/tool-use/programmatic-tool-calling"),
    "strict": ("Strict tool use", P + "agents-and-tools/tool-use/strict-tool-use"),
    "messages": ("Working with messages", P + "build-with-claude/working-with-messages"),
    "thinking": ("Thinking", P + "build-with-claude/thinking"),
    "wif": ("Workload identity federation", P + "manage-claude/workload-identity-federation"),
    "usage_api": ("Usage and cost API", P + "manage-claude/usage-cost-api"),
    "prompt_leak": ("Reduce prompt leak", P + "test-and-evaluate/strengthen-guardrails/reduce-prompt-leak"),
    "deprecations": ("Model deprecations", P + "about-claude/model-deprecations"),
    "sdk_input": ("Agent SDK approvals and user input", C + "agent-sdk/user-input"),
    "sdk_streaming": ("Agent SDK streaming input", C + "agent-sdk/streaming-vs-single-mode"),
    "sdk_structured": ("Agent SDK structured outputs", C + "agent-sdk/structured-outputs"),
    "sdk_mcp": ("MCP in the Agent SDK", C + "agent-sdk/mcp"),
    "sdk_prompt": ("Agent SDK system prompts", C + "agent-sdk/modifying-system-prompts"),
    "sdk_hosting": ("Hosting the Agent SDK", C + "agent-sdk/hosting"),
    "sdk_secure": ("Securely deploying agents", C + "agent-sdk/secure-deployment"),
    "sdk_cost": ("Agent SDK cost tracking", C + "agent-sdk/cost-tracking"),
    "remote": ("Remote Control", C + "remote-control"),
    "cloud": ("Claude Code in the cloud", C + "claude-code-on-the-web"),
    "managed_settings": ("Managed settings", C + "managed-settings"),
    "plugin_deps": ("Plugin dependencies", C + "plugin-dependencies"),
    "cli": ("CLI reference", C + "cli-reference"),
    "best_practices": ("Claude Code best practices", C + "best-practices"),
    "commands": ("Commands", C + "commands"),
    "output_styles": ("Output styles", C + "output-styles"),
    "cc_costs": ("Manage Claude Code costs", C + "costs"),
    "sandboxing": ("Sandboxing", C + "sandboxing"),
    "mcp_http": ("MCP transports overview", M + "specification/2026-07-28/basic/transports"),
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


# Part of the key for saved sittings. Change a form's date whenever its option order changes,
# or old answers would be marked against the new order.
VERSIONS = {"A": "2026-12-18"} | dict.fromkeys("BCDE", "2026-12-20")


def spread(form, order):
    """Give every group of eight single-answer questions each key letter twice, with no letter three times in a row."""
    rng = random.Random(f"ccdvf-spread-{form}")
    singles, keys = [x for x in order if x["select"] == 1], []
    while len(keys) < len(singles):
        block = [0, 1, 2, 3] * (2 if len(singles) - len(keys) > 4 else 1)
        rng.shuffle(block)
        run = keys[-2:] + block
        if not any(a == b == c for a, b, c in zip(run, run[1:], run[2:])):
            keys += block
    for x, k in zip(singles, keys):
        right = next(o for o in x["options"] if o["ok"])
        x["options"].remove(right)
        x["options"].insert(k, right)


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
    if form != "A":  # Form A keeps its first order, because it has saved sittings
        spread(form, order)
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
    # Guessing by wording alone must stay near chance (.25).
    for cue in (r"because|so that", r", and ", r"and then|as a result"):
        for want in (True, False):
            hit = 0
            for x in (x for x in qs if x["select"] == 1):
                pool = [a for a in x["options"] if bool(re.search(cue, a["t"])) is want] or x["options"]
                hit += sum(a["ok"] for a in pool) / len(pool)
            if hit / s > .36:
                bad.append(f"options {'with' if want else 'without'} /{cue}/ are right too often: {hit / s:.2f}")
    seq = [next(i for i, a in enumerate(x["options"]) if a["ok"]) for x in qs if x["select"] == 1]
    if form != "A" and any(Counter(seq[i:i + 8]) != Counter([0, 1, 2, 3] * 2) for i in range(0, len(seq) - 7, 8)):
        bad.append("key letters are not spread evenly")
    pos = Counter(seq)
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
data = dict(versions=VERSIONS, minutes=120, domains=[dict(name=n, weight=w, items=i, skills=s) for n, w, i, s in DOMAINS],
            sources=SOURCES, forms=forms)
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
page = (HERE / "template.html").read_text()
page = page.replace("/*EXAM_JS*/", (HERE / "exam.js").read_text()).replace("__DATA__", blob)
(HERE / "index.html").write_text(page)
print(f"index.html {len(page) // 1024} KB")
