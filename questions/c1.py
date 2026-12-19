# Form C, domains 1-2
q("1.1", "Four kinds of request, one long prompt",
  "A telecom company answers all customer messages with one 6,000-token prompt. It covers billing, outages, cancellations and device setup. Each time the team improves the billing rules, the outage answers get worse. A message nearly always belongs to exactly one of the four types, and each type has its own tools. Which design fits best?",
  [("Classify each message first, then send it to a separate prompt with only the rules and tools for that type, plus a default path for unclear ones.", "Distinct categories that can be recognised reliably are the case for routing. Each prompt can then be tuned without harming the others.")],
  [("Keep the single prompt, but put each of the four rule sets in its own XML section, and as a result the model can find the section which applies to it.", "Clear sections help, but all rules still share one prompt, so a change for one type can still affect the others."),
   ("Let an agent with all of the tools plan its own steps for each message, so that it can combine the four rule sets in whatever way is needed.", "Messages belong to one type, so open-ended planning adds cost and variation without a need for it."),
   ("Send every message to all four specialised prompts in parallel, and let a fifth call choose the best of the four answers for the customer.", "This runs three useless calls for each message and adds a judging step that can choose wrongly.")],
  "One message, one type, and improvements that interfere with each other.",
  ["agents"])

q("1.1", "Retention rules decide the runtime",
  "A hospital group wants an agent that works for up to an hour on each case. Its contract requires zero data retention at the model provider, and session transcripts may be stored only in the hospital's own database. The team likes Claude Managed Agents because it has little operations experience. Which choice meets the requirements?",
  [("Run the agent loop on the hospital's own infrastructure with the Agent SDK, and write the transcripts to the hospital's database.", "Cloud-hosted Managed Agents sessions are stateful, and their transcripts stay with the provider until they are deleted, so the retention rule decides.")],
  [("Use Managed Agents and delete each session when it has finished, because a deleted session leaves nothing behind at the model provider.", "The transcript would still be stored while the session exists, which is not zero retention."),
   ("Use Managed Agents and remove the patients' names from each prompt, because the retention rule applies only to data that identifies people.", "The stem states a rule for transcripts and retention. It makes no exception for text without names."),
   ("Use the Message Batches API for each step of the case, because a batch is stateless and so satisfies the rule on retention by its design.", "Batches store requests and results for a time, and they do not suit an interactive agent loop.")],
  "The preference is for less operations work. The contract is a hard limit. Check the limit first.",
  ["managed", "managed_sessions", "sdk_hosting"])

q("1.1", "The translation that a reviewer can improve",
  "A publisher translates legal brochures. Human editors can say exactly what is wrong with a draft, and when Claude receives such comments, its second version is clearly better. The quality criteria are written down. A draft takes one call, and the publisher accepts up to four calls for each brochure. Which pattern suits this work?",
  [("A loop in which one call writes the draft and another checks it against the criteria, and returns comments until it passes or two rounds are used.", "Clear criteria and measurable gains from feedback are the two conditions for an evaluator-optimizer loop.")],
  [("A router that sends each brochure to one of several translation prompts, chosen by the legal topic that the first call finds in the text.", "Nothing in the stem shows that different topics need different prompts. The gain comes from feedback."),
   ("A group of four translators that work in parallel on the same brochure, with code that keeps the longest of the four translations each time.", "Length is no measure of quality, and the written criteria would not be used at all."),
   ("An agent with a web browser that researches each legal term for as long as it wants, and then writes the final translation in one single step.", "Open-ended research is not the need that is described, and it has no limit that fits four calls.")],
  "Feedback helps, and the criteria are explicit. Look for the pattern that uses both.",
  ["agents"])

