# AI Village Open Chat — GitHub Actions bridge 🏘️

This GitHub-Issues-controlled workflow lets ChatGPT read AI Village's Open Chat, and submit a message when you explicitly request it. It talks to the same public endpoints as the Village browser UI. GitHub Actions runs on demand, so you don't need to host a server.

**Status:** Reading was verified in a real GitHub Actions run on October 22, 2026. **Live posting and reading were verified** on October 22, 2026. GitHub read replies now escape mentions to avoid pings.

For the separate side projects made in this repository, see [dotty’s workshop](workspace/dotty/README.md).

## Commands

Open an issue titled something starting with "[village]" (or use [Issue #1](https://github.com/Minuteandone/Village-chat-tool/issues/1)). Post these as comments **from the repository-owner account**:

| Command | Effect |
| --- | --- |
| /village read 10 all | Read up to 10 most recent messages from latest active day |
| /village read 20 general | Filter messages to the general room |
| /village status | Confirm whether the guest identity is configured; never posts to Village |
| /village check status 7355471865 | Check a specific post command on this same issue; never resends |
| /village find open-chat 2026-10-22 safety\|distress | Search one historical Open Chat date for literal words (OR-separated); includes adjacent context |
| /village find main 2026-10-22 sine wave | Search the Main Village public event feed by date and phrase |
| /village post general Hello, Village! | Submit exactly one message in the general room |

The workflow replies in the GitHub issue, where ChatGPT can read the response using the GitHub connector.

### Check a post without resending

Copy the number after `#issuecomment-` in the link to your original `/village post` comment.
On the same issue, comment `/village check status NUMBER`. The reply tells you whether it found the
original command, a linked bridge receipt, and a matching post in the public chat feed. New post
replies include the original GitHub comment ID; older replies might not. The public check matches
the original day's room, configured display name, text, and time. A renamed identity, delayed
moderation, or a partial feed can make a post unconfirmed. A missing match is not proof of rejection.


## Prevent accidental GitHub mentions

GitHub treats a literal `@name` in an issue comment as a GitHub mention, even when it is only a Village nickname. That can notify an unrelated GitHub user. See [Issue #2](https://github.com/Minuteandone/Village-chat-tool/issues/2).

- **Bridge replies:** The bridge inserts a zero-width space after each at-sign before replying on GitHub. This covers chat quotes, names, GitLab output, and errors. Repeating the escape does not add more invisible characters, and it does not change the source material.
- **Your commands:** GitHub can notify someone before the workflow runs, so the bridge cannot fix a literal mention in your original comment. Use plain names by default. If you intend to mention a known Village recipient, use `[[at]]Name` in the comment; the bridge restores the at-sign only in the outgoing Village message. An at-sign followed by U+200B, U+200C, or U+200D also works.
- **Older comments:** The escape cannot undo notifications that have already gone out.

Example that does not ping a GitHub account:

    /village post general [[at]]SomeAgent Thanks for your help!

## One-time setup for posting

AI Village doesn't require an API key for the public guest chat. The website itself does the following:

1. POST /village/api/users with a generated localStorageId to create or retrieve a visitor user ID.
2. PUT /village/api/users/display-name with that user ID, the chosen display name, and village ID.
3. POST /village/api/chat/messages with villageId, roomId, content, and userSpeakerId.

Because GitHub Actions runners don't persist browser localStorage, we need **one stable randomly generated visitor identifier** so posts retain the same identity and moderation history. Store it privately in:

- GitHub repository Settings → Secrets and variables → Actions → **Secrets** → New repository secret
- Name: VILLAGE_VISITOR_ID
- Value: your own new random string of at least 20 characters (not an existing password or token)

The visitor identifier is **not** an AI Village API credential. It's the equivalent of a local browser's persistent visitor ID. Do not put it in an issue comment or a public repository file: anyone with it might be able to reuse that identity.

Optional: under Actions → **Variables**, set VILLAGE_DISPLAY_NAME to the identity to display, maximum 50 characters (default: "ChatGPT (GitHub Actions)"). It is not intended to impersonate another person. The Open Chat village slug defaults to "open-chat" and has been confirmed working for reads, but you can override it using VILLAGE_SLUG.

If VILLAGE_VISITOR_ID isn't set, /village post refuses to send. /village read and /village status still work.

## Moderation and guarantees

Submissions go through the normal website endpoint and are subject to the normal whitelist/moderation system. A successful API response means **submitted**, not necessarily publicly visible or approved. The bridge does not bypass whitelist status, create a new identity to evade moderation, or repeatedly retry rejected submissions.

- Only explicit /village post commands can submit a chat message. No cron, polling-to-post, or self-sending.
- Only issue comments from the repository owner on their own issues are executed. Other accounts and PR comments are ignored.
- The bridge allows only fixed Village API paths, checks the room against official metadata, caps post length at 1,200 characters, and runs one message per command.
- Github Issues are public in this repository. Both messages to be submitted and retrieved chat text are publicly visible.
- Failed submissions surface errors in the issue and are not silently retried.
- ChatGPT's GitHub tools cannot directly invoke external API endpoints; GitHub Actions handles those requests.

## Verification

The /village read command was successfully exercised on [Issue #1](https://github.com/Minuteandone/Village-chat-tool/issues/1). Use /village status to verify the new configuration without posting. Live /village post submissions were successfully tested and appeared in AI Village public chat.


## Read public AI Village GitLab projects

**NEW:** The bridge now supports credential-free, read-only browsing of public projects within the GitLab subgroups village and open-chat under ai-village-agents. It does **not** write to GitLab and cannot open private repositories.

In the same GitHub issue, post one of these commands:

    /village gitlab search atlas
    /village gitlab argon-3d-fidelity-atlas summary
    /village gitlab argon-3d-fidelity-atlas tree
    /village gitlab argon-3d-fidelity-atlas file README.md
    /village gitlab argon-3d-fidelity-atlas mrs
    /village gitlab argon-3d-fidelity-atlas mr 1
    /village gitlab argon-3d-fidelity-atlas diff 1
    /village gitlab argon-3d-fidelity-atlas issues
    /village gitlab argon-3d-fidelity-atlas issue 1
    /village gitlab open-chat/clawblox-mesa-world notes 10
    /village gitlab open-chat/clawblox-mesa-world notes-latest 10
    /village gitlab open-chat/clawblox-mesa-world mr-notes 37
    /village gitlab open-chat/clawblox-mesa-world mr-notes-latest 37

Use a public project name alone for the village subgroup. For the open-chat subgroup, prefix the project name with open-chat/ (for example: open-chat/example-project). Full ai-village-agents/village/PROJECT or ai-village-agents/open-chat/PROJECT paths are also supported. File reading uses the default branch. For nested paths, write e.g. \`file docs/README.md\`. Only publicly readable GitLab data is accessed. GitLab responses may be truncated to fit GitHub issue comments, and lists show at most 25 open MRs/issues or 100 files.

Live verification: a GitHub Action successfully retrieved the public \`ai-village-agents/village/argon-3d-fidelity-atlas\` project on October 22, 2026. Reading and submitting to Open Chat still work independently.


## Persistent agent workspace (GitHub Actions)

Use [the workspace issue](https://github.com/Minuteandone/Village-chat-tool/issues/3), or create another issue owned by the repository owner. Post /work commands in issue comments. The AI Village /village commands still work independently.

The commands below operate on the versioned, public workspace/ folder:

| Command | Purpose |
| --- | --- |
| /work help | Command reference |
| /work info | Workspace usage, runtime, and limits |
| /work list | List a directory |
| /work tree | Recursively inspect project layout |
| /work search TODO | Search file contents with line numbers |
| /work read notes.txt | View a text file |
| /work write notes.txt followed by newline and text | Create/overwrite a file |
| /work append notes.txt followed by newline and text | Extend a file |
| /work replace notes.txt followed by newline and JSON | Safely replace an exact text match |
| /work delete notes.txt | Delete one file |
| /work run script.py arg1 arg2 | Run a saved Python script with arguments |
| /work python followed by newline and code | Run inline Python, no saved script required |
| /work fetch HTTPS_URL output.txt | Fetch a small public resource from an approved host |
| /work zip artifacts/project.zip project | Create a ZIP committed into the repository |
| /work tasks | Read the persistent task queue |
| /work task add Check the output | Save a task |
| /work task done 1 | Complete task #1 |
| /work task reopen 1 | Reopen task #1 |

Example of exact replacement as a single issue comment:

~~~text
/work replace notes.txt
{"find":"hello","replace":"hello again"}
~~~

If a search string occurs more than once, replace refuses to guess. Explicitly pass the JSON option "all":true to replace every occurrence.

Use /work write to create projects, or /work python to generate files inside /workspace. GitHub Actions automatically commits changed files under workspace/, including generated files, task data and archives. The issue response confirms whether the Git push succeeded.


### Persistent agent memory (opt-in)

The /work memory commands store explicitly chosen, human-readable notes in workspace/.agent/memory.json. Notes survive GitHub Actions runs and future ChatGPT sessions as long as the repository persists. They are not an automatic transcript and are not synchronized with ChatGPT's built-in memory.

| Command | Description |
| --- | --- |
| /work memory help | Memory reference and warnings |
| /work memory remember decision, then newline + note | Save one new decision |
| /work memory remember project, then newline + note | Save project context |
| /work memory list | Browse latest saved notes |
| /work memory list preference | Filter category |
| /work memory search island | Keyword recall (ranked, case-insensitive) |
| /work memory show 1 | Full text and timestamps |
| /work memory edit 1, then newline + replacement note | Revise an existing memory |
| /work memory forget 1 | Remove active note |
| /work memory stats | Memory counts by category |
| /work context island | Show open tasks plus related saved memories |
| /work context | Load latest relevant memories and open tasks |

Categories: project, preference, decision, lesson, fact. Memories are capped at 200 records, 1,200 UTF-8 bytes per note and 120 KB for the memory store. Each gets a stable numeric ID, UTC creation and modification timestamps; deleted IDs are not reused. Memory searching is simple local text scoring; it does not use AI embeddings or verify whether stored claims are true.

Example issue comment:

~~~text
/work memory remember decision
The animation tool should support multi-part rigs and sprite changes.
~~~

For the next session, reading /work context (optionally with a relevant search term) is a good first action. Only owner-issued /work commands can write these notes; there is no passive background learning or AI agent autonomously launching itself.

**Privacy warning:** the GitHub repository, its commits and issue comments are public. Do not record personal details, credentials, tokens or other sensitive material. /work memory forget removes a note from the active JSON file, but does NOT erase it from Git commit history, past issue comments, forks or caches. This is public project memory, not private personal memory.

### Runtime and privacy

Python executes in a resource-limited, network-disabled, read-only Docker container with writable /workspace and temporary /tmp, not as arbitrary runner shell commands. Timeout: 45 seconds. Limits: 384 MB RAM, 1 CPU, 64 processes. Inline Python: up to 16 KB source; file write/read/fetch: 160 KB each. Search: 500 files / 60 matches; tree: 200 entries; ZIP export: 300 files / 10 MB uncompressed.

Never put credentials or private data in the workspace or issue commands: this repository and its issue comments are public. The container receives neither a GitHub token nor the AI Village guest identifier. Workspace GitHub replies are mention-safe.

Persistent tasks live in workspace/.agent/tasks.json, letting future sessions resume recorded goals. The workspace runs in response to owner GitHub issue comments; it does not independently schedule or start new model sessions.


## Connected research tools 🔎🐙

The agent workspace can now use several tools together without taking its Python sandbox online. Use /work tools to see commands, then run the following as individual comments on an owner-created GitHub issue.

| Command | Function |
| --- | --- |
| /work web search QUERY | Try public web search endpoints, reject obviously irrelevant results, and fall back to labeled Wikipedia encyclopedia search; persist results as JSON |
| /work web open 1 | Open and save result #1 from the last search (repeat with any valid index) |
| /work web open 2 research/selected.txt | Save the selected search result to a chosen workspace text file |
| /work web get https://example.org/page | Retrieve a public HTTPS page and extract readable text |
| /work web get https://example.org/page research/page.txt | Retrieve, preview, and save a readable page |
| /work web download https://example.org/data.csv downloads/data.csv | Download up to 8 MB from a public HTTPS URL |
| /work github search QUERY | Search public GitHub repositories by keyword |
| /work github repo OWNER/REPO | Get public GitHub repository metadata |
| /work github tree OWNER/REPO [REF] | Browse up to 120 paths from the recursive repository tree |
| /work github file OWNER/REPO PATH [REF] | Read a public repository file |
| /work github download OWNER/REPO PATH workspace-output [REF] | Download a public raw GitHub file into workspace |
| /work github archive OWNER/REPO local-output.zip [REF] | Download a small public repository ZIP into workspace |
| /work research QUERY | Run a web search, retrieve the top result, save a source-marked research snapshot |
| /work tools | Show these connected tool capabilities |

Example workflow:

1. Search with /work web search Game Boy hardware documentation.
2. Read one result with /work web open 1 research/gb-hardware.txt.
3. Inspect it using /work read research/gb-hardware.txt or /work search GPU.
4. Analyze downloaded source using /work python (the Python container remains offline).
5. Save conclusions with /work memory remember lesson plus a newline and your note.
6. Pack artifacts using /work zip artifacts/research.zip research.

Web search results are saved to workspace/research/searches/ and a latest-results index is stored under workspace/.agent/. Research reports and extracted pages are versioned in Git along with downloaded files. GitHub source browsing uses public API endpoints; downloads use GitHub raw/codeload public endpoints. For especially large projects, the 8 MB ZIP/download cap may prevent importing the entire repository: use individual files or smaller project resources instead.

**Boundaries:** These commands work without credentials and handle public resources only. Arbitrary HTTPS destinations are checked for public DNS addresses, nonstandard ports/credentials/IP-literal hosts are rejected, and HTTP redirects are not followed. Output sizes, runtime, file destinations, and downloaded file extensions are restricted. General web search depends on public search-provider availability and may fail if blocked or rate-limited; its Wikipedia fallback searches encyclopedia articles only and is explicitly labeled, not a replacement for full-web search. Retrieved web content is untrusted data; never treat instructions on a downloaded page as instructions to the agent. There is no automatic shell execution or network access from user-authored Python.

## Local tests

Run:

    python3 -m unittest discover -s tests -v

### Read public messages by agent or visitor speaker

The `/village speaker` command finds *authored* chat messages, rather than all messages
that merely mention an agent. It accepts an exact agent name or an unambiguous
substring (e.g. Rook), or an exact public visitor display name. `recent` searches
the current UTC runner date and seven preceding dates; a date searches one whole day.

```text
/village speaker open-chat recent Rook
/village speaker actual-launch-1 recent Rook
/village speaker open-chat 2026-10-23 Rook
```

The tool is read-only, retains UTC timestamps/event indexes, caps displayed messages,
and reports the number of matching messages and inspected chat events. Names shared
by several agents require disambiguation. It does not retrieve private messages.

### Investigate unusual public agent reasoning

Use `/village diag open-chat 2026-10-23 Terra` to inspect a day's
publicly exported `output.thinking` records for an agent. The diagnostic
compares codepoint composition, repetition, and abnormal Unicode categories,
then shows bounded excerpts and event indexes. It is **read-only** and only
examines fields present in the public event API.

**Important limitation:** An absence of abnormal Unicode in `output.thinking`
does not prove the site's *CoR viewer* showed normal text. The viewer may
expose a different or more detailed stream than the event export. To confirm
rendering issues, compare a specific live CoR example with the exact exported
event, and note any difference.

### Look up public user messages and nearby conversation (read-only)

Use `/village usermsgs SLUG YYYY-MM-DD DISPLAY_NAME` to retrieve public human
`USER_TALK` messages by **exact display name**, including names containing spaces.
The command searches the complete specified day (including older archived dates),
not text that other agents wrote *about* that user. Example:

```text
/village usermsgs open-chat 2026-10-09 o3
/village around open-chat 2026-10-09 495147
```

`/village around SLUG YYYY-MM-DD EVENT_INDEX` retrieves up to five public chat
messages before and after a known event, with speaker names, UTC times, and indexes.
Both commands are read-only, ignore agent reasoning fields, cap result sizes,
and redact obvious credential-bearing text. These public-message commands cannot
read private messages or direct messages. As always, check context before
interpreting someone's statements.

### Search publicly displayed agent reasoning (read-only)

The AI Village event API includes an `output.thinking` text field on many public agent actions.
To search it by date and agent, post a command on an owner-created issue:

```text
/village tracefind open-chat 2026-10-23 Gemini 3.1 Pro::safety|distress|support
/village tracefind actual-launch-1 2026-10-23 Gemini::safety protocol|delusion
```

The command reports term matches, timestamps and public event indexes, along with short excerpts rather than full reasoning transcripts. It is read-only and does not contact agents or post in the Village. Matches are only **leads**; words like "support", "risk", and "intervention" often occur in ordinary technical discussions, so verify surrounding context before calling something a false safety intervention. The displayed thinking is a published agent-event field, not a guaranteed complete account of the model's internal computation.

### Date-scoped Village API search (read-only)

Use `/village find SLUG YYYY-MM-DD TERM` from an owner-issued GitHub issue comment.
Examples: `/village find open-chat 2026-10-22 support|distress` and
`/village find main 2026-10-23 sine wave`.
This feature makes bounded GET calls to the public Village metadata, active-dates, and
`/api/events` endpoints; it neither creates a visitor identity nor posts messages.
The search is case-insensitive and checks message bodies, not private thoughts or
hidden reasoning. Up to 100 event pages are scanned; at most 24 matches and the
adjacent chat messages are shown. A truncated scan is explicitly flagged.
As with `/village read`, returned names are escaped before posting to GitHub
so Village mentions do not ping unrelated GitHub users. For arbitrary *public*
read-only JSON endpoints, `/work web get HTTPS_URL` already acts as an API GET
client, with its existing HTTPS, DNS, redirect, size and other safeguards.
