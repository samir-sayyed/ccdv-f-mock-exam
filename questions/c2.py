# Form C, domains 3-5
q("3.1", "Lid closed, work stopped",
  "An engineer starts a long refactor in Claude Code on a laptop and turns on Remote Control to follow it from a phone. On the train they close the laptop, and the phone shows no progress for two hours. The work needs only the repository, and all commits have been pushed. What should the engineer do next time?",
  [("Start the task as a cloud session, because Remote Control only shows a session that still runs on the laptop and needs it to stay awake.", "Remote Control is a window on a local process. A cloud session runs on other machines and goes on without the laptop.")],
  [("Start Remote Control from the phone and not from the laptop, because the device that opens the connection is the one that does the work.", "The session runs on the laptop in either case. The phone only sends messages."),
   ("Keep the same setup, but open the session in a browser tab as well, because a session with two viewers continues when the laptop sleeps.", "More viewers do not keep the local process running."),
   ("Keep the same setup, but run `/compact` before closing the laptop, because a short session can be moved to the phone in the background.", "Compacting shortens the conversation. It does not move the session anywhere.")],
  "Ask which machine runs the process in each case.",
  ["remote", "cloud"])

q("3.1", "Which two facts about this session are true?",
  "A developer starts Claude Code in `/repo/services/pay`. There are CLAUDE.md files in `/repo`, in `/repo/services/pay` and in `/repo/services/pay/legacy`. The root file says \"use tabs\", and the one in `pay` says \"use spaces\". Both are committed. Which TWO statements describe what Claude receives?",
  [("The files in `/repo` and in `pay` are both loaded at the start, and because their text is joined, Claude sees two rules that contradict each other.", "Files from the folders above the working directory are added together. None of them removes another, so the conflict has to be fixed in the files."),
   ("The file in `legacy` is not loaded at the start, and its text is added only when Claude works with files that are inside this subfolder.", "Files below the working directory load on demand.")],
  [("Only the file in `pay` is loaded at the start, because the file that is closest to the working directory replaces all the files above it.", "Files are combined and not replaced, so the root file is in the context too."),
   ("All three files are loaded at the start, because Claude Code reads each CLAUDE.md file in the repository before it shows the first prompt.", "Files in subfolders are left out until they are needed."),
   ("The rule on tabs is enforced by the edit tool, because rules in a committed CLAUDE.md at the root have the force of a project setting.", "CLAUDE.md is context that Claude reads. No tool enforces it.")],
  "Treat the folders above and below the working directory separately.",
  ["memory"])

q("3.1", "A question on the side",
  "In the middle of a long debugging session, a developer wants to ask Claude Code what a certain regular expression in the open discussion means. The answer should use the current context. However, the developer does not want the question and the answer to stay in the conversation, where they would distract from the bug. Which command fits?",
  [("`/btw` with the question, because it answers from the current session and does not add the exchange to the conversation that follows.", "It is made for side questions about the session.")],
  [("`/clear` before the question, because an empty conversation is the only place where an answer cannot distract from the bug afterwards.", "The current context would be gone, and the question needs it."),
   ("`/compact` after the question, because a summary always leaves out those messages that had nothing to do with the main task of the session.", "The whole session would be summarised for one small question, and what is left out is not guaranteed."),
   ("`/rewind` before the question, because it returns to an earlier checkpoint and so keeps the question apart from the debugging session.", "This would remove recent work from the conversation, which is the opposite of what is needed.")],
  "Two conditions: it uses the context, and it leaves no trace there.",
  ["commands"])

