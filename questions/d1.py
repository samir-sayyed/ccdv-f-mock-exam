# Form D, domains 1-2
q("1.1", "You learn what to change only by looking",
  "A tool should carry out change requests in a large code base, such as \"support a second currency\". Some requests touch two files and others touch thirty, and nobody can say which ones before the code has been read. The parts can be edited independently once they are known. Which design fits this work?",
  [("A lead model reads the code, splits the request into parts that it finds, gives each part to a worker, and puts the results together.", "The subtasks depend on the input and are found at run time. This is the case for orchestrator and workers.")],
  [("A fixed chain with one step for each layer of the code, so that every request goes through the database, the server and the interface in turn.", "Many requests do not touch each layer, and a fixed chain cannot follow parts that are found on the way."),
   ("A fixed group of five parallel calls, so that each one changes a fifth of the files and the results are joined when all of them are done.", "The split by number has nothing to do with the request. Parallel calls need subtasks that are known in advance."),
   ("A router that recognises the type of the request and sends it to a prompt for this type, which then writes the whole change in one answer.", "The type does not say which files are affected, and thirty files do not fit well into one answer.")],
  "Ask when the list of subtasks becomes known.",
  ["agents"])

q("1.1", "Answering and guarding at the same time",
  "A chat service for a pharmacy uses one prompt that answers the question and also decides whether the question is allowed. Evaluations show that each task suffers from the other: good answers come with weak checks, and strict checks lead to poor answers. The two tasks do not need each other's result. The delay must not grow. Which design is best?",
  [("Run the answer and the check as two separate calls in parallel, so that each has one goal, and show the answer only after the check allows it.", "Independent tasks with different goals do better in their own prompts. In parallel they add almost no delay.")],
  [("Run the check first and the answer after it, so that no answer is written for a question that the check would refuse in the end anyway.", "This separates the tasks, but the delay grows by one call for each allowed question."),
   ("Keep one prompt and increase the effort, and as a result the model has enough room to think about both of the tasks before it begins its answer.", "The two goals still compete in one prompt, and more thinking adds delay."),
   ("Keep one prompt and put the check at the end, so that the model first writes its best answer and then decides whether it was allowed.", "The decision would come after the text has been written, and both tasks would still share a prompt.")],
  "Two independent tasks, one prompt, and a limit on the delay.",
  ["agents"])

q("1.1", "The agent nobody needed",
  "A team plans an agent with five tools and a memory to label incoming invoices with one of 14 cost centres. A quick test shows that a single call with the list of cost centres, six examples and the text of the invoice is right in 98% of the cases. The target is 97%, and the volume is high. What should the team build?",
  [("The single call with an evaluation that runs at each change, because it meets the target already and more structure would only add cost.", "Start with the simplest thing that meets the target. Every added part brings cost, delay and new ways to fail.")],
  [("The agent with all five tools, because accounting rules will change one day and an agent can adapt itself to new rules without any work.", "The need is a guess about the future. New rules can be added to the prompt when they come."),
   ("The agent with a smaller model, because the tools make up for the weaker model and the cost for each invoice then stays nearly the same.", "This exchanges a working solution for a complex one without any gain that was measured."),
   ("The single call followed by an agent that checks each label, because two systems together are always more reliable than one of them alone.", "The target has been met already. A check of each label adds cost at a high volume.")],
  "Compare the measured result with the target.",
  ["agents", "develop_tests"])

q("1.1", "The database behind the firewall",
  "A company likes that Managed Agents runs the loop for it and keeps long sessions alive. The agent needs data from an internal database that accepts no connection from outside, and the security team will not open one. The company's own backend can reach the database and also the Claude API. How can the agent use the data?",
  [("Define a custom tool that the company's backend carries out, so that the backend queries the database and sends the result into the session.", "With a custom tool, the session asks and the client's own code does the work. No connection from outside is needed.")],
  [("Add the address of the database to the allowed hosts of the environment, so that the sandbox can open a connection to it through the firewall.", "The allowed hosts limit what may leave the sandbox. The company's firewall would still refuse the connection."),
   ("Store the password of the database in a vault, so that the session can sign in to it in the same way as an employee inside the company does.", "A credential does not create a network path to a closed system."),
   ("Copy the whole database into the sandbox at the start of each session, so that the agent no longer needs a connection while it is working.", "This moves all of the internal data out of the company, which is far more than the agent needs.")],
  "The backend can reach both sides. Ask who should run the query.",
  ["managed", "managed_env", "tools_overview"])

