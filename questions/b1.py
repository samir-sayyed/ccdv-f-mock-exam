# Form B, domains 1-2
q("1.1", "The workflow that cannot follow the evidence",
  "An IT team built a nine-step workflow that diagnoses network faults. Each step is a fixed query followed by a Claude call. It solves 60% of tickets. In the other 40%, the useful next query depends on what the last one showed, and engineers then run between 3 and 25 further queries. All queries are read-only, and an engineer approves every repair. Which change fits the work best?",
  [("Let an agent choose its next read-only query from the results so far, within a limit on turns and spend, while people still approve the repairs.", "The path cannot be written down in advance, errors are cheap because queries only read, and the risky step keeps its human gate.")],
  [("Add more fixed steps to the workflow until it covers the longest case of 25 queries, so that each ticket follows one complete and known path.", "Most tickets would run many useless queries, and a fixed list still cannot react to a finding."),
   ("Add a branch after each step in which Claude picks one of three next steps, so that the workflow can adapt while its full path stays predefined.", "This is closer, but the branches still have to be foreseen, and a tree for 25 open-ended queries cannot be maintained."),
   ("Let an agent choose the queries and apply the repair as well, so that tickets are closed faster and engineers only review a summary each week.", "Choosing queries suits an agent. Removing approval from the risky step was not needed and breaks the current control.")],
  "\"Depends on what the last one showed\" and \"between 3 and 25\" describe a path that only appears at run time.",
  ["agents"])

q("1.1", "Five agents for one label",
  "A team routes support emails with five agents: a reader, a classifier, a critic, a policy checker and a writer of the final label. The output is one of eight labels. A run takes 40 seconds and costs 12 times as much as a single call. On the golden set it scores 94.1%, and a single call with a schema and six varied examples scores 94.3%. What should the team ship?",
  [("The single call with the schema and examples, with a simple code path for failures, because the extra agents add cost and delay but no quality.", "Start with the simplest design that meets the goal. The measurement shows that the extra structure earns nothing.")],
  [("The five agents running in parallel instead of in sequence, because this cuts the delay and keeps the benefit of having several points of view.", "The steps depend on each other, and the data show no benefit to keep."),
   ("The five agents with a smaller model for each of them, because the total cost then falls close to that of the single call with the larger model.", "This keeps the complexity and the delay, for a design that already scores no better."),
   ("The single call followed by the critic agent, because a second look at each label is a low-cost protection against any errors in the first call.", "Nothing shows that the critic improves the result, and the five-agent score suggests that it does not.")],
  "Compare the two scores first. Complexity has to pay for itself in a measured result.",
  ["agents", "develop_tests"])

q("1.1", "Twelve suppliers, one crowded context",
  "An agent compares 12 suppliers. For each one it reads about 30 documents and fills in the same ten-field profile. After the fifth supplier it starts to mix up facts between companies, and later profiles are thin. The profiles do not depend on each other, and only the final ranking needs all of them. Which structure addresses the problem?",
  [("Give each supplier to its own subagent, which returns only the ten-field profile with sources, and let the main agent rank the 12 profiles.", "The work splits into independent parts, isolation stops facts from mixing, and the main context receives 12 short profiles.")],
  [("Keep one agent, and compact the conversation after each supplier, so that the documents it has read are reduced before it starts on the next one.", "This slows the growth, but all suppliers still share one context, and each summary may lose or blend facts."),
   ("Give each of the ten fields to its own subagent, which reads all 360 documents and returns that field for every one of the 12 suppliers.", "Each subagent would read everything and mix suppliers again. The split follows the wrong boundary."),
   ("Give each supplier to its own subagent, which returns all of its documents and notes, and then the main agent can check every profile itself.", "Returning everything moves the crowding back into the main context.")],
  "Find the boundary where the parts do not depend on each other, then decide how little must cross it.",
  ["sdk_subagents", "subagents"])