q("3.2", "The same setup in twelve repositories",
  "A platform team has written three skills, a hook with a script and an MCP configuration. Twelve repositories should use them. Today each repository has its own copy, and last month's correction to the hook reached only five of them. The team wants one place to maintain the setup and a controlled way to send out new versions. Which packaging fits?",
  [("A plugin with the skills, the hook and the MCP configuration in a team marketplace, because it has one source and a version for each release.", "A plugin bundles different extension types, and the marketplace distributes updates from one source.")],
  [("A user-level setup in `~/.claude` on each developer's machine, because files there apply to every repository that the developer opens.", "There would be one copy per person in place of one per repository, with the same problem of keeping them equal."),
   ("A long CLAUDE.md file that describes the skills and the hook, because it can be imported with one line in each of the twelve repositories.", "A description cannot act as a hook or provide an MCP server."),
   ("A shared branch with the `.claude` folder, because each repository can merge it whenever its owner finds the time to update the setup.", "This depends on twelve owners again, which is how seven repositories missed the correction.")],
  "Several types of extension, many repositories, one owner, and versions.",
  ["plugins", "features"])

q("3.2", "Nine hundred lines for one sentence",
  "A skill for writing database migrations has a SKILL.md file of 900 lines. About 700 of these lines are a reference for rare column types. Every time the skill is used, all 900 lines enter the context, although the reference is needed in roughly one case out of ten. How should the skill be changed?",
  [("Keep the steps in SKILL.md and move the reference into a file of its own in the skill's folder, so that Claude opens it only when needed.", "Supporting files are opened only when they are needed, so nine out of ten uses avoid the 700 lines.")],
  [("Split the skill into ten skills with 90 lines each, so that Claude can load only the parts of the reference that a migration really needs.", "Ten descriptions would compete for selection, and the steps of one task would be spread over several skills."),
   ("Move all 900 lines into the project's CLAUDE.md, so that the skill itself stays short and the reference has to be loaded only one time.", "CLAUDE.md is loaded in every session, also when no migration is written."),
   ("Shorten the description in the frontmatter, so that Claude sees less text about the skill each time that the skill has been selected.", "The description is a few lines. The 900 lines of the body are what costs.")],
  "One part is needed always and the other rarely. Place them according to that.",
  ["skills", "skills_api"])

q("3.2", "A teacher in the terminal",
  "A coding school uses Claude Code with its students. In every session, Claude should explain its choices and leave small parts of the code for the student to write. The change concerns the way Claude answers in general, not a single task. There is no rule that must be enforced, and no tool is needed. Which mechanism fits best?",
  [("A custom output style, because it changes the role and the manner of every response in the session.", "Output styles are made for a lasting change in how Claude responds.")],
  [("A Stop hook, because it runs at the end of each response and can check whether the explanation for the student was long enough.", "A hook can check or block. It is not the place to define a teaching manner, and the stem excludes enforcement."),
   ("A skill named `teach`, because the student can call it at the start of each task when an explanation of the code is wanted.", "A skill is used when someone or something selects it. The school wants the manner in every session."),
   ("A subagent named `teacher`, because it can explain in its own context and send only the finished code back to the main session.", "The explanation would stay in the subagent's context, and the student would see only the result.")],
  "It is about manner, all the time, and not about a procedure, a guarantee or a tool.",
  ["output_styles", "features"])

q("4.1", "Ninety-nine percent and useless",
  "A bank tests a Claude classifier that flags fraud messages. Of 10,000 test messages, 100 are fraud. The classifier flags 20 of these and no other message. The team reports an accuracy of 99.2%. A missed fraud costs about 400 times as much as a false alarm. Which way of measuring would support the right decision?",
  [("Report recall and precision for the fraud class and weigh them with the real costs, because accuracy hides the 80 frauds that were missed.", "The recall is only 20%. Accuracy hides this, because 99% of the messages are not fraud.")],
  [("Report accuracy on a test set that is ten times as large, so that the figure of 99.2% becomes reliable to more than one decimal place.", "A larger set would give a more exact version of a figure that answers the wrong question."),
   ("Report precision alone, because all of the 20 messages that were flagged are fraud, so that the classifier makes no mistakes in its alarms.", "Precision is 100% here, while 80 frauds are missed. This is the cheaper type of error."),
   ("Report the average confidence that Claude gives for each label, because a bank needs to know how sure the system is about its decisions.", "A model's statement of confidence does not measure how many frauds it finds.")],
  "Work out how many of the 100 frauds were found.",
  ["develop_tests"])