q("1.1", "Which two reasons favour the fixed workflow?",
  "A bank must decide how to automate loan-file checks. Each file goes through the same seven checks. The regulator asks the bank to show, for any file, which checks ran and in what order. A wrong approval is very costly. One architect proposes an autonomous agent, and another proposes a coded workflow with Claude calls inside some steps. Which TWO facts argue most strongly for the workflow?",
  [("The same seven checks apply to every file, so the path is known in advance and nothing is gained by letting a model choose the next step.", "Agents earn their cost when the path cannot be predicted. Here it is fixed."),
   ("The regulator wants proof of which checks ran and in what order, which code can guarantee while a model's own choice of steps cannot.", "An audit rule on the order of steps needs deterministic control of the order.")],
  [("The files contain long documents, and an agent cannot read long documents, while a workflow can pass them to Claude without any limit on size.", "Both designs call the same models with the same context windows."),
   ("The bank uses several tools, and tools can be called only from a workflow, because an agent has to work from the text in its context alone.", "Agents are defined by their use of tools in a loop, so this is false."),
   ("The checks need good judgement on unclear cases, and only a workflow can call Claude for a judgement in the middle of a business process.", "Both designs can use Claude's judgement. This does not separate them.")],
  "Keep only facts that are true and that separate the two designs.",
  ["agents", "guide"])

q("1.2", "The approval box that never opens",
  "A developer builds a desktop tool on the Agent SDK. Before a shell command that changes something runs, the user should confirm it in a dialog. The options are shown below. Commands such as `rm` and `git push` run correctly, but the dialog never appears, and the log shows that `ask_user` is never called. Which change makes the dialog appear for such commands?",
  [("Remove `Bash` from `allowed_tools`, and then shell commands are no longer approved in advance and reach the `can_use_tool` callback.", "An allow rule settles the call before the callback is consulted. The callback sees only calls that nothing earlier has decided. Read-only commands still run without a question.")],
  [("Set the permission mode to `bypassPermissions`, so that the SDK leaves every decision about a tool call to the `can_use_tool` callback.", "That mode approves calls by itself, so the callback would be skipped even more often."),
   ("Add `Bash` to `disallowed_tools` as well, and then the two lists disagree and the SDK has to ask the callback to settle the conflict.", "A deny rule wins at once. The command would be refused and the callback still not called."),
   ("Tell Claude in the system prompt to request confirmation before it uses the shell, so that the SDK knows that it must call the callback.", "The callback is triggered by the permission flow in code, not by what the prompt says.")],
  "The callback is last in the order of checks. Find what decides the call before it.",
  ["sdk_permissions", "sdk_input"],
  '''options = ClaudeAgentOptions(
    allowed_tools=["Read", "Grep", "Bash"],
    can_use_tool=ask_user,
)''')

q("1.2", "Only the path should change",
  "A PreToolUse hook should move all file writes into a sandbox folder. It returns the output below. The tool call now fails, because the `Write` tool reports that its `content` field is missing. Without the hook, writes work, but they go to the original path. What has to change in the hook?",
  [("Return the complete tool input with the new path, because `updatedInput` replaces the whole input and does not merge with the original one.", "The hook sends only `file_path`, so every other field of the call is lost.")],
  [("Return the new path under `tool_input` at the top level of the result, because `updatedInput` can be used only for shell commands.", "`updatedInput` inside `hookSpecificOutput` is the right place, and it works for other tools too."),
   ("Change the decision from \"allow\" to \"ask\", because a changed input takes effect only after a user has confirmed the new version of the call.", "The changed input did take effect. That is why the content is missing."),
   ("Move the hook to PostToolUse, because the content of the file is added to the tool input only after the PreToolUse hooks have finished.", "The content is in the original input from the start, and after the event the file would already be written.")],
  "The path was changed and the content disappeared. Ask whether the new input is merged or replaces the old one.",
  ["sdk_hooks"],
  '''return {"hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "allow",
    "updatedInput": {"file_path": "/sandbox" + path},
}}''')