q("1.1", "Where the approval belongs",
  "An agent handles supplier payments. It may prepare any payment, but a manager must approve those above 5,000 euros. Today the agent asks for approval in the chat, the manager replies \"ok\", and the agent then calls `send_payment`. An audit found a payment whose amount had changed after the approval. Which design meets the requirement?",
  [("Have `send_payment` check in code for an approval record that matches this exact payee and amount, and refuse the call when there is none.", "The check sits where the action happens and is tied to the exact values, so a later change makes the approval invalid.")],
  [("Have the agent repeat the payee and the amount in the chat before each payment, so that the manager can notice any change and reply again.", "The control still depends on the agent following a procedure and on the manager watching the chat."),
   ("Have the agent call `send_payment` first with a delay of one hour, and then the manager has time to cancel a payment that looks incorrect.", "This replaces approval with an option to object, which is not what the rule says."),
   ("Have a second agent compare the chat with each payment at the end of the day, and report every payment that does not match its approval.", "This finds the problem after the money has been sent.")],
  "The approval was for one set of values and the action used another. Bind the two in code at the point of execution.",
  ["agents", "guide"])

q("1.2", "Which two settings isolate the tenants?",
  "A company offers an Agent SDK assistant to many customers. All requests run on one host, in the same working directory, under one operating-system user, with the options below. Support sees answers that mention an engineer's personal CLAUDE.md rules and facts from other customers' sessions. Which TWO changes are needed to separate the customers?",
  [("Set `setting_sources` to an empty list, so that the user, project and local settings and the CLAUDE.md files on the host are not loaded at all.", "When this option is left out, the SDK reads the same files as the Claude Code command line, including personal ones."),
   ("Run each customer in a separate filesystem with automatic memory turned off, so that nothing written in one session can reach another customer.", "Automatic memory is stored by project directory and is read whatever the setting sources are, so shared storage leaks between customers.")],
  [("Add a line to the system prompt telling the agent to ignore any personal rules and any facts that do not belong to the current customer.", "The content would still be loaded. Isolation must not depend on the model ignoring what it can see."),
   ("Start each request with a new session id and never resume an earlier one, so that every customer begins with an empty conversation history.", "The history is not the leak. Settings files and memory are read into new sessions too."),
   ("Set the permission mode to `dontAsk`, so that the agent cannot read files outside the directory in which the customer's request is running.", "Permissions control tool calls. The settings and the memory are loaded at the start, without any tool call.")],
  "There are two leaks with two sources: files that configure the agent, and memory that the agent writes.",
  ["sdk_features"],
  '''options = ClaudeAgentOptions(
    cwd="/srv/assistant",
    system_prompt=PROMPT,
    allowed_tools=["Read", "Grep"],
)''')

q("1.2", "A report that says nothing went wrong",
  "A nightly Agent SDK job writes the agent's result to a report. On some mornings the report is empty, although the job has the status \"succeeded\". The code is shown below. On those nights the last message has the subtype `error_max_turns`. What should the developer change?",
  [("Check the subtype and `is_error` before using the result, and for a turn-limit stop mark the job incomplete and then resume or rerun it.", "A result message marks the end of the loop, not success. The code has to tell the two apart before it stores anything.")],
  [("Remove `max_turns` from the options, and then the agent always runs until it has finished and the last message always has a complete result.", "The limit protects against runaway cost. Other errors would still be stored as a success."),
   ("Use the text of the last assistant message when the result is empty, so that the report always contains whatever the agent had found by then.", "Partial work would be presented as a finished report, which hides the failure."),
   ("Run the same query again whenever the result is empty, up to three times, so that a temporary failure does not leave the report without text.", "The limit is reached for a reason, so a plain rerun would often stop at the same place and cost three times as much.")],
  "The code treats \"the loop ended\" as \"the task succeeded\".",
  ["sdk_loop"],
  '''async for m in query(prompt=PROMPT, options=ClaudeAgentOptions(max_turns=30)):
    if isinstance(m, ResultMessage):
        save_report(m.result or "")
        set_status("succeeded")''')