q("4.1", "Eighty invented questions",
  "Before its first release, a team wrote 80 test questions for a travel assistant. It scores 95% on them. After the release, users rate one answer in four as wrong. Real messages are short, contain spelling mistakes, mix two topics and often refer to an earlier booking. The test questions are complete sentences on one topic. What should change first?",
  [("Build the golden set from a sample of real conversations with results labelled by experts, so that the test contains what users really write.", "A test predicts quality in use only when its cases look like the use.")],
  [("Raise the passing score on the 80 questions from 95% to 99%, so that only a much better version of the assistant can be released to users.", "The questions do not contain the situations that fail, so a higher score on them proves little."),
   ("Add 400 more questions written by the same team in the same way, so that the result of the test becomes less dependent on single questions.", "More questions of the same type have the same gap."),
   ("Replace the score with the users' ratings, so that the team sees the quality directly and no longer needs a test before each new release.", "Ratings arrive after users have had the bad answers. They cannot stop a bad release.")],
  "Compare how the test questions and the real messages look.",
  ["develop_tests"])

q("4.1", "The expensive judge for a simple question",
  "An extraction pipeline returns an invoice number, a date and a total. To evaluate it, a team asks an LLM judge whether each result is \"correct and complete\". The evaluation is slow and expensive, and the judge sometimes accepts a date that is wrong by one day. The correct values are known for all 500 test invoices. Which evaluation is better?",
  [("Compare each field with the known value in code after bringing both into one format, because an exact answer needs no judgement by a model.", "When the right answer is known and exact, code is faster, cheaper and more reliable than a judge.")],
  [("Use a larger model as the judge, and ask it to think through each field, so that a difference of one day is noticed in most of the cases.", "This costs even more and still leaves an exact comparison to a model's judgement."),
   ("Use three judges and take the majority, so that a single judge which accepts a wrong date is outvoted by the two others in nearly all cases.", "This triples the cost for a comparison that code does without error."),
   ("Use the same judge on a smaller sample of 50 invoices, so that the cost falls and a person can check the judge's decisions each time.", "This lowers the cost but keeps the weak method and tests less.")],
  "The correct values are known. Ask what a judge can add to that.",
  ["develop_tests"])

q("4.1", "It works, most of the time",
  "An agent completes a booking task in 90% of test runs, with one run per case. The customer journey has the agent do this task on five separate days, and the contract allows almost no failures. The product manager says that 90% is good enough to start. Which additional measurement gives the most useful picture?",
  [("Run each case several times and report how often all of the runs succeed, because five runs at 90% each succeed together in only about 59%.", "0.9 to the power of 5 is about 0.59. When users need the task to work every time, consistency is the measure.")],
  [("Run each case several times and report how often at least one run succeeds, because this shows what the agent is able to do at its best.", "This figure would be near 100% and would hide the failures that the customer sees."),
   ("Run twice as many different cases one time each, because the average of 90% is then known with a much smaller margin of statistical error.", "A more exact average does not show whether the same case works repeatedly."),
   ("Run each case once with a longer time limit, because the failures may come from tasks that were stopped before the agent had finished.", "Nothing in the stem points to a time limit.")],
  "Calculate the chance that all five days go well.",
  ["develop_tests"])

q("4.2", "The answer with no source behind it",
  "An assistant answers questions from search results. One answer names a \"30-day trial\", which does not exist. The trace is shown below. The prompt says \"Answer using the search results\" and has no instruction for the case in which nothing is found. Which diagnosis and which correction fit the trace?",
  [("The search returned nothing and the model filled the gap, so handle empty results in code or tell Claude to say that nothing was found.", "The request asked for an answer from results that were empty. The missing path for \"nothing found\" led to an invented answer.")],
  [("The search returned the wrong document, so improve the ranking of the search index, so that the page about trials is the first result.", "The trace shows no document at all, so there is nothing to rank."),
   ("The model ignored a correct search result, so move the search results to the end of the prompt, where the model pays more attention to them.", "There was no result that it could have ignored."),
   ("The output was cut off before the source was named, so raise `max_tokens`, and then the answer can end with a reference to its source.", "The stop reason shows that the answer ended normally.")],
  "Look at the number of results before you look at the answer.",
  ["hallucinations", "guide"],
  '''search  query="free trial length"  hits=0
request "Answer using the search results: <results></results>"
reply   "Yes, there is a 30-day trial."  stop_reason="end_turn"''')

