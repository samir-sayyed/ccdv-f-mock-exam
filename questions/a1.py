# Form A, domains 1-2. q(skill, title, stem, right, wrong, clue, sources, code)
q("1.1", "Fixed order under audit",
  "An insurer handles claims in five steps that regulation fixes in order: intake, sanctions check, coverage check, estimate, letter. A single agent with five tools does the work today. Auditors found that in 3% of claims the agent drafted the letter before the sanctions check, although the system prompt lists the order. Reading the intake form and writing the letter both need language understanding; the other steps call existing rules engines. Which design best meets the requirement?",
  [("Run the five steps from application code in the fixed order, and call Claude only inside the intake and letter steps, with each step's output logged.", "The path is known in advance and the order is a hard rule, so code should own the sequence. Claude stays where language work is needed, and each step leaves an audit record.")],
  [("Keep the single agent, and add a final review call in which a second Claude instance checks each transcript and flags any claim that was worked out of order.", "A review call detects some violations afterwards, and it is itself probabilistic. The letter has already been drafted by then."),
   ("Split the work across five subagents, one for each step, and let an orchestrating agent decide when each one should run, based on the claim so far.", "The orchestrator still chooses the order at run time, so the same failure remains with more cost and more moving parts."),
   ("Keep the single agent, raise its effort level, and restate the five steps at the end of the system prompt as a numbered checklist to complete in order.", "This may lower the 3% rate, but the order is still the model's choice. A regulated sequence needs a guarantee.")],
  "The order never varies and must hold every time. That points to a workflow with code in control, not an agent choosing its own path.",
  ["agents", "guide"])

q("1.1", "Where the harness may live",
  "A bank wants an agent that edits files, runs shell commands and calls two internal MCP servers while it repairs data pipelines. Policy states that conversation history and tool output may be stored only on bank systems. The platform team already runs hardened containers, and it does not want to write its own file and shell tools. Which option fits these constraints?",
  [("Run the Claude Agent SDK inside the bank's own containers, using its built-in file and shell tools and connecting the two internal MCP servers.", "The SDK supplies the loop and built-in tools, and it runs where the bank hosts it, so session history and tool output stay on bank systems.")],
  [("Use Claude Managed Agents with a self-hosted sandbox, and then shell commands and file edits run on bank machines while Anthropic runs the loop.", "This is the close one. Tools would run on bank machines, but the managed service still keeps the session and its event history, which the policy forbids."),
   ("Use the Messages API tool runner from the Anthropic SDK, so that the loop runs in the bank's containers and no session is stored by the service.", "The storage rule is met, but the tool runner only loops over tools you define. The team would have to write the file and shell tools."),
   ("Use Claude Managed Agents with a cloud sandbox, and have a scheduled job delete each session as soon as the pipeline repair has been completed.", "Deleting afterwards does not satisfy a rule about where data may be stored in the first place.")],
  "Two constraints decide it together: nothing may be stored outside the bank, and the team will not write its own file and shell tools.",
  ["sdk_overview", "managed"])

q("1.1", "Long jobs, no operations team",
  "A four-person startup wants an agent that clones a repository, runs a test suite and writes a migration report. Runs last 30 to 50 minutes and start whenever a customer clicks a button. The team has no container platform and nobody on call, its data has no residency limits, and customers must be able to send a correction while a run is in progress. Which runtime is the best fit?",
  [("Claude Managed Agents, with one session per run in a hosted sandbox, and customer corrections sent to the running session as further user events.", "The service supplies the loop, the sandbox and a stateful session that accepts new events, which removes the infrastructure the team cannot operate.")],
  [("The Claude Agent SDK, started inside the web server's request handler, with the customer's browser holding the connection open until the run ends.", "A 50-minute run tied to a web request fails on timeouts and deploys, and the team would still have to build isolation for the shell commands."),
   ("The Message Batches API, with one request per customer click, because the jobs are long and each result can be collected when processing ends.", "A batch request is a single model call. It cannot clone a repository, run tests over many turns or accept a correction."),
   ("Claude Code in headless mode on a spare office machine, with a scheduler that starts the next queued customer run when the previous one finishes.", "This creates the operations burden the team wants to avoid, runs customers one at a time and gives no clean way to steer a run.")],
  "No operations capacity, long stateful runs and mid-run steering all match a managed, sandboxed runtime.",
  ["managed"])