q("1.2", "A deny that the SDK does not see",
  "A developer writes the Python hook below for the Agent SDK. It should stop writes to `.env` files. The hook runs, and its log line appears for the right file, but the write goes ahead. Which change makes the hook block the call?",
  [("Put the decision inside `hookSpecificOutput`, together with the event name, because a decision at the top level of the result is not acted on.", "Fields that control the current operation belong in `hookSpecificOutput`. Outside it, the returned value has no effect on the call.")],
  [("Raise an exception in the callback instead of returning a value, because an error in a hook always stops the tool call that the hook is checking.", "By default, a failed callback does not block the action."),
   ("Register the callback under `PostToolUse`, because the decision can be applied only after the SDK has recorded the path that was written to.", "The file would already be written by then, so there would be nothing left to block."),
   ("Add `Write` to `allowed_tools`, because a hook can deny only those tools that have been approved in the options of the query beforehand.", "Hooks run for tool calls whether or not the tool is pre-approved.")],
  "The callback runs for the right file and returns a decision. Look at the shape of what it returns.",
  ["sdk_hooks"],
  '''async def protect_env(input_data, tool_use_id, context):
    path = input_data["tool_input"].get("file_path", "")
    if path.endswith(".env"):
        log.info("blocking %s", path)
        return {"permissionDecision": "deny",
                "permissionDecisionReason": "Cannot modify .env files"}
    return {}

hooks = {"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[protect_env])]}''')

q("1.2", "Paid twice after a restart",
  "A custom agent harness saves the conversation after every step. Last week the server crashed just after `send_payment` had succeeded and before the `tool_result` was saved. On restart, the harness found an unanswered `tool_use` block and ran it again, so a supplier was paid twice. Which change prevents this and still lets runs recover?",
  [("Pass the `tool_use` id to the payment service as an idempotency key, and then a repeated call returns the first result and pays once.", "The harness cannot know whether the call took effect. A stable key lets the service recognise the repeat.")],
  [("Save the conversation before each tool call as well as after it, so that the harness can see that a call was about to start when it crashed.", "The harness would still not know whether the payment had gone through."),
   ("Skip any unanswered `tool_use` block on restart, and tell Claude that the call has failed, so that a payment is never sent a second time.", "The payment did succeed. Reporting a failure would lead Claude to try again with a new call."),
   ("Ask Claude on restart whether the payment was already made, and run the tool again only if it answers that there is no sign of a payment.", "Claude sees the same incomplete history as the harness, so it can only guess.")],
  "The gap lies between doing the action and recording it. Only the system that performs the action can close it.",
  ["handle_tools", "guide"])

q("1.3", "Silence after a good tool call",
  "A custom loop calls a weather tool. The tool works, yet about a third of the turns end with `stop_reason: \"end_turn\"` and an empty content list. The message that returns the result is built as shown below. Which change corrects this?",
  [("Send only the `tool_result` block in that message, without the added sentence, so that Claude's next turn continues from the tool's output.", "Text added right after a tool result looks like a completed exchange, and Claude can respond by ending the turn with nothing.")],
  [("Send the same request again whenever the content is empty, up to three times, so that the user nearly always gets an answer in the end.", "A repeat of the same request has the same cause in it. This hides the pattern and adds cost."),
   ("Place the added sentence before the `tool_result` block, so that the result is the last thing that Claude reads before it writes an answer.", "Tool results must come first in the message. This order causes a 400 error."),
   ("Raise `max_tokens` on the request, so that Claude has enough room to write the answer after it has read the result that the tool returned.", "A token limit would give a different stop reason. Here the turn ended normally with no content.")],
  "The turn ends normally and empty, and the only unusual thing in the message is the extra sentence.",
  ["stop_reasons"],
  '''messages.append({"role": "user", "content": [
    {"type": "tool_result", "tool_use_id": call.id, "content": "14 C, rain"},
    {"type": "text", "text": "Here is the result of the tool."},
]})''')