q("4.2", "Two tones, one prompt",
  "Users report that a writing assistant sometimes uses the new friendly tone and sometimes the old formal one, also for the same request sent twice in a minute. The team released a new prompt yesterday. Tests with the new prompt give the friendly tone in 200 out of 200 runs. The service runs on six servers behind a load balancer. What is the most likely cause, and what should be checked first?",
  [("Some servers still use the old prompt, so log the prompt version with each response and compare it between friendly and formal answers.", "The new prompt is stable in tests, so a mixture in production points to two versions in use.")],
  [("The model is not deterministic, so lower the randomness of the requests and check whether the formal tone becomes less frequent in production.", "In 200 test runs the tone never changed, so normal variation does not explain it."),
   ("The new prompt is too weak, so repeat the instruction on the tone at the end and check whether more of the users now get friendly answers.", "The same prompt gives the right tone every time in the tests."),
   ("The users write in a formal way, so add examples with formal requests and friendly answers and check the two tones again after a week.", "The same request gives both tones, so the style of the request is not the cause.")],
  "Perfect in the test and mixed in production. Ask what differs between the two, apart from the model.",
  ["develop_tests", "guide"])

q("4.2", "Better model, broken parser",
  "After a planned move to a newer model, an import job fails for 8% of the records. The content of the answers is right, but these answers now begin with a sentence such as \"Here is the JSON:\". The prompt asks for \"JSON only\", and the code calls `json.loads` on the whole text. Which correction removes the cause and lasts through the next model change?",
  [("Use structured outputs with a schema for the response, so that the format is guaranteed by the API and no longer depends on the model's wording.", "The job relied on a habit of the old model. A format that the API enforces does not change with the model's style.")],
  [("Go back to the old model for this job, because its answers had the right form and the content of the new answers is not any better for it.", "This delays the problem until the old model is retired."),
   ("Delete the first line of every answer before parsing, because the added sentence always stands on a line of its own above the JSON text.", "Then the 92% of answers without the sentence would lose their first line."),
   ("Write \"JSON only\" in capital letters at the start and at the end of the prompt, because newer models follow an instruction better when repeated.", "This may lower the rate, but the format would still depend on the model's behaviour.")],
  "The content is right, and the form depended on a habit.",
  ["structured", "migration"])

q("5.1", "The same question, a different answer",
  "A developer builds a cache for answers. To test it, they send the same request twice and compare the two texts. The texts differ in wording, although nothing in the request has changed. The developer opens a bug report that says \"the API is broken\". Which explanation and which design are right?",
  [("Generation is not deterministic, so use a key made from the request, return the stored answer for it, and do not compare two fresh texts at all.", "The model chooses among likely tokens, so the wording can vary. A cache has to be keyed on the input.")],
  [("The API has changed the model between the two calls, so pin the model version, which makes two equal requests return exactly the same text.", "A pinned model still varies in its wording from call to call."),
   ("The prompt cache has returned an older answer for one of the calls, so turn caching off, which makes both of the calls use the same path.", "Prompt caching stores the processed input and never returns an earlier answer."),
   ("The first call was cut off by the output limit, so raise `max_tokens`, which gives both of the answers enough room to be the same in the end.", "The texts differ in wording. Nothing says that one of them is incomplete.")],
  "Nothing changed in the input. Ask what happens between the input and the text.",
  ["messages", "models"])