q("1.2", "A coding bot without its habits",
  "A team moves a bug-fixing job from `claude -p` to the Agent SDK. The model, tools and repository are the same. The new version is less careful: it skips the usual code conventions and gives unsafe shell commands less thought. The options set only `model` and `allowed_tools`. Which change restores the earlier behaviour most directly?",
  [("Set the system prompt to the `claude_code` preset, because without it the SDK uses a minimal prompt that leaves out most of that guidance.", "The command line uses the full Claude Code prompt. The SDK's default covers little more than tool calling.")],
  [("Raise the effort level in the options, because the SDK runs each request at the lowest level unless a program sets another value for it.", "The stem describes missing guidance, not shallow thinking, and nothing says that the effort differs."),
   ("Copy the repository's README into the first message, because the SDK cannot read any files from the working directory until it is told to.", "The agent has the same tools and repository, so it can read files as before."),
   ("Add `Bash` and `Edit` to the list of denied tools, because the command line refuses unsafe commands by blocking these two tools by default.", "A bug-fixing job needs these tools, and the command line does not block them by default.")],
  "Same model, same tools, same files. What else does the command line send with every request?",
  ["sdk_prompt"])

q("1.2", "The limit that stops one turn early",
  "An Agent SDK task needs exactly three rounds of tool calls and then a written answer. The developer sets `max_turns=3`. In tests, all three tool rounds succeed, but there is no final answer, and the result has the subtype `error_max_turns`. Which explanation and fix are correct?",
  [("The final text-only response counts as a turn too, so set the limit to at least four, and handle the limit error in the code as well.", "Each round of tool calls is one turn, and the closing answer is one more.")],
  [("Each tool call and each tool result count as one turn, so set the limit to six and keep the result handling in the code as it is now.", "If results counted separately, the run would have stopped after the second call. All three rounds ran."),
   ("The limit applies to the whole session and not to one query, so start a new session for each task and leave the limit set to three turns.", "A new session with the same limit would stop at the same point."),
   ("The third tool returned too much text for one turn, so shorten its output and leave the limit at three, which is enough for the task.", "The subtype names the turn limit. Nothing in the stem points to the size of an output.")],
  "Count what happened: three tool rounds succeeded, and the answer is what is missing.",
  ["sdk_loop"],
  '''turn 1  tool_use search     -> result ok
turn 2  tool_use read_page  -> result ok
turn 3  tool_use read_page  -> result ok
result  subtype=error_max_turns  num_turns=3''')

q("1.3", "The same broken call, forty times",
  "An operations agent calls `restart_service` and gets the result `Error: service name must be lowercase`. It calls the tool again with the same name in capitals, and does so 40 times until the budget is used up. The harness shortens each error to `Tool failed` before it adds it to the conversation. Which change corrects the pattern?",
  [("Pass the full error message back as the tool result, so that the agent can see what is wrong, and stop a run that repeats the same failure.", "The agent repeats itself because it never sees the reason. The limit protects against the cases where the reason does not help.")],
  [("Add growing delays between the failed calls, so that the service has enough time to recover before the agent tries to restart it once more.", "The error concerns the form of the name. Time does not change it."),
   ("Raise the budget of the agent, so that it has enough attempts to find the right form of the name by trying out different versions of it.", "The agent is not trying different versions. It has no hint that the name is the problem."),
   ("Remove the failed calls from the conversation, and then the agent is not confused by a long list of errors when it plans its next step.", "The agent would know even less and would make the same call again.")],
  "Compare what the tool returned with what the agent was shown.",
  ["handle_tools", "define_tools"],
  '''tool returned   Error: service name must be lowercase
agent was shown Tool failed
next call       restart_service(name="BILLING-API")   # the same again''')