q("1.3", "The critic who is never satisfied",
  "A writer agent drafts release notes and a critic agent reviews them. The loop ends when the critic replies \"approved\". Logs show between 9 and 22 rounds for each document. Human readers find no difference in quality between round 3 and the last round, and later comments contradict earlier ones. Which change corrects the pattern?",
  [("Give the critic a fixed checklist with a pass or fail for each item, end when all of them pass, and stop after three rounds in any case.", "The loop lacks a defined finish. Clear criteria make approval reachable, and the limit bounds the cost when it is not.")],
  [("Tell the critic to be less strict and to approve a draft unless it finds a serious problem, so that the loop ends in fewer rounds than now.", "\"Serious\" is still undefined, so the critic has no stable point at which to stop."),
   ("Give the critic the full history of its comments on each document, and then it stops raising points that contradict what it has said before.", "This may reduce contradictions, but there is still no condition that ends the loop."),
   ("Use a more capable model for the writer, so that its first draft leaves the critic with much less to say and the number of rounds goes down.", "Quality is already stable at round 3. The critic continues because it is always asked to find something.")],
  "Quality stops improving at round 3 and the loop goes on. Ask what would allow it to end.",
  ["agents"])

q("1.3", "Finished, says the agent",
  "An agent must update 12 service configurations. It often reports \"All services have been updated\" after 4 to 7 of them. The run has not reached any limit, and each finished update is correct. The list of 12 was given in the first message. Which change most reliably gets the whole task done?",
  [("Keep the 12 items in a status file that the agent updates, and use a Stop hook that blocks finishing while the check finds items still open.", "The file keeps the state in view, and code decides whether the work is complete, not the agent's own impression.")],
  [("Add a sentence to the prompt that says all 12 services are required, and that the agent must not stop until every one of them is updated.", "This helps a little, but the agent already believes that it has finished. Nothing compares that belief with the facts."),
   ("Raise the turn limit and the spending limit for the run, and then the agent has enough room to work through all 12 of the services in one go.", "No limit was reached. The agent stopped by choice."),
   ("Ask the agent to write a longer final report that lists every service, so that an incomplete run is easier for a person to notice afterwards.", "The report would come from the same mistaken belief, and the work would still be unfinished.")],
  "No limit was hit and each step is right. The judgement \"done\" is wrong, so take it out of the model's hands.",
  ["hooks", "sdk_hooks"])

q("1.3", "The subagents that report everything",
  "A code-audit agent starts eight subagents, one for each module. Each returns its full command output and notes, about 15,000 tokens. By the time the main agent writes the report, it has forgotten the severity scale given in the first message, and findings are ranked inconsistently. The details may be needed later for a few findings. Which correction fits best?",
  [("Have each subagent save its full notes to a file and return a short list of findings, so that the main agent can open the details if needed.", "The benefit of a subagent is that detail stays out of the parent context. A file keeps the detail available when it is needed.")],
  [("Have the main agent do the eight audits itself, one after another, so that the severity scale and all of the evidence are in the same context.", "This puts even more raw output into the main context than it has today."),
   ("Repeat the severity scale at the end of every subagent's report, so that the main agent reads it again just before it starts on the ranking.", "This treats one lost instruction, while 120,000 tokens of notes still crowd the context."),
   ("Run the subagents one after another rather than together, so that the main agent can deal with each report before it receives the next one.", "The same amount of text still ends up in the main context.")],
  "The subagents isolate the work and then undo the isolation when they report.",
  ["sdk_subagents", "context_windows"])

q("2.1", "JSON that arrives in pieces",
  "An app streams responses so that it can show progress while Claude prepares a tool call. The handler below raises `JSONDecodeError` on almost every tool call. Text streaming works. Which change fixes the handler and keeps the stream?",
  [("Join the `partial_json` strings for the block as they arrive, and parse the joined text once, when `content_block_stop` arrives for it.", "Each delta holds a fragment of the input. The text is complete JSON only when the block has ended.")],
  [("Parse each `partial_json` string inside a `try` block and ignore the failures, so that the last fragment that can be parsed gives the input.", "A single fragment is almost never the whole input, so the tool would get nothing or a wrong value."),
   ("Set `strict: true` on the tool, and then every fragment in the stream is checked against the schema and can therefore be parsed by itself.", "Strict mode governs the final input. It does not make each fragment valid JSON."),
   ("Turn off streaming for any request that includes tools, so that the input of each tool call arrives as one complete object in the response.", "This avoids the error by giving up the progress display that the app needs.")],
  "The word \"partial\" in the field name is the clue, together with the event that marks the end of the block.",
  ["streaming"],
  '''for event in stream:
    if event.type == "content_block_delta" and event.delta.type == "input_json_delta":
        args = json.loads(event.delta.partial_json)
        show_progress(args)''')