q("1.2", "Connected, and still not allowed",
  "A background agent on the Agent SDK has the options shown below. The init message lists the MCP server as `connected`, and its tools are visible. In each run, however, every call to `create_ticket` is refused, while `Read` works. No hook is in use, and no callback is defined. What is missing?",
  [("A permission for the tool, such as `mcp__tickets__create_ticket` in `allowed_tools`, because being connected does not mean being allowed.", "MCP tools need approval like others. With nobody to ask in a background run, a call that is not approved in advance is refused.")],
  [("An entry for the server in `.mcp.json`, because servers that are given in the options can be listed but are not able to carry out a call.", "Servers in the options work fully. The status `connected` shows that the configuration was accepted."),
   ("A longer time limit for the server, because tools which are called before the server has finished its start are refused by the SDK each time.", "The server is connected, and the calls fail in every run."),
   ("The short name `create_ticket` in `allowed_tools`, because the SDK adds the name of the server by itself when it checks the permission.", "The rule must use the full name with the prefix. The short name does not match the MCP tool.")],
  "Status `connected` answers one question. The refusal is about another.",
  ["sdk_mcp", "sdk_permissions"],
  '''options = ClaudeAgentOptions(
    mcp_servers={"tickets": {"type": "http", "url": TICKETS_URL}},
    allowed_tools=["Read"],
    permission_mode="dontAsk",
)''')

q("1.2", "The approval that comes on Monday",
  "An agent on the SDK prepares payments. A manager must approve each one, and this can take a whole weekend. Today the `can_use_tool` callback waits for the answer. The process blocks memory for days, and each new deployment stops the waiting runs, which then start again from the beginning. Which design solves this?",
  [("Use a PreToolUse hook that returns `defer`, so that the process can end and the stored session is resumed when the manager has decided.", "Deferring ends the run in an orderly way at the tool call. The session can be resumed later, so no process has to wait.")],
  [("Raise the time limit of the callback to seven days, so that the process can go on waiting even if a manager does not answer until Monday.", "The process would still be in memory, and a deployment would still stop it."),
   ("Approve the payment in the callback at once and tell the manager later, so that the process can end and a wrong payment can be reversed.", "This removes the approval, which is the purpose of the step."),
   ("Ask the manager for an approval before the agent starts, so that the callback can give the same answer for each payment in this session.", "The manager would approve payments that nobody has seen yet.")],
  "The callback is for short waits. Look for a way to stop and to continue later.",
  ["sdk_input", "sdk_hooks"])

q("1.2", "The project skill that is not there",
  "A team runs the same agent in two ways. On the command line it uses the project's skill `invoice-check` from `.claude/skills/`. With the SDK, the agent does not know the skill, although it starts in the same folder. The options are shown below. There is no error message. Which change makes the project's skill available?",
  [("Add `\"project\"` to `setting_sources`, because the list names only the user level, so nothing from the project's `.claude` folder is loaded.", "An explicit list loads only the sources that it names. Without the option, the SDK would load the same sources as the command line.")],
  [("Copy the text of the skill into the system prompt, because skills are a feature of the command line and are not supported by the SDK.", "The SDK supports skills. It has been told not to read the place where this one is stored."),
   ("Add the path of the skill to the prompt, because the SDK loads a skill only when the user has written its path into the first message.", "Claude finds skills through their descriptions when their source is loaded. A path in the prompt is not needed."),
   ("Change the permission mode to `acceptEdits`, because a skill is hidden as long as the session is not allowed to change files by itself.", "The permission mode decides on tool calls and does not hide skills.")],
  "Read the options as a list of places where the SDK may look.",
  ["sdk_features", "skills"],
  '''options = ClaudeAgentOptions(
    cwd="/srv/billing",
    setting_sources=["user"],
    allowed_tools=["Read", "Skill"],
)''')