q("1.1", "Parallel edits that disagree",
  "An orchestrator splits a refactor of a payments module across six subagents, one per file. Each runs in its own git worktree, so the merges are clean, yet the build fails every time. Each subagent has invented a slightly different signature for the same shared `Charge` interface. Reading and understanding the files takes 80% of the run time. Which change to the decomposition most directly fixes the failure and keeps most of the speed gain?",
  [("Let subagents analyse the files in parallel and report back, then have one agent settle the interface and make the dependent edits in sequence.", "Reading is independent, so it parallelises safely. The interface is a shared decision, so one context should make it and apply it.")],
  [("Keep the six subagents, and move each of them to a more capable model, and then they are more likely to infer the same signature from the code.", "Each subagent still decides alone. A stronger model does not let one isolated context see what another has chosen."),
   ("Keep the six subagents, and add a seventh that reads all of the merged files afterwards and rewrites whichever signatures do not match the others.", "This repairs the symptom after the conflicting work is done, and the repair agent must redo the dependent edits anyway."),
   ("Split the work further, with one subagent for each function, so that every context stays small and each signature has only one possible author.", "Finer splitting creates more isolated decisions about the same interface, which makes the disagreement worse.")],
  "The worktrees already solve file clashes. What remains is a shared design decision being made in six separate contexts.",
  ["sdk_subagents", "agents"])

q("1.2", "The refund log that is sometimes missing",
  "A support agent built with the Claude Agent SDK calls an `issue_refund` tool. Finance requires a ledger entry for every refund that succeeds. The system prompt tells Claude to call `write_ledger` after each refund, and Claude does so about 96% of the time. The missing entries follow no pattern. Which change makes the ledger entry reliable?",
  [("Register a PostToolUse hook that matches `issue_refund` and writes the ledger entry from the tool's input and result, with no action by Claude.", "The hook runs in the harness after each successful call, so the entry no longer depends on the model choosing to act.")],
  [("Register a Stop hook that asks Claude to look back over the session and call `write_ledger` for any refund that does not yet have an entry.", "The hook fires reliably, but the repair is still left to the model's judgement, so entries can still be missed."),
   ("Register a PreToolUse hook that matches `issue_refund` and writes the ledger entry from the tool's input just before the refund is attempted.", "This is deterministic but wrong. It would record refunds that then fail, and finance asked for refunds that succeed."),
   ("Move the instruction into the description of `issue_refund`, stating that every successful call must be followed by a call to `write_ledger`.", "Guidance on the tool is stronger than a distant prompt line, but it is still guidance. The result stays below 100%.")],
  "\"Every refund that succeeds\" needs two things: code that always runs, and a point in the cycle after success is known.",
  ["hooks", "sdk_hooks"])

q("1.2", "A guard that reports but does not block",
  "A team uses the settings and script below to stop Claude Code from writing to `infra/prod/`. In testing, the message appears in the hook output, yet the file is still changed. Which change makes the guard work?",
  [("Exit with code 2 when the path matches, because any other non-zero code is treated as a non-blocking hook error and the tool call goes ahead.", "For PreToolUse, exit code 2 blocks the call and passes stderr to Claude. Exit code 1 is reported, but the call continues.")],
  [("Register the same script under PostToolUse, because the path of the edited file is only final once the Write or Edit call has been completed.", "PostToolUse runs after the file has changed, so it cannot prevent the write."),
   ("Change the matcher to `*`, because a matcher that lists two tool names is compared as one literal string and so does not match either tool.", "The message appears, so the hook is already firing. The matcher is not the fault."),
   ("Print the message to stdout rather than stderr, because Claude reads only stdout when it decides whether it should carry on with a tool call.", "The exit code decides whether the call is blocked. Moving the message to stdout changes nothing about the outcome.")],
  "The hook runs and prints its message, so matching and timing are fine. The only thing left is how it signals a block.",
  ["hooks"],
  '''// .claude/settings.json
"hooks": { "PreToolUse": [ { "matcher": "Write|Edit",
  "hooks": [ { "type": "command", "command": "python3 .claude/guard.py" } ] } ] }

# .claude/guard.py
import json, sys
path = json.load(sys.stdin)["tool_input"]["file_path"]
if "infra/prod/" in path:
    print("Writes to infra/prod are not allowed", file=sys.stderr)
    sys.exit(1)
sys.exit(0)''')