q("2.1", "Three kinds of unfinished work",
  "After a large batch has ended, the results contain the mix shown below. The current code stores the `succeeded` lines and submits everything else again in a new batch, every night. The same 410 requests have now failed five nights in a row. How should the code treat the other lines?",
  [("Submit the expired requests again as they are, and read the error on the errored ones, correcting the invalid requests before they are sent.", "Expired requests were never processed, so a repeat is right. Invalid requests fail the same way until their content is changed.")],
  [("Submit both groups again in much smaller batches, because a smaller batch is more likely to finish before its 24-hour limit has been reached.", "This may help the expired group, but the size of the batch has no effect on an invalid request."),
   ("Send both groups as synchronous requests with backoff, because the batch service has already shown that it cannot process these requests.", "The invalid requests would fail there too, and the expired ones would lose the batch discount without need."),
   ("Drop both groups after the first night and report them, because a request that a batch has not completed will not succeed if it is sent again.", "The expired requests are valid and would probably succeed. Dropping them loses work.")],
  "The result type says why each line has no answer, and the reasons call for different treatment.",
  ["batch", "errors"],
  '''succeeded   96,240
expired      3,350
errored        410   invalid_request_error: "max_tokens: must be greater than 0"''')

q("2.1", "Quotes and fields in one answer",
  "A compliance tool needs two things from each policy document: an answer whose citations point to exact passages, and a JSON record with fixed fields for the database. The developer turned on citations and a JSON output format in the same request, and the API returns a 400 error. Which design meets both needs?",
  [("Make one request with citations for the sourced answer, then a second one that turns this answer into the JSON record with the output format.", "Citations split the text into cited blocks, which conflicts with a strict JSON format. Two steps give each feature its own request.")],
  [("Make one request with the JSON format and a `source` field, and trust the passage that Claude writes there as proof of where the answer is from.", "A field that the model writes is not a checked pointer to the text. It can be wrong or paraphrased."),
   ("Make one request with citations, and ask in the prompt for valid JSON, so that the record can be parsed from the same text as the citations.", "The answer arrives in several cited blocks, and nothing guarantees that they form valid JSON."),
   ("Send the same request again with citations on only half of the documents, and then the output format and the citations no longer conflict.", "The conflict is between the two features, not the number of documents, and citations must be on for all documents or none.")],
  "Both features are right for the job. The error shows that they cannot share a request.",
  ["citations", "structured"])

q("2.1", "The drawing it cannot read",
  "An engineering app sends scanned drawings of 9,000 by 6,000 pixels to Claude and asks for the part numbers printed in small type. Large labels are read correctly, and small ones come back wrong or missing. A person can read all of them on the original scan. Which change is most likely to fix the small labels?",
  [("Cut each drawing into overlapping tiles that stay within the model's native image size, and send the tiles with a note of their positions.", "Images above the limit are scaled down before the model sees them, so small type is lost. Tiles keep the original detail.")],
  [("Save each drawing in a lossless format before sending it, and then the small type is not damaged by the compression of the image file.", "The image is still scaled down to the same size, so the small type still disappears."),
   ("Raise the effort setting for the request, so that the model spends more time on each part of the drawing before it lists the part numbers.", "More thinking cannot recover detail that is no longer in the image."),
   ("Ask Claude to zoom in on each label before it reads the number, and to mark as unclear any number that it is not able to read with certainty.", "Without a tool that supplies a crop, the model cannot zoom. The second half is useful but does not restore the labels.")],
  "Large type works and small type fails on a very large image. Ask what happens to its size before the model sees it.",
  ["vision"])