q("5.1", "How many r's in this serial number?",
  "A quality tool asks Claude to count how often each letter occurs in serial numbers of 40 characters. About one count in six is wrong. A larger model makes fewer errors, but it still makes some. The rest of the workflow, which explains unusual patterns to an engineer, works well. Which change is right?",
  [("Count the letters in code or through a tool and give Claude the counts, and then it only has to explain the pattern to the engineer.", "The model works with tokens, not single characters. An exact count is a task for code, and the explanation is a task for the model.")],
  [("Ask Claude to count three times and to use the most frequent result, because errors in counting are random and cancel each other out.", "The errors have a common cause in the way text is split, so repeats can all be wrong."),
   ("Use the largest model for the whole workflow, because its remaining errors are rare enough for a tool that only supports an engineer.", "This raises the cost for all steps and still leaves wrong counts."),
   ("Ask Claude to write the serial number in capital letters first, because capital letters are always handled as separate tokens by the model.", "There is no such rule for capital letters.")],
  "One part of the task needs exactness and the other needs language.",
  ["models", "code_exec"])

q("5.1", "A 400 before the first word",
  "An app sends whole project folders to Claude. For one customer, each request fails at once with a 400 error: \"prompt is too long\". Another customer gets answers that stop in the middle, with the stop reason `model_context_window_exceeded`. A developer proposes a higher `max_tokens` for both. What is the right reading?",
  [("In the first case the input alone is larger than the window, and in the second the input leaves too little room, so both need less input.", "Input and output share the context window. `max_tokens` cannot add space to it.")],
  [("In both cases the output limit is too low, so a higher `max_tokens` is right, but it has to be set to the maximum that the model allows.", "The first request fails before any output. The second stops at the window and not at `max_tokens`."),
   ("In the first case the account has no access to the model, and in the second the rate limit was reached, so both need a change of the plan.", "Access and rate limits have their own error types. Both messages here are about length."),
   ("In the first case the request has too many bytes, and in the second the connection was closed, so both need the Files API for the folders.", "Too many bytes would give a 413. A file id makes the request smaller but not the number of tokens.")],
  "Draw the window as one box that has to hold both the input and the output.",
  ["context_windows", "stop_reasons"])

q("5.2", "Four hundred milliseconds",
  "A keyboard app suggests the next words while a user types. A suggestion that arrives later than 400 ms is useless. In the tests, model S reaches 88% accepted suggestions at 300 ms, model M 91% at 900 ms, and model L 93% at 2,100 ms. The product needs at least 85%. The budget would allow any of the three. Which choice is right?",
  [("Model S, because the time limit excludes the other two, and its quality is above the level that is needed.", "A binding limit comes first. Among the options that meet it, choose on quality and cost.")],
  [("Model L, because the budget allows it, and the quality of the suggestions is what users notice most when they compare keyboard apps.", "At 2,100 ms, its suggestions arrive after the user has gone on typing."),
   ("Model M, because it is a balanced choice between the two others, and a delay of 900 ms can be hidden with an animation on the screen.", "The stem says that a suggestion after 400 ms is useless. An animation does not change this."),
   ("Model L with streaming, because the first word of each suggestion then arrives early enough to stay within the limit of 400 ms.", "The stem gives no figure for the first word, and only a complete suggestion is of use.")],
  "Sort the conditions: which of them exclude an option, and which only rank the rest?",
  ["models"])

q("5.2", "New model, all at once?",
  "A newer model scores better than the present one on the team's regression set, also in each customer segment. The set covers the known cases, but the service gets about 5% of unusual requests that nobody has labelled. A wrong answer is costly, though not dangerous. How should the team bring the new model into production?",
  [("Send a small share of live traffic to it and widen the share step by step, so that unknown cases show up while few users are affected.", "The regression set covers what is known. A gradual release limits the damage from what is not known and allows a return.")],
  [("Switch all traffic at once, because the new model is better in each segment of the regression set, which is the purpose of such a set.", "The 5% of unusual requests are not in the set, and everyone would be exposed at once."),
   ("Wait until all unusual requests have been labelled, because no model may be changed as long as there is a request type without a test.", "New unusual requests will always appear, so this would prevent every change."),
   ("Run both models on each request for good and show the user both answers, because users can then choose the better one for themselves.", "This doubles the cost permanently and gives the work of checking to the users.")],
  "The tests are good but cannot be complete. Ask how to learn about the rest at low risk.",
  ["migration", "develop_tests"])