q("1.2", "Two calls, one result",
  "The loop below works in most conversations. When a user asks about two orders at once, the next request fails with a 400 error saying that `tool_use` ids were found without `tool_result` blocks immediately after. Which change fixes the defect without slowing down the cases that already work?",
  [("Run every `tool_use` block in the response, and return all of the matching `tool_result` blocks together in the single user message that follows.", "One response can hold several tool calls. Each needs its own result, matched by id, in the next user message.")],
  [("Catch the 400 error in the loop, wait for a short backoff period, and send the same request again with the same list of messages as before.", "The request is malformed, so the same messages will fail in the same way every time."),
   ("Disable parallel tool use on the request, and then Claude returns one call in each response and the existing handler can stay as it is now.", "This would stop the error, but it adds a round trip for each extra call and gives up the parallelism that users benefit from."),
   ("Append a separate user message for each `tool_use` block, each with one `tool_result`, so that the results arrive in the order of the calls.", "All results for one assistant turn belong in one user message. Spreading them out breaks the pattern the API expects.")],
  "`next(...)` takes only the first tool call. The error names ids that never received a result.",
  ["parallel", "handle_tools"],
  '''while True:
    resp = client.messages.create(model=MODEL, max_tokens=4096,
                                  tools=TOOLS, messages=messages)
    messages.append({"role": "assistant", "content": resp.content})
    if resp.stop_reason != "tool_use":
        break
    call = next(b for b in resp.content if b.type == "tool_use")
    result = run_tool(call.name, call.input)
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": call.id, "content": result}]})''')

q("1.2", "Read-only in name only",
  "A nightly review agent must never change files. It runs unattended in a disposable checkout with the options below. One morning the diff shows that the agent used `Edit` on three files. Which change gives the behaviour the team intended?",
  [("Set the permission mode to `dontAsk`, so that reads and the listed tools still run, while any call that would need approval is denied outright.", "`allowed_tools` only pre-approves. With `dontAsk`, a call that nothing has approved is denied, which suits an unattended run.")],
  [("Add a `can_use_tool` callback that returns deny for `Edit` and `Write`, and leave the permission mode and the list of allowed tools unchanged.", "In `bypassPermissions` mode, calls are approved before the callback is consulted, so this callback would almost never run."),
   ("Extend the system prompt to say that the agent is a read-only reviewer, and that calling `Edit` or `Write` is never acceptable in this job.", "Prompts shape what Claude tries to do. They do not change what the harness allows."),
   ("Rename the option to `tools_allowed`, because the SDK silently ignores an option that it does not recognise and so approved every tool call.", "`allowed_tools` is the real Python option. It is working as documented, but it does not restrict anything.")],
  "`allowed_tools` is a pre-approval list, not a restriction, and `bypassPermissions` approves everything that is not on it.",
  ["sdk_permissions"],
  '''options = ClaudeAgentOptions(
    system_prompt="Review the diff and report problems.",
    allowed_tools=["Read", "Grep", "Glob"],
    permission_mode="bypassPermissions",
    max_turns=40,
)''')

q("1.3", "The search that never ends",
  "A research agent sometimes uses its whole budget on one step. The trace below is typical: the same call repeats until the run hits its turn limit. The index has no document about the topic. Which change corrects the behaviour at its cause?",
  [("Return an explicit result saying that nothing matched, with the filters used and what to try or conclude next, and stop repeated identical calls.", "An empty list gives Claude nothing to act on. A clear result lets it change the query or report the gap, and the repeat check is a backstop.")],
  [("Raise the turn limit and the spending limit for this agent, so that it has room to move on to its other steps after the search has finished.", "The loop makes no progress, so more room only lets it repeat the same call for longer."),
   ("Delegate each search to a subagent with its own context window, and then repeated results do not build up in the main agent's conversation.", "This protects the main context, but the subagent would receive the same empty result and loop in the same way."),
   ("Clear old tool results from the context once there are more than three, so that the agent is not distracted by the searches it has already run.", "Removing the evidence of earlier attempts makes repetition more likely, not less.")],
  "Same input, same empty output, every turn. The tool result carries no information that could change the next decision.",
  ["handle_tools", "sdk_loop"],
  '''turn 11  tool_use    search_docs {"query": "tariff code 8471 exemption"}
turn 11  tool_result []
turn 12  tool_use    search_docs {"query": "tariff code 8471 exemption"}
turn 12  tool_result []
...
turn 60  result      subtype=error_max_turns''')