q("2.2", "Someone else's conversation",
  "A help-desk service uses the Agent SDK. Each message starts a new `query()` with the options below, so that follow-up questions keep their context. With one test user it works. In production, users sometimes get answers about another person's ticket. Which change fixes the cause?",
  [("Save the session id from each user's first result and pass it to `resume` on later messages, so that each user returns to their own session.", "The continue option picks up the most recent session in the directory, whoever it belongs to. Resuming by id selects the right one.")],
  [("Add the user's name to the system prompt on every message, so that the agent can tell whose conversation it has been asked to continue.", "The wrong history would still be loaded, now with a name that does not match it."),
   ("Process the messages one at a time through a queue, so that two users can never write to the session store in the same moment.", "Even in a strict sequence, the most recent session is often another user's."),
   ("Turn off the continue option and send only the new message, so that no history from any earlier conversation can reach the agent at all.", "The mix-up would stop, but follow-up questions would lose the context that they need.")],
  "It works with one user and fails with many. Ask how \"continue\" decides which session to continue.",
  ["sdk_sessions"],
  '''options = ClaudeAgentOptions(
    cwd="/srv/helpdesk",
    continue_conversation=True,
)''')

q("2.2", "The skill that stays at home",
  "A developer wrote a `db-report` skill in `~/.claude/skills/` and uses it every day in the terminal. A teammate and a scheduled cloud session both work in the same repository, and both report that the skill does not exist. The skill holds no personal data, and everyone who works in the repository should have it. What should the developer do?",
  [("Move the skill to `.claude/skills/` in the repository and commit it, so that it goes with the code to every clone and every cloud session.", "The personal folder exists on one machine only. A project skill reaches everyone who works from the repository.")],
  [("Add the path of the personal skill to the project's CLAUDE.md, so that Claude can find the file when someone asks for a database report.", "The path points to a folder on the developer's own machine, which others cannot reach."),
   ("Ask each teammate to copy the skill to their own `~/.claude/skills/` folder, and add a step to the cloud session that writes the same file.", "This could work for a day, but the copies would drift apart and each new person would need the same manual step."),
   ("Set `user-invocable: true` in the skill's frontmatter, so that other people and scheduled sessions are allowed to run it from the command menu.", "That field controls how a skill can be started. It does not share the file with anyone.")],
  "The same name works on one machine only. Ask where each surface looks for skills.",
  ["skills"])

q("2.2", "A value for every field",
  "A form reader extracts data from scanned applications with a strict schema in which all 14 fields are required strings. When a form has no fax number, the output contains a plausible one. Reviewers confirm that text which is on the form is read correctly. Which change to the request deals with the cause?",
  [("Allow null for each field that a form can leave out, and tell Claude to return null when the value is not printed on the form that it reads.", "The schema forces a string, so there was no valid way to say that the value is absent. Null provides one.")],
  [("Tell Claude not to invent any values, and leave the schema as it is, because the contract with the downstream system requires all 14 fields.", "The instruction conflicts with the schema, which still demands a string for every field."),
   ("Add a pattern for a valid fax number to the schema, so that any invented number is rejected because it does not have the right format.", "Invented numbers look plausible, so they would match the pattern."),
   ("Run the extraction twice and keep only the values that appear in both of the results, and then numbers which were invented are removed.", "Two runs can invent the same value or drop a correct one, at twice the cost, and the schema would still demand a string.")],
  "Values on the form are right and only absent ones are wrong. Ask what the schema permits when nothing is there.",
  ["structured", "hallucinations"])

q("2.3", "Nobody knows which prompt that was",
  "Support leads edit a production prompt in an admin page, and each change goes live at once. On Friday, complaint numbers rose. The team cannot say which version produced a given answer, what had changed, or whether the change had been tested. Which setup would have prevented the problem and made it easy to trace?",
  [("Keep prompts in version control and log the prompt version with every response, so that each answer can be traced to the text behind it.", "Review and tests stop a bad change, and the logged version links each answer to the exact text that produced it.")],
  [("Keep the admin page, and store a copy of the old prompt on each save, so that the team can restore the last version when complaints go up.", "This makes recovery easier, but changes would still go live untested, and answers could not be matched to a version."),
   ("Limit the admin page to two senior leads, so that changes are made less often and only by people who know the product and its customers well.", "Fewer editors means fewer changes, but each one is still untested and untraceable."),
   ("Log the full text of every request and response, so that the team can search the logs for the prompt behind any answer that gets a complaint.", "This gives a way to investigate, at a high storage and privacy cost, but it does not test a change before release.")],
  "The team lacks three things: a test before release, a history of changes, and a link from answer to version.",
  ["develop_tests", "guide"])