q("5.3", "One hundred requests, one hundred writes",
  "A report job starts 100 requests in the same second. All of them share a 60,000-token prefix with a correct cache breakpoint. The usage data shows 100 cache writes and no cache reads. Later single requests with the same prefix do read from the cache. Which change saves the most?",
  [("Send one request first, wait until its response begins, and then start the other 99, so that they can read the entry it has written.", "An entry can be read only after the first response has started. Requests sent at the same moment all miss it.")],
  [("Use the one-hour lifetime for the cache entry, so that it is still there when the last of the 100 requests has reached the service.", "The requests start within one second, so the lifetime is not the limit. It would make the 100 writes more expensive."),
   ("Add three more breakpoints inside the prefix, so that each request finds at least one part of the prefix that has already been written.", "When all requests start together, no part has been written yet."),
   ("Give each request its own copy of the prefix with a number at the start, and then the 100 writes do not compete for the same cache entry.", "Different prefixes could never share an entry, so reads would become impossible.")],
  "Single requests read from the cache and simultaneous ones do not. Think about when an entry becomes usable.",
  ["caching"],
  '''with ThreadPoolExecutor(100) as pool:
    results = list(pool.map(ask, questions))   # same 60,000-token prefix

usage, all 100:  cache_creation=60000  cache_read=0''')

q("5.3", "A breakpoint with no effect",
  "A classifier sends a system prompt of 300 tokens and a user message of 80 tokens, 2 million times a month. A developer adds `cache_control` to the system prompt. There is no error, and both `cache_creation_input_tokens` and `cache_read_input_tokens` stay at zero. The results are needed the next morning. What explains this, and what would save money?",
  [("The prefix is below the minimum length for caching, which gives no error, so send the work through the batch service at half price.", "Short prompts are not cached. The work can wait, so the batch discount applies to all tokens.")],
  [("The breakpoint is in the wrong place, so move it to the user message, and then the system prompt and the message are cached together.", "The total would still be below the minimum, and the messages differ each time."),
   ("The cache needs a longer lifetime, so choose one hour, so that the entry is kept long enough to be read by the requests that follow it.", "Nothing is ever written, so the lifetime plays no part."),
   ("The prompt is too short, so add several thousand tokens of general text to it, so that it can be cached and then read at a tenth of the price.", "Reading thousands of added tokens, even at a low price, costs more than sending 300 tokens in full.")],
  "Both counters are zero, so nothing was written. Compare the length of the prefix with the rules for caching.",
  ["caching", "batch"],
  '''"usage": {"input_tokens": 380,
          "cache_creation_input_tokens": 0,
          "cache_read_input_tokens": 0,
          "output_tokens": 6}''')

q("5.3", "Where the tokens come from",
  "An agent answers questions about orders. The usage for a typical run is shown below, and nothing is cached. The manager wants to cut the cost by half without a loss in quality. Three ideas are on the table: a shorter system prompt, fewer output tokens, and smaller tool results. The `get_order` tool returns the complete record, of which the agent uses 6 of 140 fields. What should be done first?",
  [("Return only the six fields from `get_order`, because the tool results are the largest part and are sent again with every later request.", "Tool results make up most of the input, and each is paid for repeatedly as the conversation goes on.")],
  [("Shorten the system prompt by half, because it is sent with each of the requests and so its tokens are counted more often than the others.", "It makes up 12,000 of 190,000 input tokens. Half of it saves about 3% of the cost."),
   ("Limit the output to 200 tokens, because an output token costs several times as much as an input token, so it has the highest effect.", "Even at five times the price, 1,500 output tokens weigh as much as 7,500 input tokens."),
   ("Move the agent to a smaller model, because this lowers the price of all three parts at the same time and needs only one line of code.", "The manager wants no loss in quality, which a smaller model would first have to prove.")],
  "Work out each part's share of the total before you choose.",
  ["pricing", "define_tools"],
  '''8 requests in one run             tokens, summed over the run
system prompt and tool list           12,000
user and assistant messages           10,000
tool results (get_order)             168,000
output                                 1,500''')