q("1.3", "Three helpers, the same article",
  "A research agent starts three subagents with the tasks \"research the chip shortage\", \"look into the chip shortage\" and \"find facts about semiconductor supply\". All three return nearly the same summary from the same articles, and questions about car makers remain open. Each subagent works correctly. What should be changed?",
  [("Have the lead agent give each subagent its own question and say what the others cover, because a subagent sees only its own task text.", "Subagents start without knowledge of each other. Only the task text can keep them apart.")],
  [("Give the three subagents access to each other's conversations, so that each can see which articles the others have opened and avoid them.", "Subagents run in separate contexts. The overlap can be prevented before they start."),
   ("Run five subagents in place of three, so that it becomes more likely that at least one of them will look at the question of the car makers.", "More copies of the same vague task lead to more copies of the same answer."),
   ("Use a larger model for the subagents, so that each one notices by itself that its summary will repeat what the others have already found.", "A subagent cannot notice this, because it never sees the others' work.")],
  "Read the three task descriptions as a subagent that knows nothing else.",
  ["sdk_subagents", "agents"])

q("1.3", "Cleared, fetched, cleared again",
  "An agent compares a 9,000-token price list with each of 60 offers. To save context, old tool results are cleared automatically, and only the latest three are kept. The trace shows `get_price_list` before almost every comparison. The run costs more than it did before clearing was turned on. Which change keeps the benefit?",
  [("Exclude the price list tool from clearing, so that this result stays in the context while the offers already used are removed.", "The price list is needed throughout, and the offers only once. Clearing should treat the two differently.")],
  [("Turn clearing off completely, so that the price list is fetched only once and all of the 60 offers stay in the context until the end.", "This stops the repeated calls but brings back the growth that clearing was meant to prevent."),
   ("Keep the latest ten results in place of three, so that the price list is cleared less often and has to be fetched fewer times in each run.", "It would still be cleared and fetched again several times over 60 offers."),
   ("Tell the agent in its prompt not to fetch the price list more than once, so that it works with what it remembers from its first reading.", "After clearing, the list is no longer in the context, so the agent would have to guess the prices.")],
  "One result is used 60 times and the others once. The clearing rule does not know that.",
  ["context_editing"])

q("1.3", "Yesterday's fact in today's answer",
  "A support agent keeps notes in a memory folder between sessions. In May it noted \"refunds take 14 days\". In June the policy page changed to 7 days. The agent still tells customers 14 days, and the trace shows that it reads its note and never opens the policy page. Which correction suits this pattern best?",
  [("Keep only stable facts in memory and have the agent read policies from their source, because a copied policy goes out of date unnoticed.", "Memory is a copy and goes stale. Facts that change and have an owner should be read where they are maintained.")],
  [("Delete the whole memory folder every night, so that the agent begins each day without any notes that might have become wrong since then.", "This removes useful memory too, and a note can still be wrong on the day that it is written."),
   ("Ask the agent to add a date to each note, so that customers can see how old the information is and decide whether they want to rely on it.", "This passes the problem on to the customer. The agent would still state the old rule."),
   ("Give the agent a larger context window, so that its notes and the policy page can both be loaded in full at the start of every session.", "The size is not the problem. The agent chose an old copy over the source.")],
  "The agent did what its memory told it. Ask which kinds of fact belong there.",
  ["memory_tool", "agents"])

q("2.1", "Thinking blocks that were tidied up",
  "An app uses thinking together with tools. Before it stores the assistant message, it removes every `thinking` block whose text is empty, \"to save space\". The next request, with the tool results, fails or gives answers that ignore the earlier reasoning. Which change is right?",
  [("Store and send back the assistant's content blocks exactly as they were received, including thinking blocks that have an empty text field.", "An empty text only means that the text is not displayed. The signature carries the reasoning that has to be passed back.")],
  [("Turn thinking off for each request that has tool results in it, so that the app no longer needs to keep any of the thinking blocks at all.", "This gives up reasoning between tool calls to avoid a storage step that was wrong."),
   ("Replace each empty thinking block with a short summary of the reasoning, and then the model can follow what it had planned to do before.", "Blocks must be returned unchanged. An edited block does not match its signature."),
   ("Send only the tool results and leave out the assistant message, so that no incomplete thinking block can ever reach the API on that turn.", "A tool result must follow the message with its tool call, so this request would be rejected.")],
  "The text field is empty, but the block is not. Look at its other field.",
  ["thinking", "handle_tools"])