q("2.3", "A pull request that configures the reviewer",
  "A public repository runs `claude -p \"Review this change\"` in CI for pull requests from anyone. The job checks out the contributor's branch. A security engineer points out that a pull request could add a hook to `.claude/settings.json` or a server to `.mcp.json`. The review needs only to read files. Which change closes this path?",
  [("Run the review with `--bare` and an explicit list of read-only tools, so that hooks and MCP servers from the branch are never loaded at all.", "In print mode, a project's hooks and MCP servers run without a trust prompt. Bare mode skips that discovery.")],
  [("Run the review in plan mode, so that the agent can only read and propose, and nothing that a contributor has added is able to change a file.", "The mode limits the agent's own actions. A hook is a command that the harness runs, so it would still start."),
   ("Add a rule to CLAUDE.md that tells the agent to ignore hooks and servers which were added in the pull request that is being reviewed.", "Hooks are run by the harness and not by the model, and the contributor can edit CLAUDE.md as well."),
   ("Rely on the workspace trust dialog, because a folder that has not been trusted yet cannot start hooks or connect to servers of its own.", "There is no trust dialog in print mode, so nothing would ask.")],
  "The attacker controls configuration files, not the prompt. Ask what loads them, and when.",
  ["headless"])

q("2.3", "The fix that never arrives",
  "A team publishes an internal Claude Code plugin from a Git-based marketplace. Its `plugin.json` contains `\"version\": \"1.2.0\"`. On Monday the author corrected a faulty hook script and pushed the change to the plugin repository. By Thursday every developer still had the faulty hook, even after updating plugins. New installations get the fixed script. What is the cause and the right fix?",
  [("The version field keeps users on 1.2.0 until it changes, so raise it to 1.2.1 and make a version change part of every plugin release.", "A set version pins the plugin. Without a new number, an update sees nothing to install.")],
  [("The developers' settings files override the plugin's hook, so ask each of them to remove the hook section from their own personal settings.", "Hooks from several sources are combined. Nothing in the scenario points to personal settings."),
   ("The hook script is cached by each running session, so ask the developers to restart Claude Code in order to load the corrected hook script.", "After three days and an explicit update, running sessions do not explain why everyone is affected."),
   ("The marketplace has to be removed and added again after each push, because its list of plugins is read only once, when it is first added.", "The list was reached, as new installations show. The version number told existing users that nothing had changed.")],
  "New installations are right and existing ones are stale. Find what tells an existing installation to change.",
  ["plugins_ref", "plugins"])

q("2.4", "Long reports that time out",
  "A service makes non-streaming requests for reports of up to 30,000 output tokens. Short reports succeed. Long ones fail after several minutes with connection errors or a 504 `timeout_error`, and the SDK's retries then fail in the same way. The proxy closes connections that are idle for five minutes. Which change addresses the cause?",
  [("Stream the response and build the full text from the events, and as a result data keeps flowing while the long report is being written.", "A long non-streaming request sends nothing until it has finished, so the connection looks idle. Streaming avoids that.")],
  [("Raise the number of retries and the delay between them, so that a long report has more chances to finish before the job is given up.", "Each retry meets the same idle limit, so more attempts only add cost."),
   ("Lower `max_tokens` to a value that always finishes within five minutes, so that no request is able to reach the time limit of the proxy.", "This avoids the timeout by cutting off the long reports that the service has to deliver."),
   ("Send the request to a second model when the first one times out, so that a temporary problem with one model does not delay the report.", "The failure follows the length of the output, not the model, so the second model would time out as well.")],
  "The failures depend on length, and the connection is silent while the model writes.",
  ["errors", "streaming"])