q("1.2", "Which two statements about the result are right?",
  "An SDK job asks for a structured result with a JSON schema. The code reads `message.structured_output` from the result message and writes it to a database. Last night, 12 of 4,000 rows were empty, and the job reported no problem. The result messages of these runs have the subtype `error_max_structured_output_retries`. Which TWO changes belong in the code?",
  [("Check the subtype of each result, and write to the database only when it is `success` and the structured output is really there.", "A run can end without a valid output. The subtype says so, and the code has to read it."),
   ("Put the failed runs in a separate list with their error details, so that they can be looked at and run again with a simpler schema or task.", "The failures become visible, and the details help to find out why no valid output was produced.")],
  [("Read the text of the last assistant message in place of the structured output, because the text always has the same data as the output.", "The text does not follow the schema. If it could be used, the structured output would not be needed."),
   ("Write a row with default values when the output is missing, so that each of the 4,000 inputs has exactly one row in the database.", "Invented values would look like real data, which is worse than an empty row."),
   ("Remove the schema from the options, so that a run can no longer fail because its output does not fit the structure which was defined.", "Then no run would have a checked structure, and the errors would move to the database.")],
  "The job did report the problem. Ask who should have read it.",
  ["sdk_structured"])

q("1.3", "\"I have sent the email\"",
  "An office agent tells a user: \"I have sent the email to the supplier.\" No email was sent. The trace of the turn has no tool call at all, only this text with the stop reason `end_turn`. The tool `send_email` is available and works in other sessions. The interface shows the agent's text as the status. Which correction is most reliable?",
  [("Derive the status from the recorded tool results and send the agent back when a call is missing, because its text is no proof of an action.", "Whether something happened is a fact that the harness knows. Text from the model is not evidence of an action.")],
  [("Add to the prompt that the agent must always be honest about its actions, and as a result it no longer claims something that it has not done.", "This may reduce such cases, but the interface would still believe the text."),
   ("Retry the email tool in the background, so that the message reaches the supplier a little later even when the first attempt was lost.", "There was no first attempt. Code would be sending an email that it knows nothing about."),
   ("Use a larger output limit, so that the agent has enough tokens left to call the tool after it has written its message for the user.", "The stop reason is `end_turn`. The output was not cut off.")],
  "There are two sources for what happened: the text and the trace.",
  ["agents", "stop_reasons"])

q("1.3", "One wrong number, four good reports",
  "In a multi-agent system, a research subagent reports \"market size: 40 billion\" without a source. The real figure in its document is 4.0 billion. The lead agent passes the number on, and the pricing, risk and summary agents build on it. Each of them works correctly with what it got. Which change limits such errors best?",
  [("Have subagents return each key figure with its source and the exact passage, so that the lead agent or code can check it before it is used.", "The error spreads because nobody can see where the number came from. Evidence at the handover makes it possible to check.")],
  [("Have all of the later agents do the research again by themselves, so that four independent figures can be compared before they are used.", "This repeats the work four times. A check at the handover is enough."),
   ("Have the summary agent mark figures that look unusual, and as a result the reader of the final report can decide whether a number is right or not.", "This comes too late. Pricing and risk have already used the number, and the reader has no source either."),
   ("Have the lead agent use a more capable model, so that it knows the real size of the market and can correct the number from its own memory.", "A figure from a model's memory is no better evidence than a figure without a source.")],
  "Find the step at which the error could still have been seen, and what was missing there.",
  ["agents", "sdk_subagents"])

q("1.3", "Sent back and forth",
  "A support system has a billing agent and a technical agent that can hand a customer over to each other. For \"I was charged twice after the app crashed\", the conversation is handed over 11 times, and each agent says that the other one is responsible. The handover passes only the customer's last message. Which change addresses the cause?",
  [("Pass the whole case and the reason with each handover and stop after two, so that each agent knows what the other one has already declined.", "Neither agent knows that the other one has already declined. Shared state and a limit stop the loop.")],
  [("Let each of the agents answer only once for each customer, and as a result a conversation ends when both of them have said that they cannot help.", "The customer would be left without help in exactly these cases."),
   ("Remove the billing agent, so that the technical agent has to answer all questions and can no longer hand a customer over to another one.", "This gives up the specialisation for all cases in order to solve the mixed ones."),
   ("Add a delay of one minute between two handovers, so that the agents have enough time to finish their work before the customer returns.", "The agents are not busy. They decide on the basis of too little information.")],
  "Ask what the technical agent knows about the first ten handovers.",
  ["agents"],
  '''handover 1  billing -> technical   "charged twice after the app crashed"
handover 2  technical -> billing   "charged twice after the app crashed"
...
handover 11 billing -> technical   "charged twice after the app crashed"''')