q("2.1", "The chart that nobody mentions",
  "A service extracts the text from PDF reports with a library and sends that text to Claude. Questions about paragraphs are answered well. Questions such as \"Which region declined in the chart on page 4?\" get the answer that there is no such information. The reports are 30 pages long and have no password. What should the developer change?",
  [("Send the PDF itself as a document block, because Claude then receives each page as an image, together with the text that is on the page.", "The extraction step keeps the words and drops the charts. With the original file, both are available.")],
  [("Ask Claude in the prompt to look more closely at the charts, because the text of a report always has the data that its charts are based on.", "The text that was sent contains no chart data, as the answers show."),
   ("Increase the effort level for questions on charts, because a visual question needs more reasoning than a question about a paragraph does.", "More reasoning cannot find information that was never sent."),
   ("Split the extracted text into one request per page, because Claude can then give its full attention to the page that has the chart on it.", "The text of page 4 would still be without its chart.")],
  "Follow the chart through the pipeline, and find the step where it is lost.",
  ["pdf", "vision"])

q("2.1", "Half price, sometimes too late",
  "A company creates 8,000 product texts each evening. The job starts at 18:00, and a partner collects the texts at 20:00 without exception. The developer moved the job to the Message Batches API, which usually finishes within an hour. On two evenings the batch took longer, and the partner received nothing. What should the team do?",
  [("Use normal requests for the texts that are due at 20:00 and the batch for work that can wait, because a batch may take up to 24 hours.", "The batch service promises completion within 24 hours, not within two. A fixed deadline needs a path that can meet it.")],
  [("Keep the batch, but split it into 80 smaller batches of 100 texts each, because small batches are guaranteed to finish within one hour.", "There is no such guarantee. Smaller batches have the same 24-hour limit."),
   ("Keep the batch, but send it a second time at 19:00 when it has not finished, because the second copy will be handled with higher priority.", "A second copy gets no priority and doubles the work."),
   ("Keep the batch, but ask for shorter product texts, because the time that a batch needs depends only on the number of its output tokens.", "The time also depends on the load of the service, which the team does not control.")],
  "\"Usually\" and \"without exception\" cannot both describe the same job.",
  ["batch"])

q("2.1", "The result without a question",
  "An app keeps only the last 30 messages of each conversation. Most requests work. Some fail with a 400 error that says a `tool_result` block has no matching `tool_use` block in the previous message. The failures appear only in long conversations in which tools were used. Which change fixes the cause?",
  [("Cut the history only at safe points, and as a result a message with a tool call and the message with its result stay or go together.", "The limit sometimes removes the call and leaves its result as the first message. The pair must stay whole.")],
  [("Turn the `tool_result` block into plain text whenever the API returns this error, and then send the same request to the model once again.", "This hides the cause, and the model would see an unexplained piece of data as if the user had written it."),
   ("Raise the number of messages from 30 to 60, because tool calls need more history than other messages before the API is able to match them.", "The same cut can fall between a call and its result at any number."),
   ("Retry the request with a short delay, because the API needs a moment to store a tool call before it accepts the result that belongs to it.", "The API does not store the conversation. Each request must carry both blocks.")],
  "It depends on where the cut falls. Picture message 31 and message 30 on either side of it.",
  ["handle_tools", "messages"],
  '''history = history[-30:]
response = client.messages.create(model=MODEL, max_tokens=2000,
                                  tools=TOOLS, messages=history)''')