q("2.4", "A rate limit with no end",
  "At 14:10 every request from a company starts to fail. The client retries with growing delays, as it does for any 429, and the queue grows for three hours. A logged response is shown below. Traffic was normal and well below the requests-per-minute limit. What should the client do with this response?",
  [("Stop retrying, pause the queue and alert the owner, because the limit is on spend and stays in force until someone changes it or it resets.", "The details name a spend limit, and there is no `retry-after` header. Waiting for seconds or minutes cannot clear it.")],
  [("Keep retrying with growing delays, but raise the maximum delay to 15 minutes, because the service will accept requests again after a pause.", "That is right for an ordinary rate limit. A spend limit is not cleared by a short pause."),
   ("Spread the requests across several API keys of the same organisation, because the limit is counted separately for each of the keys in use.", "Limits apply to the organisation or workspace, not to single keys, and this would try to get round a control on spending."),
   ("Lower `max_tokens` on every request, because the response shows that the output tokens have gone over the limit for the current minute.", "The error names spending, not output tokens per minute.")],
  "The status code is the familiar 429. The details and the missing header tell a different story.",
  ["rate_limits", "errors"],
  '''HTTP/1.1 429
(no retry-after header)
{"type": "error", "error": {"type": "rate_limit_error",
  "message": "...spend limit...",
  "details": {"error_code": "enforced_spend_limit_reached"}}}''')

q("2.4", "The fallback that hid a dead key",
  "A wrapper calls model A, and on any exception it calls model B with the same client. After a key rotation, all calls failed for two hours, but the only alert said \"fallback model in use\". The log shows 401 `authentication_error` from both models. Earlier incidents had shown 529 errors that model B did solve. How should the wrapper change?",
  [("Use the fallback only for overload and server errors, and raise an alert for 401, 403 and 400, because another model cannot repair those.", "A fallback helps when capacity is the problem. An invalid key or request fails on every model, so it needs a person.")],
  [("Give the fallback its own API key from a second workspace, so that model B keeps working when the key that is used for model A becomes invalid.", "This would have hidden the dead key for even longer, because the alert would still say only that the fallback is in use."),
   ("Retry model A three times before using the fallback, so that a short problem with the key has time to pass before the second model is called.", "An invalid key does not become valid through retries."),
   ("Remove the fallback, because the two hours of failure show that it makes errors harder to see and it does not protect the service from them.", "The fallback solved the earlier overload incidents. It only needs to be limited to the errors that it can solve.")],
  "Sort the two incidents by error class: one was about capacity, and the other was about identity.",
  ["errors"])

q("2.4", "A crash on a new kind of event",
  "A company wrote its own client for the streaming endpoint. It worked for months. After a feature was turned on, some streams failed with the `ValueError` raised below, although the text sent so far was correct. The team wants a client that survives future additions to the stream. Which change is right?",
  [("Ignore event types that the client does not know, and still treat an `error` event or a missing `message_stop` as a failure of the stream.", "The API can add event types, so clients must tolerate unknown ones. Real failures are still detected by the known signals.")],
  [("Add the new event type to the list of known events, and release the client again each time that the documentation names another one of them.", "This repairs today's case and leaves the client to crash on the next addition."),
   ("Catch the exception around the whole loop and return the text received so far, so that the user always sees at least a part of the answer.", "The stream would be cut at the first unknown event, and a partial answer would look like a complete one."),
   ("Turn off the new feature for this client, and then the stream contains only the event types that were known at the time it was written.", "This gives up the feature and does not protect the client from other additions.")],
  "The client treats \"unknown\" as \"broken\". Only one of the options changes that rule.",
  ["streaming"],
  '''handlers = {"ping": ignore, "message_start": on_start, "content_block_start": on_block,
            "content_block_delta": on_delta, "content_block_stop": on_block_end,
            "message_delta": on_message_delta, "message_stop": on_stop}
for event in events:
    if event["type"] not in handlers:
        raise ValueError(f"unexpected event {event['type']}")
    handlers[event["type"]](event)''')