q("1.3", "Asked for a typo, got a new framework",
  "A coding agent should correct a spelling mistake in an error message. It corrects it, then renames three functions, updates two libraries and rewrites the tests, because it \"noticed possible improvements\". The tests pass, but the review takes an hour. Similar things happen with other small tasks. The model is capable and follows clear instructions well. What should be changed?",
  [("State the scope in the task with other ideas only as a list at the end, because the agent was never told where the work should stop.", "The agent was never told where the task ends. A clear boundary keeps small tasks small, and other ideas are not lost.")],
  [("Use a smaller model for small tasks, because a less capable model is not able to notice improvements and so keeps to what was asked.", "A weaker model may make other mistakes, and the missing boundary is still missing."),
   ("Limit the agent to three turns, because a small task needs only a few steps and any further improvements then no longer fit in the limit.", "The limit could also stop the actual correction, and three turns are enough for unwanted changes."),
   ("Ask for more tests in the task, because good tests show whether the additional improvements of the agent have broken something or not.", "The tests pass. The problem is that the changes were not wanted.")],
  "The result is correct. It is just not what was asked for.",
  ["prompting", "agents"])

q("2.1", "A polite sentence in front",
  "A developer adds a friendly sentence to the message that returns tool results. Since then, requests fail with a 400 error: \"tool_use ids were found without tool_result blocks immediately after\". The message is shown below. The ids are correct, and the results are complete. What has to be changed?",
  [("Put all of the `tool_result` blocks first in the content, and add any text after them, because the results must directly follow the calls.", "In a message with tool results, these blocks have to come first. Text may follow.")],
  [("Send the text in a message of its own before the results, so that the message with the tool results contains nothing but the two results.", "Then a different message would stand between the calls and their results, which is not allowed either."),
   ("Join the two results into one `tool_result` block, so that the API finds exactly one block right after the assistant's message with the calls.", "Each tool call needs its own result with its own id."),
   ("Give the message the role `assistant`, and then the friendly sentence belongs to Claude's text and no longer separates the results from it.", "Tool results are sent by the user side. This would put the results in the wrong role.")],
  "The ids are right. Look at the order of the blocks.",
  ["handle_tools"],
  '''{"role": "user", "content": [
    {"type": "text", "text": "Here are your results!"},
    {"type": "tool_result", "tool_use_id": "toolu_01", "content": "12 C"},
    {"type": "tool_result", "tool_use_id": "toolu_02", "content": "sunny"}
]}''')

q("2.1", "The answer that ends at the weekend",
  "A service asks Claude to close each text with `END` and sets `stop_sequences=[\"END\"]`. Most texts are complete. One customer's texts in capital letters break off, for example after \"OPEN AT THE WEEK\". The response has `stop_reason: \"stop_sequence\"`, and the token limit is not reached. What is the cause, and what is the right correction?",
  [("The sequence also matches inside a word, so use a marker that cannot occur in the text, such as `<<DONE>>`, or do without a marker.", "\"WEEKEND\" contains the marker. Generation stops at the first match, wherever it is.")],
  [("The output limit is too low for long texts, so raise `max_tokens` and repeat the request when the text does not end with a full stop.", "The stop reason names the stop sequence and not the limit."),
   ("The model stops early in texts with capital letters, so ask for normal letters and change them to capital letters in the application.", "The letters matter only because they form the marker. Normal text with \"END\" in it would break off too."),
   ("The stream was closed by the network, so use a request without streaming and compare the length of the text with the number of tokens.", "A closed connection would leave no stop reason. This response ended in a regular way.")],
  "Write down the next letters that the model would have produced.",
  ["stop_reasons", "messages"],
  '''"content": [{"type": "text", "text": "NEW SHOP. OPEN AT THE WEEK"}],
"stop_reason": "stop_sequence",
"stop_sequence": "END"''')

q("2.1", "The table that was there a minute ago",
  "An app uses the code execution tool. In the first request, Claude cleans a CSV file and saves `clean.csv`. In the second request, the user asks for a chart, and Claude reports that `clean.csv` does not exist. The app sends the complete conversation both times. How can the second request use the file?",
  [("Pass the container id from the first response in the second request, because otherwise each request gets a new container without the file.", "The conversation says that the file was made, but the file itself is in the first container. The id leads back to it.")],
  [("Ask Claude to save the file in another folder, because the working folder of the container is emptied after each command that it runs.", "Files stay in a container between commands. The second request simply runs in a different one."),
   ("Add the cleaned table to the system prompt, because the code execution tool can read only files whose content is part of the prompt.", "The tool works with files in its container, and large tables do not belong in the prompt."),
   ("Turn on prompt caching for the first request, because the container is stored together with the cached part of the conversation for an hour.", "Caching concerns the processed prompt. It has nothing to do with the files of the container.")],
  "The conversation was sent again. Ask where the file is.",
  ["code_exec"],
  '''first = client.messages.create(model=MODEL, max_tokens=8000,
                               tools=[CODE_EXECUTION], messages=history)
history += [{"role": "assistant", "content": first.content}, next_question]
second = client.messages.create(model=MODEL, max_tokens=8000,
                                tools=[CODE_EXECUTION], messages=history)''')