q("1.3", "Stops after saying what it will do",
  "A custom agent often ends early. It writes a sentence such as \"I'll check the inventory first\" and then the run finishes with no tool result. The logs show that these final responses contain a text block followed by a `tool_use` block. The loop's exit test is shown below. Which change corrects the behaviour?",
  [("Decide from `stop_reason`: keep looping while it is `tool_use`, and treat the text in the same response as commentary rather than as an answer.", "A response can contain both text and a tool call. The stop reason says which state the turn is in.")],
  [("Ask Claude in the system prompt to call tools without writing any text first, so that a text block appears only when the task has been completed.", "This makes the faulty test work more often, but one sentence of commentary would break the loop again."),
   ("Check whether the last text block ends with a closing phrase such as \"done\", and keep looping until that phrase has appeared in a response.", "Matching phrases in free text is a fragile signal, and the API already reports the state directly."),
   ("Send a user message that says \"continue\" when a run ends in under three turns, and then the agent has another chance to make its tool call.", "The tool call was already made and never answered. A new user message without its result would be rejected.")],
  "The final responses do contain a `tool_use` block. The loop leaves because it sees text, not because Claude has finished.",
  ["stop_reasons", "handle_tools"],
  '''text = [b.text for b in resp.content if b.type == "text"]
if text:
    return "\\n".join(text)      # finished
run_tools_and_continue(resp)''')

q("1.3", "The subagent that missed the rule",
  "In a planning session the user tells the main agent that customer data may not leave the EU region. Later the main agent delegates with the prompt \"Review the storage design against the constraints above and list any problems.\" The subagent returns a tidy report that approves a US backup bucket. When the main agent does the same review itself, it catches the problem. What should change?",
  [("Write the region rule and the design's location into the delegation prompt, because the subagent starts with its own context and not this one.", "A subagent does not see the parent's conversation. \"The constraints above\" pointed to nothing it could read.")],
  [("Have the subagent return its full transcript rather than a summary, so that the main agent can notice any rule that was not applied in the review.", "This fills the main context with detail and still leaves the subagent unaware of the rule."),
   ("Give the subagent a more capable model and a higher effort level, because it failed to reason through a rule that the main agent applied correctly.", "The main agent succeeded because it had the rule in its context, not because it reasoned better."),
   ("Run two subagents on the same review and compare their reports, so that a rule missed by one of them is likely to be picked up by the other one.", "Both would receive the same incomplete prompt and miss the same rule.")],
  "The main agent succeeds and the subagent fails on the same task. The difference is what each one can see.",
  ["sdk_subagents", "subagents"])

q("1.3", "Every morning starts from zero",
  "An agent works on a large migration in one session per day. Each session starts fresh, and by design the previous transcript is not loaded. Reviewers notice that on most days the agent proposes an approach that was rejected earlier in the week, and that it re-runs checks that have already passed. Within a single day its work is good. Which pattern is missing?",
  [("A progress record outside the conversation, which the agent updates as it works and reads first, holding decisions, rejected options and status.", "The gap is between sessions, so the state has to live somewhere that outlasts a session and is read at the start of the next one.")],
  [("Compaction during the session, with a lower trigger, so that decisions made early in the day are summarised before the context window fills up.", "Compaction helps within one long session. Nothing from it carries into a session that starts fresh."),
   ("A longer prompt cache lifetime, so that the context built up on one day is still available when the next day's session sends its first request.", "Caching lowers the cost of repeating a prefix that you send again. It does not remember content that you do not send."),
   ("A planner subagent that proposes three approaches each morning and scores them, and then a weak approach is filtered out before any work starts.", "Without a record of what was rejected and why, the planner can propose the same rejected approach.")],
  "Quality is good within a day and lost between days. That is missing memory, not poor context handling within a session.",
  ["context_windows", "context_editing"])