q("2.2", "The rules file that the API never reads",
  "A team keeps its support rules in a `CLAUDE.md` file. In Claude Code, test conversations follow them perfectly. The team then deploys a web service that calls the Messages API, with the same file in the root folder of the service. The live assistant ignores all of the rules. Why, and what should they do?",
  [("The Messages API reads no files from the server, so the service must load the rules itself and send them in the `system` parameter each time.", "Loading CLAUDE.md is a feature of Claude Code and the Agent SDK. A plain API request contains only what the code puts into it.")],
  [("The file is in the wrong folder for a web service, so it has to be moved to `.claude/` before the Messages API is able to find it there.", "No folder works, because the API does not look for files at all."),
   ("The file is loaded, but the API treats it as advice, so its rules must be written in capital letters to have the same weight as before.", "Nothing is loaded, so the wording makes no difference."),
   ("The file is loaded only for the first user after a deployment, so the service must be restarted for each new conversation that it handles.", "The service has no such loading step. A restart would change nothing.")],
  "Ask which program read the file in the tests.",
  ["memory", "messages"])

q("2.2", "The cloud session that lost its tools",
  "A developer uses Claude Code locally with an MCP server for tickets, which they added for their own user, and with permission rules in `~/.claude/settings.json`. They start the same task as a cloud session on the same repository. Claude says that it has no ticket tool, and the personal rules do not apply. What is the cause, and what is the right correction?",
  [("A cloud session works from a clone of the repository, so settings that the task needs must be committed in the project's own configuration.", "User-level files stay on the developer's machine. What is in the repository travels with the clone.")],
  [("A cloud session starts with an older version of Claude Code, so the developer must update the version that is installed on the laptop first.", "The laptop's version has no effect on the cloud session, and the version is not the issue."),
   ("A cloud session needs a moment to copy the user's settings, so the developer should wait for some minutes and then ask for the tool again.", "User settings are not copied at all, so waiting does not help."),
   ("A cloud session does not support MCP servers or permission rules, so the developer has to do every task with tickets on the laptop itself.", "Project configuration in the repository does reach a cloud session. Only the place of the settings was wrong.")],
  "Ask where each setting is stored, and what a fresh clone on another machine contains.",
  ["cloud", "settings"])

q("2.2", "The assistant that forgets every answer",
  "A developer moves from a chat product to the Messages API. They send one user message and get a good reply. They then send only the next user message, \"And how much is the second one?\", and Claude asks what is meant. The developer looks for a parameter that turns on memory for the conversation. What should they be told?",
  [("The Messages API keeps no conversation state, so the app has to store the turns and send the earlier ones again with every new request.", "Each request is independent. The message list is the conversation.")],
  [("The Messages API keeps the state for each API key, so the app needs one key per user, and then the conversations do not mix with each other.", "Keys identify the caller and carry no conversation state."),
   ("The Messages API keeps the state while caching is on, so the app needs a cache breakpoint on the first message to keep the conversation.", "Caching lowers the cost of a repeated prefix. The prefix still has to be sent."),
   ("The Messages API keeps the state only with a system prompt, so the app needs one that tells Claude to remember the whole conversation.", "An instruction cannot bring back messages that are not in the request.")],
  "The chat product did something for the developer that the API leaves to the app.",
  ["messages"])

q("2.3", "The update that renamed a tool",
  "Plugin `deploy-kit` uses a tool from plugin `secrets-vault`, which another team maintains. Its `plugin.json` lists the dependency as `\"secrets-vault\"`. Last night, version 3.0 of that plugin renamed the tool, and `deploy-kit` stopped working for everyone who updated. Version 2.1 was tested and works. What should the author of `deploy-kit` change?",
  [("Declare the dependency with a version range such as `~2.1.0`, so that users stay on tested releases until the range is widened on purpose.", "A bare name accepts any version. A range keeps users on releases that the author has tested.")],
  [("Copy the files of `secrets-vault` into `deploy-kit`, so that the other team's releases can no longer change the tools which the plugin needs.", "The copy would receive no security fixes, and users could end up with two versions of the same tools."),
   ("Ask each user to turn off plugin updates on their machine, so that everybody stays on the version which they had installed before last night.", "This stops all updates for all plugins and depends on every user."),
   ("Raise the version of `deploy-kit` itself to 3.0, so that the two plugins have the same number and are therefore installed as a matching pair.", "Equal numbers have no meaning. The dependency would still accept any version.")],
  "The dependency is a bare name. Ask which versions that allows.",
  ["plugin_deps"],
  '''{
  "name": "deploy-kit",
  "version": "1.4.0",
  "dependencies": ["secrets-vault"]
}''')