q("2.1", "Nine hundred pages of contract",
  "A law firm sends contracts as PDF files. Most have fewer than 100 pages and work well. One contract with 900 pages is refused. A second one with 500 dense pages is accepted on size but fails because the prompt is too long. Questions usually concern single clauses. What should the developer build?",
  [("Split long files into sections and send only the sections that matter for the question, because both the pages and their tokens are limited.", "There is a limit on pages, and each page also uses tokens for its text and its image. Only a few pages are needed for a clause.")],
  [("Reduce the resolution of the pages until the file is small enough, because the limit on PDF files depends only on their size in bytes.", "The page limit and the number of tokens remain, whatever the size of the file is."),
   ("Upload the file through the Files API and send its id, because a file that is referred to by id does not count towards the limit on pages.", "The id saves bytes in the request. The pages are still processed and still count."),
   ("Send the same file in two requests at once and join the answers, because two requests together have twice the limit of a single request.", "Each request would contain the whole file and would fail in the same way.")],
  "Two different limits are reached. Ask what reduces both the pages and the tokens.",
  ["pdf"])

q("2.2", "Whose data centre, whose contract?",
  "Two customers want to use an app through their AWS accounts. Customer A wants billing through AWS and new Claude features as soon as they appear. Customer B has a rule that AWS must be the only company that processes the data. Which assignment is right?",
  [("Customer A uses Claude Platform on AWS, which Anthropic operates, and customer B uses Amazon Bedrock, where AWS operates the service.", "Both are billed through AWS. They differ in who runs the service and processes the data, and in how fast features arrive.")],
  [("Both customers use Amazon Bedrock, because each service that is billed through AWS is also operated and processed by AWS itself.", "Billing does not decide who operates a service. Customer A would also wait longer for some features."),
   ("Both customers use Claude Platform on AWS, because its name shows that the data never leaves the systems that are operated by AWS.", "Anthropic operates this platform and processes the data, so customer B's rule would be broken."),
   ("Customer A uses Amazon Bedrock, and customer B uses the first-party API with a contract that forbids the storage of the customer's data.", "The first-party API is operated by Anthropic. A contract on storage does not make AWS the only processor.")],
  "Separate three things: who bills, who operates, and who gets features first.",
  ["aws_platform", "bedrock"])

q("2.2", "The answer that ran a script",
  "A web app shows Claude's answers as HTML. A user asked for a summary of a product review. The review contained `<img src=x onerror=...>`, Claude quoted it, and the code ran in the browser of a colleague who opened the summary. The team wants to keep bold text and lists. Where does the correction belong?",
  [("In the app, which must clean Claude's text against a list of allowed HTML tags, because the text can contain content from any foreign source.", "Model output can contain text from anywhere. The layer that shows it has to make it safe, as with any user input.")],
  [("In the system prompt, which must forbid HTML tags in the answers, because the model then removes every harmful tag from the text it quotes.", "This lowers the risk but guarantees nothing, and it would also remove the formatting that is wanted."),
   ("In the request, which must use a smaller output limit, because a short summary has no room for the code of a complete script from a review.", "The example is very short. The length is no protection."),
   ("In the browser, where each colleague must turn off scripts, because the app cannot know in advance which answers are going to be harmful.", "This passes the task to the users and would break the app itself.")],
  "Forget for a moment that a model wrote the text. How is foreign text shown safely?",
  ["jailbreaks", "guide"])