q("2.1", "Right answers on the wrong products",
  "A retailer sends 60,000 product descriptions to the Message Batches API each night and writes the results to its catalogue before 6 a.m. The batch completes on time with no errors. After launch, customers report descriptions that belong to other products. The loader reads the results file line by line and updates products in the order they were submitted. Which change fixes the defect?",
  [("Give each request a `custom_id` derived from the product id, and use that value on each result line to choose which product record to update.", "Batch results can come back in any order. The `custom_id` is the supported link between a request and its result.")],
  [("Split the job into 60 smaller batches of 1,000 products and submit them one after another, so that each results file is short and stays in order.", "Order is not guaranteed within a small batch either, so the mismatch would remain."),
   ("Sort the result lines by completion time before loading them, and then they line up again with the order in which the requests were submitted.", "Completion order has no fixed relation to submission order, so sorting by it cannot restore the mapping."),
   ("Move the job to synchronous requests with a pool of workers, so that each response is returned to the same worker that sent the request for it.", "This would work, but it gives up the batch discount and adds rate-limit handling to avoid a one-line mapping fix.")],
  "The content is right and the pairing is wrong. The loader assumes an order that the API does not promise.",
  ["batch"])

q("2.1", "A research answer that stops halfway",
  "An application uses a server-side web search tool. For broad questions, users sometimes see two paragraphs and no conclusion. The logs show HTTP 200, `stop_reason: \"pause_turn\"`, and output well under `max_tokens`. The code handles `end_turn` and `tool_use`, and it shows anything else to the user as the final answer. What should the code do with these responses?",
  [("Append the assistant content to the messages unchanged and send the request again with the same tools, so that Claude can finish its paused turn.", "`pause_turn` means that a server-side tool loop reached its iteration limit. Sending the content back lets the turn continue.")],
  [("Raise `max_tokens` on the request and run the question again from the start, so that the answer has enough room to reach its conclusion.", "Output was well under the limit, and a token stop would be reported as `max_tokens`."),
   ("Add a user message with a `tool_result` block for each search in the response, and then send the request again so that Claude can continue.", "Server tools run on Anthropic's side. The client does not return results for them, and the API would reject these blocks."),
   ("Send the original messages again after a short exponential backoff, because a paused turn shows that the service was temporarily overloaded.", "Overload is reported as an error, not as a stop reason on a successful response. A restart also discards the work already done.")],
  "The stop reason names the state exactly: paused, not finished, not truncated and not failed.",
  ["stop_reasons"])

q("2.1", "All thinking, no answer",
  "After a team raised the effort setting on an analysis endpoint, about 8% of responses reach the user as empty strings. A logged example is shown below. Simple questions still work. Which explanation and fix match the evidence?",
  [("Thinking used the whole output allowance before any text was written, so raise `max_tokens` to leave room for the answer, or lower the effort.", "Thinking tokens count toward `max_tokens`. Higher effort means more thinking, and the hard questions run out first.")],
  [("Claude declined to answer these questions, so show the user a refusal message and send the request again with the question phrased differently.", "A refusal has its own stop reason. This response stopped at the token limit."),
   ("The thinking text is hidden in the response, so request summarised thinking, which moves the unused tokens back to the answer that follows it.", "The display setting changes what you can see, not how many tokens are generated or counted."),
   ("The context window is full, so shorten the conversation history before each request until the input and the output fit in the window together.", "The input is only 2,310 tokens. The limit that was reached is the output limit set on the request.")],
  "`output_tokens` equals `max_tokens`, and the only block in the content is thinking.",
  ["adaptive", "stop_reasons"],
  '''request   max_tokens=4096  thinking=adaptive  effort=high
response  stop_reason="max_tokens"
          content=[{"type": "thinking", ...}]
          usage={"input_tokens": 2310, "output_tokens": 4096}''')

q("2.1", "History that loses the tool call",
  "A chat service stores each conversation in a database and rebuilds `messages` for every request. Chats without tools work. As soon as Claude uses a tool, the next request fails with a 400 error about an unexpected `tool_use_id` in a `tool_result` block. The save code is shown below. Which change fixes the failure?",
  [("Store the full list of content blocks from each response, and replay that list unchanged as the assistant message when rebuilding the history.", "The `tool_result` refers to a `tool_use` block that was never saved. Replaying every block restores the pair.")],
  [("Leave out the `tool_use_id` field when building the `tool_result` block, so that the API matches each result to the latest call by its position.", "The id is required. The API does not match results by position."),
   ("Send the tool output as plain text in the next user message, so that the stored history never needs to contain any tool blocks from a response.", "The error would disappear, but Claude would see an answer to a call that is missing from its history, and tool use would degrade."),
   ("Store the conversation under a session id and send only that id with the new message, and then the API loads the earlier blocks on its own side.", "The Messages API is stateless. The client sends the history that it wants Claude to see.")],
  "Only text survives the save, so the stored history contains an answer to a question that no longer exists.",
  ["handle_tools"],
  '''text = "".join(b.text for b in resp.content if b.type == "text")
db.save(chat_id, role="assistant", content=text)

for call in (b for b in resp.content if b.type == "tool_use"):
    db.save(chat_id, role="user", content=[{
        "type": "tool_result", "tool_use_id": call.id,
        "content": run_tool(call)}])''')