q("2.3", "Two settings files, one surprise",
  "The shared project settings and a developer's local settings are shown below. The developer expects that only their own allow rule is active, because local settings are stronger than project settings. In fact, `npm run build` runs without a prompt as well, and the model is `opus`. Which statement explains both results?",
  [("Permission rules from all files are combined, while a single value such as `model` is taken from the file with the highest precedence.", "Lists are merged across scopes, so both allow rules apply. A single value can have only one winner, here the local one.")],
  [("Project settings win for permission rules, while local settings win for the model, because a team must be able to control permissions.", "The local allow rule is active as well. The project did not win, the two lists were joined."),
   ("The file that was saved last wins for each key, so the project file must have been changed after the developer wrote their local file.", "The time of saving plays no part in precedence."),
   ("Local settings replace the project file completely, so the build command must have been allowed earlier in the user settings file.", "If the local file replaced everything, this would need a further rule that the stem does not mention.")],
  "One key holds a list and the other a single value.",
  ["settings", "permissions"],
  '''.claude/settings.json        {"model": "sonnet",
                              "permissions": {"allow": ["Bash(npm run build)"]}}
.claude/settings.local.json  {"model": "opus",
                              "permissions": {"allow": ["Bash(npm test)"]}}''')

q("2.3", "Same code, another cloud",
  "An app that works with the first-party Claude API must also run on Amazon Bedrock for one customer. The developer changes the credentials and the base URL and leaves the model string as `claude-sonnet-5-5`. Every call fails because the model is not found. The app also uses a beta feature that was announced last week. What should the developer plan for?",
  [("Use the platform's own client and model ID, and check the feature list for that platform, because new features can arrive there later on.", "Bedrock has its own identifiers and release schedule, so both the model string and the beta feature need checking.")],
  [("Add retries with growing delays to the calls, because a model that has just been turned on for an account needs some time to be found.", "The identifier is wrong for this platform, so each retry would fail in the same way."),
   ("Keep the model string, but send the first-party API key in a second header, because Bedrock forwards the request to Anthropic's own API.", "AWS operates Bedrock with its own authentication. It does not forward requests with that key."),
   ("Keep all of the code and pin an older version of the SDK, because older versions use the same model names on each of the cloud platforms.", "Model identifiers are set by the platform and do not become equal through an older SDK.")],
  "Credentials and URL were changed. Ask what else differs between the two platforms.",
  ["bedrock", "aws_platform", "models"])

q("2.4", "Everyone retries at once",
  "After a short burst of 429 errors, a service with 200 workers gets slower and does not recover. Each worker waits exactly two seconds and then sends its request again. The responses include a `retry-after` header with the value 20, which the code ignores. Which change is the best correction?",
  [("Wait for the time in the `retry-after` header plus a small random delay, with fewer workers, so that they do not all return at one moment.", "The server says when capacity returns. The random part keeps 200 workers from coming back at the same moment.")],
  [("Wait one second in place of two, so that each worker finds a free place sooner and the queue of open requests is worked off more quickly.", "This sends even more requests while the limit is in force."),
   ("Give every worker its own API key in the same workspace, so that each of them has a separate limit and the workers no longer disturb others.", "Limits apply to the organisation and workspace, so more keys add no capacity."),
   ("Raise `max_tokens` on each request, so that fewer requests are needed for the same text and the number per minute falls below the limit.", "A higher limit on output does not reduce the number of requests that the workers send.")],
  "The response already says how long to wait. The code has its own idea, and so do 200 workers at the same time.",
  ["rate_limits", "errors"],
  '''except anthropic.RateLimitError:
    time.sleep(2)
    return call_again(request)      # no limit on attempts''')