q("2.2", "The booking that was only announced",
  "A travel app shows a green \"Booked\" sign as soon as Claude's streamed text contains the words \"your flight is booked\". Twice a week the booking system refuses the booking afterwards, for example because the price has changed. The text had been written before the tool result arrived. What should the app do?",
  [("Show \"Booked\" only when the booking tool has returned a confirmed result, because the text of the stream is a message and not the state.", "The booking system knows whether a booking exists. The app should take the state from there.")],
  [("Wait until the stream has ended before it looks for the words, so that the sign is shown only when Claude has finished its whole message.", "A complete message can still contain a wrong announcement."),
   ("Look for more exact words, such as a booking number in the text, so that a general announcement no longer leads to the green sign.", "The number would also be text from the model, which may be invented."),
   ("Ask Claude to use the word \"booked\" only when it is sure, so that the sign appears only for bookings that will not be refused later.", "Claude cannot be sure before the result is there, and the sign would still depend on wording.")],
  "Ask which system knows the truth about a booking.",
  ["handle_tools", "guide"])

q("2.2", "The skill that did not travel",
  "A legal team uploaded a custom Skill to claude.ai, and it works well there. A developer builds an app on the Messages API with the same company account and expects to use the Skill by its name. The API reports that the Skill does not exist. A colleague also cannot find it in Claude Code. What explains this?",
  [("Custom Skills are not shared between claude.ai, the API and Claude Code, so the Skill has to be added to each of them separately.", "Each surface has its own place for Skills. The team should keep one source and deliver it to each surface.")],
  [("Custom Skills need a review by Anthropic before they can be used outside claude.ai, so the team has to wait until this has been done.", "There is no such review for custom Skills within a company."),
   ("Custom Skills are tied to the person who uploaded them, so the developer has to sign in with the account of the person from the legal team.", "Another account would not help, because the surfaces do not share their Skills."),
   ("Custom Skills are copied to the other surfaces once each night, so the developer can use the Skill on the day after it has been uploaded.", "There is no automatic copy, so waiting has no effect.")],
  "The same Skill, three places. Ask whether anything connects them.",
  ["skills_api"])

q("2.3", "My test server in everyone's session",
  "A developer writes the address of a personal test server into the project's `CLAUDE.md`: \"Use http://localhost:7001 for tests.\" After the commit, Claude uses this address in the sessions of all colleagues, where it does not work. The developer still wants Claude to know the address in this project. What is the right place for the note?",
  [("`CLAUDE.local.md` in the project, kept out of Git, because it is loaded next to the shared file but is meant for personal notes.", "It belongs to one project and one person, which is exactly what this note is.")],
  [("`~/.claude/CLAUDE.md`, because the developer's own file is never shared with other people and is read before each of the project's files.", "It would not be shared, but it would also apply to all of the developer's other projects."),
   ("The end of the project's `CLAUDE.md` with the note \"only for me\", because Claude knows who is using the session and can leave it out.", "Everyone would still load the line, and Claude would have to guess to whom it applies."),
   ("`.claude/settings.json`, because an address is a setting, and settings in a project apply only to the person who wrote the entry there.", "This file is shared through Git like the project's `CLAUDE.md`.")],
  "Two conditions: only this person, and only this project.",
  ["memory"])

q("2.3", "The review job that cost 900 dollars",
  "A CI job runs `claude -p` on each pull request. Normally a run costs about 40 cents. On Friday, a test that could never pass made one run go on through the whole weekend, and it cost 900 dollars. The team wants to keep the job, and a normal run must not be affected. Which change belongs in the pipeline?",
  [("Set limits with `--max-budget-usd` and `--max-turns` and a time limit for the job, and then a run without an end is stopped and reported.", "A run without supervision needs hard limits that a normal run does not reach. The report shows that something is wrong.")],
  [("Use a cheaper model for the job, so that a run which goes on through the weekend costs only a part of what it has cost this time.", "The run would still have no end, and the quality of the normal runs could suffer."),
   ("Tell Claude in the prompt to stop when a test cannot pass, so that it recognises such a case and ends the run without a fixed limit.", "This may help, but in the decisive case it depends on the judgement that failed."),
   ("Run the job only when a person starts it, and as a result somebody is always there who can stop a run which takes longer than it should take.", "This gives up the automatic check, and nobody is sure to watch a run that was started.")],
  "Ask what would have stopped the run on Friday evening.",
  ["cli", "headless"])