q("2.2", "The number that must not leave",
  "A lending app sends the full customer record to Claude to draft a support reply. The record includes the national ID number, which drafts never need. Legal has confirmed one rule: the ID number must not be sent to any outside processor. The system prompt already says never to mention it, and no draft has ever contained it. Which change meets the rule?",
  [("Build the request on the server from an allowlist of the fields a draft needs, so that the ID number is never part of the content that is sent.", "The rule concerns what crosses the boundary. Only removing the field before the request satisfies it.")],
  [("Add a server-side filter that scans every draft for the ID number and blocks the reply if it is found, as a second layer behind the prompt.", "This controls what reaches the customer. The number has already been sent to the outside processor."),
   ("Arrange zero data retention for the organisation, so that the ID number is not kept after the response to the request has been returned to the app.", "Retention is about storage after processing. The rule forbids sending the number at all."),
   ("Place the customer record inside tagged sections, and mark the ID number as confidential, so that Claude can tell which values it must ignore.", "The field is still inside the request, so the rule is still broken whatever the model does with it.")],
  "The rule says \"sent\", not \"shown\". Output controls and prompt instructions act after the data has crossed the boundary.",
  ["guide", "jailbreaks"])

q("2.2", "Good in the app, bland in the product",
  "A product manager tuned a prompt in a Claude Project until the answers had the right tone and structure. A developer copied the final user message into a Messages API call that uses the same model. The API answers are correct, but they ignore the house style and the layout differs. What best explains the difference, and what should the developer do?",
  [("The Project's instructions and the app's own system prompt are not part of the API call, so put the needed instructions in the `system` field.", "An API request contains only what you send. The behaviour tuned in the app depended on context that was not copied.")],
  [("The API samples more randomly than the app does, so lower the randomness of the request until its answers match the style seen in the Project.", "Sampling changes wording from run to run. It does not remove a house style consistently."),
   ("The app remembers the manager's earlier chats, so replay that full chat history in `messages` on every request to bring the same style back.", "The style came from the Project's instructions. Replaying an old chat is costly and ties the product to one person's conversation."),
   ("The API serves a smaller variant of the model by default, so choose a higher tier until the answers match the ones that the manager approved.", "The scenario states that it is the same model. The missing part is the instructions.")],
  "Same model, same user message, different surface. Look at what the surface was adding.",
  ["prompting", "guide"])

q("2.2", "A file id from the browser",
  "A multi-tenant document app uploads customer files through the Files API, using one workspace for all tenants. The browser keeps the returned `file_id` and sends it with each question. A tester changes the id in the request and receives a summary of another tenant's contract. Which change closes the hole?",
  [("Keep file ids on the server, record the owner of each one, and check the signed-in tenant against that record before adding it to a request.", "A file can be used by any key in the workspace, so the API will not separate tenants. The application must check ownership.")],
  [("Create a separate API key for each tenant in the same workspace, and then a file uploaded with one key cannot be read by using another key.", "Files belong to the workspace, not to the key. Another key in the same workspace can still use them."),
   ("Tell Claude in the system prompt which tenant is signed in, and instruct it to refuse any document that appears to belong to someone else.", "Access control left to the model's judgement is not enforcement, and the contract has already been loaded into the request."),
   ("Encrypt the file id before sending it to the browser and decrypt it on return, so that a tester is not able to guess the id of another file.", "This hides the id but does not check who owns it. A token copied from another tenant would still work.")],
  "The app trusts an identifier supplied by the client, and the API's own boundary is the workspace, not the tenant.",
  ["files"])