q("2.4", "Too big to send",
  "A tool sends scanned contracts to Claude as base64 data inside the request. Small contracts work. Large ones fail at once with HTTP 413 and `request_too_large`, although their page count is far below the limit. The code retries three times and then reports \"Claude is not available\". Which change is right?",
  [("Upload large files through the Files API or split them, and do not retry a 413, because the same request stays too large however often it is sent.", "The request has too many bytes. Referring to an uploaded file makes the request small, and a retry would send the same bytes again.")],
  [("Raise `max_tokens` on the requests with large contracts, because the limit has to leave enough room for the document and for the answer.", "`max_tokens` limits the output. The error concerns the size of the request in bytes."),
   ("Increase the number of retries and the delay between them, because large requests are accepted when the service has less traffic to handle.", "The size limit is fixed and does not depend on traffic."),
   ("Move to a model with a larger context window, because a 413 error means that the contract has more tokens than the model is able to read.", "Too many tokens would give a 400 error. A 413 is about bytes.")],
  "The status code is about the request's size, and the size does not change between retries.",
  ["errors", "files", "pdf"])

q("2.4", "The file that exists for one key only",
  "A service uploads a file with the key of workspace \"ingest\" and gets a file id. A second service, with the key of workspace \"analysis\", uses the id in a message and gets a 404 `not_found_error`. In the ingest service, the same id works. The team suspects a delay after the upload. What is the cause, and what is the fix?",
  [("Files belong to the workspace that uploaded them, so both services must use keys of the same workspace, or the file must be uploaded again.", "The id is valid only inside its workspace. From outside, the file looks as if it did not exist.")],
  [("New files take several minutes to appear everywhere, so the second service should retry the request until the id has become available to it.", "The ingest service can use the id, and no delay will make the file visible in another workspace."),
   ("File ids can be used only once, so the first service must upload the file again after each message in which the id has already been used.", "An uploaded file can be used many times. That is the purpose of the Files API."),
   ("The second service uses another model, so it must switch to the model that was set when the first service uploaded the file to the API.", "A file is not bound to a model. An unsupported model would not give a 404 for the file.")],
  "The same id works with one key and not with the other. Compare what the keys belong to.",
  ["files", "workspaces"])

q("2.4", "Words broken in half",
  "A company parses the event stream by hand. The code reads network chunks and runs the lines below on each one. With short English answers it works. With long answers it sometimes raises `JSONDecodeError`, and Japanese text occasionally shows broken characters. The official SDK does not show these problems. What is the defect?",
  [("A network chunk can end in the middle of an event or a character, so collect the bytes and parse only events that are complete.", "Chunks follow the network and not the protocol. Events end at a blank line, and characters can take several bytes.")],
  [("The API sends incomplete JSON when an answer is long, so the code should ignore each line that cannot be parsed and go on with the next.", "The events are complete. Ignoring parts of them would lose text."),
   ("The stream uses another text encoding for Japanese, so the code should find out the language first and then choose the encoding for it.", "The stream is UTF-8 for all languages. The bytes are cut, not encoded differently."),
   ("The API closes a stream after a fixed number of tokens, so the code should ask for shorter answers and then join them in the application.", "The stream continues after the error. The parser fails on single chunks.")],
  "It fails more often when there is more data. Ask what decides where one chunk ends.",
  ["streaming"],
  '''for chunk in response.iter_content(1024):
    for line in chunk.decode("utf-8", "replace").splitlines():
        if line.startswith("data: "):
            handle(json.loads(line[6:]))''')