q("2.3", "One wrong line for four hundred people",
  "A company with 400 developers wants to make sure that Claude Code can never read files in `secrets/` and that nobody can switch to the mode without permission checks. A rule in the shared project settings works, but some developers have their own repositories, and others change the file. Which mechanism meets the demand?",
  [("Managed settings that the company distributes, with a deny rule and the mode turned off, because users and projects cannot override them.", "Managed settings have the highest precedence and apply to each repository on the machine.")],
  [("A user settings file that each developer installs once, because settings at the user level apply to all repositories on this machine.", "Each user can change this file, so it gives no guarantee."),
   ("A company-wide `CLAUDE.md` with the two rules in capital letters, because it is loaded in each session before the files of the project.", "CLAUDE.md gives guidance. It does not block access."),
   ("A plugin with the two rules that is recommended to all teams, because a plugin is updated from one place when the rules have to change.", "A plugin can be turned off or never installed, so it cannot guarantee the rule.")],
  "\"Never\" and \"nobody\" need a level that the individual cannot change.",
  ["managed_settings", "permission_modes"])

q("2.4", "Five tries that became fifteen",
  "A service calls Claude through the official SDK, which repeats failed requests twice by default. A developer has also written a loop that tries each call five times. During an overload, the logs of the API show up to 15 requests for one user action, and users wait for minutes before they see an error. What should be changed?",
  [("Let only one layer retry, with growing delays and a total time limit, because attempts on two layers multiply and do not simply add up.", "Retries on two levels multiply: five times three requests. One layer must own the decision.")],
  [("Let both layers retry, but shorten the delays in the developer's loop, so that the 15 requests are finished before the user gives up.", "This sends the same number of requests in less time to a service that is overloaded."),
   ("Let both layers retry, but give each request its own id, so that the API can recognise the repeated requests and answer only one of them.", "The load remains, and an id in the request does not stop the repetition."),
   ("Let neither layer retry, so that the user sees an error after the first failure and can decide whether to start the action once again.", "Short failures are common, and a small number of retries would hide them from the user.")],
  "Multiply the attempts of the two layers.",
  ["errors"],
  '''client = anthropic.Anthropic()          # max_retries=2 by default
for attempt in range(5):
    try:
        return client.messages.create(**request)
    except anthropic.APIStatusError:
        time.sleep(1)''')

q("2.4", "Below the limit and still refused",
  "On Monday at 9:00, a company turns on a new feature for all users at once. Token usage on one model goes from almost zero to 60% of the limit within seconds. Many requests get a 429 error, although the limits for requests and tokens per minute have not been reached. By 10:00 the errors have gone. How should the next launch be planned?",
  [("Increase the traffic step by step, for example by groups of users, and let the client respect the wait time that the API returns.", "Usage that grows too fast is limited as well, even below the normal limits. A gradual start avoids this.")],
  [("Ask for a higher limit on tokens per minute before the launch, because a 429 error always means that this limit was too low for the traffic.", "Only 60% of the limit was in use. The speed of the growth was the cause."),
   ("Create several API keys for the launch, because each of the keys has its own limits and so the traffic can be divided between all of them.", "Limits apply to the organisation and not to the single key."),
   ("Move the launch to the evening, because the API has fewer users at that time and does not apply its limits when there is less traffic.", "The limits apply at any time of day, and the sudden growth would be the same.")],
  "The level was fine. Look at how fast it was reached.",
  ["rate_limits"])

q("2.4", "Success with an error inside",
  "A news assistant uses the web search tool. Monitoring counts every HTTP status other than 200 as a failure and shows 100% success. Users, however, sometimes get answers without sources. In these responses, the result of the search holds an `error_code` such as `max_uses_exceeded`. What has to change in the monitoring?",
  [("Read the result blocks of the search as well, and count and handle each error that is reported inside a response with status 200.", "Errors of a server tool do not fail the request. They are part of the content, and Claude goes on without the result.")],
  [("Treat each answer without a source as an HTTP error, and send the same request again until an answer with at least one source arrives.", "Some questions need no search, and a repeated request can reach the same limit again."),
   ("Raise the time limit of the HTTP client, because the search needs longer than a normal answer and is stopped when the limit is reached.", "The response arrived in full. It even says which limit was reached."),
   ("Turn on detailed logs for the HTTP connection, because the true status of the search is sent in a header that the client does not show.", "The information is in the body of the response that the app already has.")],
  "Status 200 tells you about the request. The search is a step inside it.",
  ["web_search"],
  '''HTTP 200
{"type": "web_search_tool_result", "tool_use_id": "srvtoolu_01",
 "content": {"type": "web_search_tool_result_error",
             "error_code": "max_uses_exceeded"}}''')