q("2.3", "Works on the laptop, denied in CI",
  "A developer's script runs `claude -p \"Run the tests and fix failures\"`. On the laptop it works without questions. In CI, with the same repository and Claude Code version, the JSON result lists several permission denials for `npm test`. The developer once chose \"Yes, and don't ask again\" for that command. Which change makes the CI run work with the least added access?",
  [("Pass `--allowedTools` with the specific test command and the edit tool in the CI step, because the saved approval exists only on the laptop.", "The approval was written to `.claude/settings.local.json`, which stays out of git. CI needs its own narrow, explicit grant.")],
  [("Run the CI step with `--dangerously-skip-permissions`, because nobody is present in CI to answer the prompts that Claude Code would raise.", "It would run, but it approves almost every action when only one command and file edits were needed."),
   ("Add a line to CLAUDE.md stating that `npm test` is always approved in this repository, so that both environments read the same instruction.", "CLAUDE.md guides Claude. It does not change permission rules."),
   ("Copy the developer's `~/.claude/settings.json` to the CI runner, because approvals for shell commands are saved in the user's settings file.", "That approval is saved per project in the local settings file. Copying user settings also brings unrelated personal configuration.")],
  "\"Don't ask again\" saved a rule somewhere. The question is which file holds it and whether that file reaches CI.",
  ["settings", "permissions", "headless"])

q("2.3", "The review bot that changed overnight",
  "A CI job runs `claude -p --model sonnet` to label pull requests by risk. Nothing in the repository or the workflow changed, yet from Tuesday the share of \"high risk\" labels doubled. The team found that the `sonnet` alias had moved to a newer release that day. Their golden set of 200 labelled pull requests had not been run since spring. Which change best prevents a repeat?",
  [("Pin the full model ID in the workflow, and change it only through a pull request that must pass the golden set on the new release first.", "Pinning stops silent changes, and the gate turns each upgrade into a tested decision.")],
  [("Keep the alias, and add several labelled examples to the prompt, so that the labels stay stable when the alias moves to a newer release.", "Examples may reduce drift, but the model would still change without notice or a test."),
   ("Keep the alias, and alert the team when the share of high-risk labels moves by more than 20% from the average over the last month.", "An alert is useful, but it fires only after wrong labels have reached developers."),
   ("Pin the full model ID in the workflow, and leave it there for good, and then the labels never change again for a reason outside the team.", "Pinning alone leaves no path for upgrades, and models are eventually retired. The change then arrives under pressure and untested.")],
  "Two gaps caused this: a reference that can move by itself, and an evaluation that nobody has to run.",
  ["model_config", "develop_tests"])

q("2.3", "One setting, three environments",
  "A pull request adds `\"model\": \"claude-opus-5-5\"` to the committed `.claude/settings.json`. Today that file sets no model. Dev 1 has a model in `~/.claude/settings.json`. Dev 2 has a model in `.claude/settings.local.json`. CI runs `claude -p --model claude-haiku-5-5`. No managed settings exist. After the merge, whose sessions change to the new model?",
  [("Only Dev 1's sessions change, because the project file outranks user settings, while local settings and the command-line flag both outrank it.", "Precedence from high to low is managed, command line, local project, shared project, user.")],
  [("Dev 1's and Dev 2's sessions both change, because a committed project file outranks every personal file, while the command-line flag outranks it.", "Local project settings are personal, but they outrank the shared project file. Dev 2 keeps the local value."),
   ("Only the CI runs change, because developers' personal settings always outrank shared ones, while CI has no personal settings file of its own.", "The CI run passes a flag that outranks the project file, and user settings rank below project settings."),
   ("All three environments change, because settings are merged in the order they are read and the committed project file is always read last of all.", "Settings have a fixed precedence. The shared project file is near the bottom of it, above user settings only.")],
  "Place each environment's setting on the precedence ladder and compare it with the shared project file.",
  ["settings"])

q("2.4", "One handler for every failure",
  "An integration wraps each Claude call in a handler that catches any API error and retries five times with a fixed one-second delay. During a busy hour the team collects the log below. Which redesign follows the documented meaning of these errors?",
  [("Fail at once on the 400, wait for the `retry-after` time on the 429, and use growing, jittered delays with a limit for the 529 responses.", "The three errors mean different things: a bad request, a rate limit with a stated wait, and temporary overload.")],
  [("Retry all three with growing, jittered delays and a limit, because spacing the retries out is safe for every kind of error an API can return.", "Backoff is right for overload, but the 400 will never succeed, and the 429 already states how long to wait."),
   ("Fail at once on the 400 and the 429, because both are client errors in the 4xx range, and use growing delays only for the 529 responses.", "A 429 is a 4xx code but it is temporary. Failing at once drops work that would succeed after the stated wait."),
   ("Switch to a fallback model on all three, because a second model has its own capacity and so can accept a request that the first one rejected.", "The oversized prompt is still invalid, and the fallback hides the rate limit instead of respecting it.")],
  "Read each line: one can never succeed, one tells you when to come back, and one is temporary with no stated time.",
  ["errors", "rate_limits"],
  '''400 invalid_request_error  "prompt is too long"            x5 identical attempts
429 rate_limit_error       retry-after: 22                 x5 attempts in 5 s
529 overloaded_error       "Overloaded"                    x5 attempts in 5 s''')

q("2.4", "The branch that never runs",
  "The team wants rate-limited jobs to go back on the queue and every other API error to be reported. In production, rate-limited jobs are reported as failures and never queued again. The handler is shown below, and the Anthropic SDK defines `RateLimitError` as a subclass of `APIStatusError`. Which change fixes this?",
  [("Move the `RateLimitError` clause above the `APIStatusError` clause, so that the more specific exception is tested before its parent class.", "Python runs the first matching clause. The parent class catches the 429 before the specific clause is reached.")],
  [("Add `max_retries=5` to the client, so that the SDK absorbs the rate limits itself and the handler only ever sees the remaining API errors.", "More retries make the case rarer, but a 429 that outlasts them still goes to the wrong branch."),
   ("Replace both clauses with `except Exception`, and look for the text \"rate\" in the error message to decide whether to queue the job again.", "Matching message text is fragile, and the broad clause would also hide programming errors."),
   ("Change the first clause to `APIConnectionError`, because a request that is rate limited is closed before any HTTP status code is returned.", "A rate limit is returned as HTTP 429 with a status. Connection errors cover requests that received no response.")],
  "The handler has the right branches in the wrong order.",
  ["errors"],
  '''try:
    msg = client.messages.create(**params)
except anthropic.APIStatusError as e:
    report_failure(job, e.status_code, e.message)
except anthropic.RateLimitError as e:
    queue.requeue(job, delay=int(e.response.headers.get("retry-after", 30)))''')

q("2.4", "HTTP 200 and half a report",
  "A service streams long reports and saves the text to storage. It checks the HTTP status before reading the stream. During an incident, 40 saved reports end mid-sentence. The logs show status 200 for all 40, and each raw stream ends with `event: error` and `overloaded_error`. The SDK's automatic retries did not run. Which change handles this case correctly?",
  [("Treat an `error` event, or a stream that ends without `message_stop`, as a failed request: do not save it as final, and then retry or resume.", "Once streaming starts, the status is already 200, so failures arrive as events. Completion must be judged from the stream.")],
  [("Increase the SDK's `max_retries` value, and then an overloaded response is tried again more times before any text is written to the storage.", "Automatic retries cover failures before the stream starts. They did not run here, and a higher count would not change that."),
   ("Check that the status code is still 200 after the last event has been read, and discard the report if the code has changed since the start.", "An HTTP status is sent once, at the start. It cannot change during the response."),
   ("Compare the length of each report with the average for its type, and generate again any report that is shorter than half of that average.", "A length guess misses long truncated reports and repeats short valid ones. The stream already states that it failed.")],
  "The failure happened after a successful status. The only evidence of it is inside the stream.",
  ["streaming", "errors"])

q("2.4", "The contract that Claude cannot open",
  "An app lets users upload contracts and ask questions about the text. PDFs work. When a user uploads a .docx file, the upload to the Files API succeeds and returns an id, but the Messages request that puts this id in a `document` block fails with a 400 error. Retrying does not help. Which change fixes .docx support for this use case?",
  [("Convert the .docx file to plain text, or to PDF when its layout and images matter, before it is used in the `document` block of the request.", "A `document` block accepts PDF and plain text. Storing a file of another type does not make it readable in that block.")],
  [("Send the same file id in an `image` block instead, so that Claude reads the pages of the contract visually rather than as structured text.", "Image blocks accept image formats. A .docx file is not one, so this request would also be rejected."),
   ("Send the .docx file as base64 data inside the `document` block, and then the request does not depend on the type that was stored at upload.", "The block does not support the format, however the bytes are delivered."),
   ("Wait until the uploaded file has been processed and then send the request again, because a new file id is not usable for the first few seconds.", "The upload is complete and the error is permanent. The format is the problem, not timing.")],
  "Upload and use are separate steps. The upload accepts the file, and the content block then rejects its type.",
  ["files"])
