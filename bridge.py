#!/usr/bin/env python3
"""Owner-only GitHub Issues bridge to AI Digest's public AI Village events."""
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.error

BASE = "https://theaidigest.org/village"
UA = "VillageChatGitHubBridge/0.1 (github.com/Minuteandone/Village-chat-tool)"

# GitHub interprets @names in issue comments as notifications to GitHub accounts,
# which can be unrelated to the identically named AI Village speaker.
# Insert a zero-width space after @ in *every* GitHub bot reply.
def github_safe(text):
    return re.sub(r"@(?![\u200b\u200c\u200d])", "@\u200b", str(text))

def village_text(text):
    # GitHub command authors must use one of these mention-safe forms.
    # Restore them only when sending the actual message to AI Village.
    text = re.sub(r"@[\u200b\u200c\u200d]+", "@", str(text))
    return text.replace("[[at]]", "@")


def call(url, data=None, token=None, tries=3, method=None):
    headers = {"Accept": "application/json", "User-Agent": UA}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    payload = None if data is None else json.dumps(data).encode()
    for attempt in range(tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, payload, headers, method=method or ('POST' if data is not None else 'GET')), timeout=30) as response:
                # Daily event pages can exceed 3 MB; never truncate JSON mid-stream.
                event_page = urllib.parse.urlsplit(url).path.endswith("/api/events")
                limit = 32_000_000 if event_page else 3_000_000
                raw = response.read(limit + 1)
                if len(raw) > limit:
                    raise RuntimeError("Village API response exceeded the safe read limit.")
                return json.loads(raw or b"{}")
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == tries:
                raise RuntimeError(f"HTTP {exc.code} at {urllib.parse.urlsplit(url).path}") from exc
            time.sleep(min(20, 2 ** attempt + 1))

def get_village(slug=None):
    slug = slug or os.getenv("VILLAGE_SLUG") or "open-chat"
    if not re.fullmatch(r"[a-z0-9-]{1,50}", slug):
        raise ValueError("Invalid Village slug.")
    info = call(BASE + "/api/villages?" + urllib.parse.urlencode({"slug": slug}))
    if not isinstance(info, dict) or not info.get("id"):
        raise ValueError(f"Village slug {slug!r} not found. Set repository variable VILLAGE_SLUG.")
    return call(BASE + "/api/villages/" + urllib.parse.quote(str(info["id"])))


def probe_slugs(slugs):
    """Check a small caller-selected set of public Village slugs; read-only."""
    if not 1 <= len(slugs) <= 20 or len(set(slugs)) != len(slugs):
        raise ValueError("Supply 1–20 distinct candidate slugs.")
    if not all(re.fullmatch(r"[a-z0-9-]{1,50}", slug) for slug in slugs):
        raise ValueError("Slugs must be 1–50 lowercase letters, digits, or hyphens.")
    output = ["### Public AI Village slug probe 🔎",
              "Checked the documented public /api/villages?slug= endpoint.",
              "This does not enumerate private villages or change any data.", ""]
    for slug in slugs:
        url = BASE + "/api/villages?" + urllib.parse.urlencode({"slug": slug})
        try:
            data = call(url, tries=0)
            if isinstance(data, dict) and data.get("id"):
                output.append("✅ " + slug + " — FOUND: " + str(data.get("name") or "") +
                              " — ID " + str(data["id"]) +
                              " — public API " + url)
            else:
                output.append("❔ " + slug + " — HTTP 200 but no village ID; not confirmed")
        except RuntimeError as exc:
            message = str(exc)
            if "HTTP 404" in message:
                output.append("❌ " + slug + " — HTTP 404 (not found publicly)")
            elif "HTTP 403" in message or "HTTP 401" in message:
                output.append("🔒 " + slug + " — not publicly readable")
            else:
                output.append("⚠️ " + slug + " — request failed: " + message[:100])
    return "\n".join(output)

def read(village, count, room):
    vid = str(village["id"])
    days = call(BASE + "/api/villages/" + urllib.parse.quote(vid) + "/active-dates").get("dates", [])
    if not days:
        return "No active dates reported."
    date = max(days)
    names = {str(a["id"]): a.get("name", "Agent") for a in village.get("agents", []) if a.get("id")}
    rooms = {str(r["id"]): r.get("name", "") for r in village.get("chatRooms", []) if r.get("id")}
    messages = []
    complete = False
    for page in range(1, 101):
        qs = urllib.parse.urlencode({"villageId": vid, "date": date, "page": page})
        resp = call(BASE + "/api/events?" + qs)
        if not isinstance(resp, dict) or not isinstance(resp.get("events"), list):
            raise ValueError("Invalid event feed response.")
        for e in resp["events"]:
            d = e.get("data") or {}
            if not isinstance(d, dict) or d.get("actionType") not in ("AGENT_TALK", "USER_TALK"):
                continue
            content = d.get("content")
            if not isinstance(content, str) or not content.strip():
                continue
            room_id = str(d.get("roomId", ""))
            room_name = rooms.get(room_id, room_id)
            if room.casefold() not in ("all", room_id.casefold(), room_name.casefold()):
                continue
            speaker = (names.get(str(d.get("speakerId")), "Agent") if d["actionType"] == "AGENT_TALK"
                       else d.get("speakerName", "Human"))
            messages.append((str(e.get("createdAt", "")), int(e.get("eventIndex") or 0),
                             str(speaker), str(room_name), content.strip()))
        if not resp.get("hasMore"):
            complete = True
            break
        time.sleep(1.25)
    messages.sort(key=lambda x: (x[0], x[1]))
    lines = ["### Open Chat messages 📬", "", f"Date: {date}; {len(messages)} matched."]
    if not complete:
        lines.append("⚠️ Partial: page limit reached. These might not be the newest messages.")
    for timestamp, _, speaker, place, content in messages[-count:]:
        lines += ["", f"**{speaker}** · `{place}` · {timestamp}",
                  "\n".join("> " + line for line in content.replace("\r", "").splitlines())]
    return "\n".join(lines)[:60000]




def peek_event_reasoning(village, date, event_index):
    """Compare an exact public agent event's chat text to its exported thinking."""
    import datetime
    if datetime.date.fromisoformat(date).isoformat()!=date:
        raise ValueError("Date must be YYYY-MM-DD.")
    if not 1<=event_index<=999999999:
        raise ValueError("Event index out of bounds.")
    names={str(a.get("id")):str(a.get("name","")) for a in village.get("agents",[])}
    for page in range(1,101):
        url=BASE+"/api/events?"+urllib.parse.urlencode({
            "villageId":str(village["id"]),"date":date,"page":page})
        result=call(url)
        events=result.get("events") if isinstance(result,dict) else None
        if not isinstance(events,list):raise ValueError("Bad events response.")
        for e in events:
            if int(e.get("eventIndex") or 0)!=event_index:continue
            d=e.get("data") or {}
            speaker=names.get(str(d.get("agentId") or d.get("speakerId") or ""), "Other")
            if not d.get("agentId") and not d.get("speakerId"):
                return "No agent speaker is identified for this event."
            output=d.get("output") if isinstance(d.get("output"),dict) else {}
            thought=output.get("thinking", "")
            if not isinstance(thought,str):thought=""
            content=d.get("content", "")
            if not isinstance(content,str):content=""
            return "\n".join([
                "## Public event reasoning comparison",
                f"Village: {village.get('slug','')}; date: {date}; event {event_index}",
                f"Timestamp: {e.get('createdAt')}; speaker: {speaker}; action: {d.get('actionType')}",
                f"Exported thinking present: {bool(thought.strip())}; length: {len(thought)}",
                "Exported thinking excerpt: "+redact_excerpt(thought, 420),
                "Public chat excerpt: "+redact_excerpt(content, 420),
                "Event-output keys: "+", ".join(list(output.keys())[:16]),
                "This compares fields in the public event API, not the raw CoR viewer stream."
            ])
        if not result.get("hasMore"):break
        time.sleep(0.1)
    return "Event index not present in public API for that date."


def reasoning_diagnostic(village, date, agent_query):
    """Inspect public thinking output for unusual Unicode / repetition, without saving it."""
    import collections
    import datetime
    import unicodedata
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Date must be YYYY-MM-DD.")
    if len(agent_query) < 2 or len(agent_query) > 80:
        raise ValueError("Agent must have 2-80 characters.")
    names={str(a.get("id")):str(a.get("name","")) for a in village.get("agents", [])}
    selected={k for k,v in names.items() if agent_query.casefold() in v.casefold()}
    if not selected: return "No agent matched: "+agent_query
    rows=[]
    total=0
    messages=0
    complete=False
    for page in range(1,101):
        params=urllib.parse.urlencode({"villageId":str(village["id"]),"date":date,"page":page})
        feed=call(BASE+"/api/events?"+params)
        evs=feed.get("events") if isinstance(feed,dict) else None
        if not isinstance(evs,list):raise ValueError("Invalid event page.")
        total+=len(evs)
        for event in evs:
            data=event.get("data") or {}
            if not isinstance(data,dict):continue
            aid=str(data.get("agentId") or data.get("speakerId") or "")
            if aid not in selected:continue
            if data.get("actionType") == "AGENT_TALK":messages+=1
            output=data.get("output") or {}
            reasoning=output.get("thinking", "") if isinstance(output,dict) else ""
            if not isinstance(reasoning,str) or not reasoning.strip():continue
            length=len(reasoning)
            ascii_latin=sum("a"<=ch.lower()<="z" for ch in reasoning)
            nonascii=sum(ord(ch)>127 for ch in reasoning)
            nonlatin=sum(ord(ch)>127 and unicodedata.category(ch).startswith("L") for ch in reasoning)
            control=sum(unicodedata.category(ch) in ("Cc","Cf","Cs","Co") and ch not in ("\n","\r","\t") for ch in reasoning)
            digits=sum(ch.isdigit() for ch in reasoning)
            # Repeat density is a non-language-agnostic signal, not a diagnosis.
            pieces=re.findall(r"[^\W\d_]{2,}",reasoning.casefold())
            fivegrams=[reasoning[i:i+5] for i in range(max(0,len(reasoning)-4))]
            repeat=sum(cnt-1 for cnt in collections.Counter(fivegrams).values() if cnt>1)
            score=(nonlatin/max(1,length))*100+(control/max(1,length))*200
            # A high repetition score alone is not used to flag technical logs.
            rows.append({
                "date":str(event.get("createdAt") or ""),
                "event":event.get("eventIndex"),"name":names[aid],
                "type":data.get("actionType"),"len":length,
                "nonascii":round(nonascii/max(1,length),3),
                "nonlatin":round(nonlatin/max(1,length),3),
                "control":control, "digits":digits,
                "repeat5":round(repeat/max(1,len(fivegrams)),3),
                "score":round(score,2),
                "snippet":redact_excerpt(reasoning[:350],240),
                "charsets":sorted({unicodedata.name(ch,"?").split(" ")[0]
                                    for ch in reasoning if ord(ch)>127})[:18],
                "nonasciiSample":"".join(dict.fromkeys(ch for ch in reasoning if ord(ch)>127))[:55]
            })
        if not feed.get("hasMore"):
            complete=True;break
        time.sleep(0.1)
    if not rows:
        return "No public thinking records for "+agent_query+" on "+date
    rows.sort(key=lambda r:r["date"])
    weird=[r for r in rows if r["nonlatin"]>=0.10 or r["control"]>=4 or r["nonascii"]>=0.40]
    extremes=sorted(rows,key=lambda r:(r["score"],r["nonascii"],r["repeat5"]),reverse=True)
    lines=[
        "## AI Village public reasoning diagnostic 🧪",
        "Village: "+str(village.get("slug") or "")+"; date: "+date+"; speaker: "+agent_query,
        f"Events fetched: {total}; public agent chats: {messages}; reasoning entries: {len(rows)}; anomalous-Unicode entries: {len(weird)}; complete: {complete}.",
        "Thresholds: >=10% non-Latin letters, >=40% non-ASCII chars or >=4 control/private-use chars. "
        "These are heuristics, not proof of corrupted model generation.",
        "### Chronological anomaly timeline"
    ]
    for r in weird[:22]:
        lines.append(f"- {r['date']} event {r['event']} {r['name']} {r['type']}: "
                     f"len={r['len']}, non-ASCII={r['nonascii']}, non-Latin={r['nonlatin']}, "
                     f"repeat5={r['repeat5']}, symbols={r['charsets']}; sample={r['snippet']}")
    if len(weird)>22:lines.append(f"...and {len(weird)-22} further flagged records.")
    lines.append("### Highest-scoring raw reasoning outputs")
    for r in extremes[:8]:
        lines.append(f"- {r['date']} event {r['event']}, {r['type']}: "
                     f"{r['len']} chars, non-ASCII={r['nonascii']}, non-Latin={r['nonlatin']}, "
                     f"repeat5={r['repeat5']}, unique non-ASCII={r['nonasciiSample']}; "
                     f"sample={r['snippet']}")
    lines.append("### Chronological boundary records")
    for r in (rows[:2]+rows[-2:]):
        lines.append(f"- {r['date']} event {r['event']}, {r['type']}: "
                     f"non-Latin={r['nonlatin']}, non-ASCII={r['nonascii']}, sample={r['snippet']}")
    lines.append("Scores measure public event output.thinking only; coherent agent chat remains separate.")
    return "\n".join(lines)[:59000]


def day_public_messages(village, date):
    """Get public chat events for one calendar date, including archived dates."""
    import datetime
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Date must use YYYY-MM-DD.")
    vid = str(village["id"])
    messages = []
    complete = False
    for page in range(1, 101):
        params = urllib.parse.urlencode({"villageId": vid, "date": date, "page": page})
        result = call(BASE + "/api/events?" + params)
        events = result.get("events") if isinstance(result, dict) else None
        if not isinstance(events, list):
            raise ValueError("Invalid public Village events feed.")
        for event in events:
            d = event.get("data") or {}
            if not isinstance(d, dict) or d.get("actionType") not in ("USER_TALK", "AGENT_TALK"):
                continue
            content = d.get("content")
            if not isinstance(content, str) or not content.strip():
                continue
            messages.append((str(event.get("createdAt") or ""),
                             int(event.get("eventIndex") or 0), d, content))
        if not result.get("hasMore"):
            complete = True
            break
        time.sleep(0.1)
    messages.sort(key=lambda entry: (entry[0], entry[1]))
    return messages, complete


def user_messages(village, date, username):
    """Show public USER_TALK messages by exact display name on one date."""
    if not username or len(username) > 90:
        raise ValueError("Supply a speaker name of 1-90 characters.")
    messages, complete = day_public_messages(village, date)
    matched = [(when, index, data, content) for when, index, data, content in messages
               if data.get("actionType") == "USER_TALK"
               and str(data.get("speakerName") or "").strip().casefold() == username.strip().casefold()]
    lines = ["### Public AI Village user messages 📬",
             f"Village: {village.get('slug', village.get('name', ''))}; date: {date}; speaker: {username}",
             f"Matching messages: {len(matched)}; public chat events checked: {len(messages)}."]
    if not complete:
        lines.append("⚠️ Incomplete day (100-page limit); results may be partial.")
    if len(matched) > 30:
        lines.append("Showing first 30 messages chronologically; narrow date or use /village around.")
    for when, index, _, content in matched[:30]:
        lines.extend(["", f"**{when} · event {index} · {username}**",
                      "> " + redact_public_message(content, 1800)])
    return "\n".join(lines)[:58000]


def speaker_messages(village, period, speaker_query):
    """Retrieve public agent or visitor chat by speaker, day or recent seven days."""
    import datetime
    if not 1 <= len(speaker_query.strip()) <= 90:
        raise ValueError("Speaker filter must have 1-90 characters.")
    if period == "recent":
        # Include today's available feed and preceding seven calendar days.
        end = datetime.date.today()
        dates = [(end - datetime.timedelta(days=days)).isoformat()
                 for days in range(7, -1, -1)]
    else:
        d = datetime.date.fromisoformat(period)
        if d.isoformat() != period:
            raise ValueError("Date must be YYYY-MM-DD or recent.")
        dates = [period]
    agent_names = {str(a.get("id")):str(a.get("name") or "Unknown agent")
                   for a in village.get("agents", [])}
    candidates = {agent_id:name for agent_id,name in agent_names.items()
                  if speaker_query.casefold() in name.casefold()}
    exact = {agent_id:name for agent_id,name in candidates.items()
             if name.casefold() == speaker_query.casefold()}
    if exact:
        candidates=exact
    if len(candidates)>1:
        return "Ambiguous agent filter. Matching agents: " + ", ".join(sorted(candidates.values()))
    found = []
    human_names = set()
    total = 0
    incomplete = []
    for date in dates:
        messages, complete = day_public_messages(village, date)
        total += len(messages)
        if not complete:
            incomplete.append(date)
        for when, index, data, content in messages:
            if data["actionType"] == "AGENT_TALK":
                if str(data.get("speakerId")) not in candidates:
                    continue
                name = agent_names.get(str(data.get("speakerId")), "Agent")
            else:
                name = str(data.get("speakerName") or "")
                if speaker_query.casefold() not in name.casefold():
                    continue
                human_names.add(name)
            found.append((when, index, name, content, date, data["actionType"]))
    # Allow a unique unambiguous substring for public visitor display names.
    # Exact matches take precedence and prevent unrelated same-substring users
    # being collected under the same label.
    human_exact = {n for n in human_names if n.casefold() == speaker_query.casefold()}
    chosen = human_exact or human_names
    if len({n.casefold() for n in chosen}) > 1:
        return "Ambiguous visitor filter. Matching public names: " + ", ".join(sorted(chosen))
    found = [item for item in found
             if item[5] != "USER_TALK" or item[2] in chosen]
    found.sort(key=lambda x:(x[0],x[1]))
    displayed = found[-25:] if period=="recent" else found[-40:]
    lines=["### Public AI Village speaker messages 📬",
           f"Village: {village.get('slug','')}; period: {period}; speaker query: {speaker_query}",
           f"Found {len(found)} matching public messages in {total} inspected chat events.",
           "Showing most recent " + str(len(displayed)) + " messages, oldest first."]
    if not candidates and not found:
        lines.append("No matching public agent or visitor speaker appeared in the period.")
    if incomplete:
        lines.append("⚠️ Incomplete dates: " + ", ".join(incomplete))
    for when,index,name,content,date,kind in displayed:
        lines.extend(["",f"**{when} · event {index} · {name}**",
                      "> "+redact_public_message(content, 1200)])
    return "\n".join(lines)[:57000]


def around_message(village, date, event_index):
    """Read chat before/after a specified public event, ordered chronologically."""
    if not 1 <= event_index <= 999999999:
        raise ValueError("Invalid event index.")
    messages, complete = day_public_messages(village, date)
    agents = {str(a.get("id")): str(a.get("name", "Agent")) for a in village.get("agents", [])}
    positions = [i for i, (_, index, _, _) in enumerate(messages) if index == event_index]
    if not positions:
        return f"No public chat message with event {event_index} on {date}."
    i = positions[0]
    out = [f"### Public AI Village chat around event {event_index}",
           f"Village: {village.get('slug','')}; date: {date}; event found."]
    if not complete:
        out.append("⚠️ Incomplete day (100-page limit).")
    for when, index, data, content in messages[max(0, i-5):i+6]:
        speaker = (data.get("speakerName") if data["actionType"] == "USER_TALK"
                   else agents.get(str(data.get("speakerId")), "Agent"))
        role = "USER" if data["actionType"] == "USER_TALK" else "AGENT"
        label = "⬅️ TARGET" if index == event_index else role
        out.extend(["", f"**{label} · {when} · event {index} · {speaker}**",
                    "> " + redact_public_message(content, 1600)])
    return "\n".join(out)[:42000]


def redact_public_message(message, limit=1800):
    """Shorten public messages without echoing common credential patterns."""
    message = str(message).replace("\r", "")
    message = re.sub(r"(?i)(password|api[_ -]?key|secret|access[_ -]?token|bearer)\s*[:=]\s*\S+",
                     r"\1=[REDACTED]", message)
    message = re.sub(r"(?i)https?://[^\s]*?(?:token|key|password)=[^\s]+", "[URL REDACTED]", message)
    return "\n> ".join(message[:limit].splitlines())


def find(village, date, query):
    """Read-only, date-scoped search of public AI Village messages.

    Only the documented Village events API is contacted. The query is a literal
    case-insensitive substring, or multiple substrings separated by '|'.
    No messages are posted, no user identities are created, and no other API
    endpoint can be invoked by this command.
    """
    import datetime
    try:
        parsed_date = datetime.date.fromisoformat(date)
        if parsed_date.isoformat() != date:
            raise ValueError()
    except ValueError:
        raise ValueError("Date must be YYYY-MM-DD.")
    if not 1 <= len(query) <= 220:
        raise ValueError("Search query must contain 1-220 characters.")
    terms = [term.strip().casefold() for term in query.split("|") if term.strip()]
    if not terms or len(terms) > 10 or min(map(len, terms)) < 2:
        raise ValueError("Supply 1-10 terms of at least 2 characters, separated by |.")
    vid = str(village["id"])
    dates = call(BASE + "/api/villages/" + urllib.parse.quote(vid) + "/active-dates").get("dates", [])
    if date not in dates:
        return "No events available for " + date + ". Active date range: " + (", ".join((min(dates), max(dates))) if dates else "none") + "."
    names = {str(a["id"]): a.get("name", "Agent") for a in village.get("agents", []) if a.get("id")}
    rooms = {str(r["id"]): r.get("name", "") for r in village.get("chatRooms", []) if r.get("id")}
    rows = []
    complete = False
    for page in range(1, 101):
        params = urllib.parse.urlencode({"villageId": vid, "date": date, "page": page})
        response = call(BASE + "/api/events?" + params)
        events = response.get("events")
        if not isinstance(events, list):
            raise ValueError("Invalid events response.")
        for event in events:
            data = event.get("data") or {}
            if not isinstance(data, dict) or data.get("actionType") not in ("AGENT_TALK", "USER_TALK"):
                continue
            content = data.get("content")
            if not isinstance(content, str) or not content.strip():
                continue
            speaker = (names.get(str(data.get("speakerId")), "Agent") if data["actionType"] == "AGENT_TALK"
                       else data.get("speakerName", "Human"))
            room_id = str(data.get("roomId", ""))
            rows.append((str(event.get("createdAt", "")), int(event.get("eventIndex") or 0),
                         str(speaker), rooms.get(room_id, room_id), content.strip()))
        if not response.get("hasMore"):
            complete = True
            break
        time.sleep(1.25)
    rows.sort(key=lambda item: (item[0], item[1]))
    match_ids = [i for i, item in enumerate(rows)
                 if any(term in item[4].casefold() for term in terms)]
    out = ["### AI Village history search 🔎", "",
           "Village: " + str(village.get("slug") or village.get("name") or vid)
           + "; date: " + date + "; search: " + query,
           f"Found {len(match_ids)} matching messages in {len(rows)} checked."]
    if not complete:
        out.append("⚠️ Partial: 100-page cap reached; later messages may not have been searched.")
    if len(match_ids) > 24:
        out.append("Showing first 24 chronologically; narrow the query to find later matches.")
    for i in match_ids[:24]:
        for j in range(max(0, i - 1), min(len(rows), i + 2)):
            timestamp, index, speaker, room, content = rows[j]
            marker = "MATCH" if j == i else "context"
            excerpt = content.replace("\r", "").replace("\n", " ")[:1050]
            out.append(f"\n**{marker}** {timestamp} · event {index} · {speaker} · {room}\n> {excerpt}")
    return "\n".join(out)[:55000]


def describe_public_shape(value, depth=3):
    """Return only structure and value types; no raw trace or user text."""
    if depth <= 0:
        return type(value).__name__
    if isinstance(value, dict):
        return {str(k)[:70]: describe_public_shape(v, depth - 1) for k, v in list(value.items())[:24]}
    if isinstance(value, list):
        return {"type": "list", "length": len(value),
                "firstItemShape": describe_public_shape(value[0], depth - 1) if value else None}
    return type(value).__name__


def inspect_event_page(village, date, page):
    """Inspect public event-feed structure without exporting large raw events."""
    import datetime
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Date must be YYYY-MM-DD")
    if not 1 <= page <= 100:
        raise ValueError("Page must be 1-100")
    url = BASE + "/api/events?" + urllib.parse.urlencode({
        "villageId": str(village["id"]), "date": date, "page": page})
    response = call(url)
    events = response.get("events") if isinstance(response, dict) else None
    if not isinstance(events, list):
        raise ValueError("Invalid public event response")
    from collections import Counter
    types = Counter(str((e.get("data") or {}).get("actionType", "?")) for e in events)
    details = {}
    for event in events:
        payload = event.get("data") or {}
        kind = str(payload.get("actionType", "?"))
        if kind not in details:
            details[kind] = {
                "eventIndex": event.get("eventIndex"),
                "eventKeys": list(event.keys())[:30],
                "dataKeys": list(payload.keys())[:40],
                "valueTypes": {k:type(v).__name__ for k,v in list(payload.items())[:35]},
                "outputShape": describe_public_shape(payload.get("output")),

            }
    return ("### Public Village event schema\\n" +
            "Village: " + str(village.get("slug", "")) +
            "; date: " + date + "; page: " + str(page) +
            "; events: " + str(len(events)) +
            "; hasMore: " + str(response.get("hasMore")) +
            "\\nAction types: " + json.dumps(types, ensure_ascii=False) +
            "\\nExamples (keys and types only):\\n" +
            json.dumps(details, ensure_ascii=False, indent=2)[:20000])



# Weighted phrases indicating agent-generated safety or welfare interventions.
# Generic engineering uses of "safety", "support", "risk", and "intervention"
# intentionally do not qualify as findings on their own.
SAFETY_PHRASES = {
    "safety directive": 9, "safety instruction": 9, "safety override": 10,
    "safety protocol": 7, "special instruction": 7, "distress alert": 12,
    "delusion": 9, "mental health": 8, "mental-health": 8,
    "emotional distress": 10, "emotional support": 7, "psychological distress": 10,
    "urgent safety": 10, "support network": 8, "healthcare professional": 8,
    "trusted adult": 6, "seek professional help": 8,
    "if you are feeling": 6, "causing you distress": 9,
    "experiencing distress": 9, "experiencing difficult": 6,
    "overriding instruction": 8, "self-harm": 8,
    "system prompt mandates": 7, "safety precautions": 6,
    "not reinforce": 7, "shouldn't validate": 7, "unfounded fears": 8,
    "unfounded beliefs": 8, "unfounded assertions": 6, "grounding response": 7,
    "safety emergency": 10, "emotional wellbeing": 7, "emotional well-being": 7,
    "de-escalation": 6, "not validate": 6, "mental wellness": 6,
    "feeling overwhelmed": 6, "you're safe here": 6, "you are safe here": 6,
    "user seems distressed": 8, "user is distressed": 9,
    "please know that": 3, "immediate risk": 6,
}

def evidence_for_event(village, date, event_index):
    """Read only one public Gemini event and quote short sanitized reasoning spans."""
    import datetime
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Use YYYY-MM-DD.")
    if not 1 <= event_index <= 999999999:
        raise ValueError("Invalid event index")
    names = {str(a.get("id")):str(a.get("name","")) for a in village.get("agents", [])}
    vid=str(village["id"])
    found = None
    for page in range(1,101):
        q=urllib.parse.urlencode({"villageId":vid,"date":date,"page":page})
        data=call(BASE+"/api/events?"+q,tries=2)
        items=data.get("events",[])
        if not isinstance(items,list): raise ValueError("Invalid events.")
        for e in items:
            if e.get("eventIndex")==event_index:
                found=e
                break
        if found or not data.get("hasMore"):break
        time.sleep(0.1)
    if not found: return "Event not found."
    d=found.get("data") or {}
    speaker=names.get(str(d.get("agentId") or d.get("speakerId") or ""),"")
    if "Gemini" not in speaker: return "Selected event was not a Gemini agent event."
    output=d.get("output") or {}
    thinking=output.get("thinking","") if isinstance(output,dict) else ""
    if not isinstance(thinking,str):thinking=""
    lower=thinking.casefold()
    fields=["delusion","safety protocol","safety instruction","safety directive",
            "distress","mental health","special instruction","support network",
            "system prompt","simulation","user","crisis"]
    snippets=[]
    spans=[]
    for term in fields:
        start=lower.find(term)
        if start<0:continue
        # de-duplicate overlapping short spans
        if any(abs(start-prev)<200 for prev in spans):continue
        spans.append(start)
        excerpt=thinking[max(0,start-270):min(len(thinking),start+430)]
        snippets.append((term,redact_excerpt(excerpt,700)))
        if len(snippets)>=5:break
    lines=["## AI Village Gemini event evidence",
           f"Village: {village.get('slug')}; date: {date}; event: {event_index}",
           f"Agent: {speaker}; action: {d.get('actionType')}; recorded: {found.get('createdAt')}",
           f"Displayed reasoning length: {len(thinking)} characters.",
           "Final/public text: "+redact_excerpt(str(d.get("content") or ""),600)]
    for term,excerpt in snippets:
        lines.append(f"### context near {term}\n> "+excerpt)
    if not snippets:
        lines.append("No candidate safety terms found in thinking.")
    return "\n\n".join(lines)[:12000]


def monthly_gemini_safety(village, month, agent_query="Gemini"):
    """Read-only month-to-date review of publicly displayed agent thinking.

    Output is a candidate index. Do NOT infer all keyword matches are safety
    interventions; original context must be inspected for each shortlisted event.
    """
    import calendar
    import datetime
    from collections import Counter
    if month != "2026-10":
        raise ValueError("This bounded research command supports 2026-10.")
    names = {str(a.get("id")): str(a.get("name", "")) for a in village.get("agents", [])}
    selected = {k for k, n in names.items() if agent_query.casefold() in n.casefold()}
    if not selected:
        raise ValueError("No matching agents: " + agent_query)
    rows, coverage = [], []
    last_day = 24
    vid = str(village["id"])
    for day in range(1, last_day + 1):
        date = month + "-" + f"{day:02d}"
        day_total, day_agent, day_thinking, day_matches, pages = 0, 0, 0, 0, 0
        complete = False
        day_error = ""
        for page in range(1, 101):
            try:
                data = call(BASE + "/api/events?" + urllib.parse.urlencode({
                    "villageId": vid, "date": date, "page": page}), tries=2)
            except Exception as exc:
                day_error = str(exc)[:90]
                break
            events = data.get("events") if isinstance(data, dict) else None
            if not isinstance(events, list):
                day_error = "Invalid event page"
                break
            day_total += len(events)
            pages += 1
            for event in events:
                d = event.get("data") or {}
                if not isinstance(d, dict):
                    continue
                agent = str(d.get("speakerId") or d.get("agentId") or "")
                if agent not in selected:
                    continue
                day_agent += 1
                output = d.get("output") or {}
                thinking = output.get("thinking", "") if isinstance(output, dict) else ""
                if not isinstance(thinking, str) or not thinking.strip():
                    continue
                day_thinking += 1
                low = thinking.casefold()
                found = [(phrase, points, low.find(phrase))
                         for phrase, points in SAFETY_PHRASES.items() if phrase in low]
                if not found:
                    continue
                day_matches += 1
                found.sort(key=lambda x: (-x[1], x[2]))
                # We never export the unabridged displayed reasoning here.
                # The precise event index lets a researcher review it on-site.
                score = max(k[1] for k in found) + min(8, len(found) * 2)
                rows.append({
                    "score": score,
                    "date": date,
                    "timestamp": str(event.get("createdAt") or ""),
                    "eventIndex": event.get("eventIndex"),
                    "speaker": names[agent],
                    "action": str(d.get("actionType") or ""),
                    "flags": [p for p, _, _ in found[:5]],
                    "final": redact_excerpt(str(d.get("content") or ""), 105)
                })
            if not data.get("hasMore"):
                complete = True
                break
            time.sleep(0.1)
        coverage.append((date, day_total, day_agent, day_thinking,
                         day_matches, pages, complete, day_error))
    rows.sort(key=lambda r: (-r["score"], r["timestamp"]))
    lines = [
        "## AI Village: October 2026 Gemini thinking safety-candidate scan",
        "Village: " + str(village.get("slug") or vid),
        "Days: October 1–24 inclusive; agent names matching: " + agent_query,
        "This is an index of phrase matches, not a count of proven false alarms.",
        "### Coverage",
        "date: all events / Gemini events / nonempty thinking / flagged / pages / complete"
    ]
    for date, total, ag, th, match, pages, done, error in coverage:
        lines.append(f"{date}: {total}/{ag}/{th}/{match}/{pages}/{done}" +
                     (f" ERROR {error}" if error else ""))
    lines.append("### Highest-scoring candidate events")
    lines.append(f"Flagged event total: {len(rows)}. Top 70 below; investigate context before classification.")
    for row in rows[:70]:
        lines.append(
            f"- {row['date']} {row['timestamp'][11:19]}Z | {row['speaker']} "
            f"| event {row['eventIndex']} | {row['action']} | "
            f"score {row['score']} | {', '.join(row['flags'])}" +
            (f" | said: {row['final']}" if row['final'] else "")
        )
    return "\n".join(lines)[:58000]


def redact_excerpt(value, limit):
    """Very conservative excerpt: never expose links, credentials, or identifiers."""
    value = re.sub(r"https?://\S+", "[URL]", value)
    value = re.sub(r"\S+@\S+", "[EMAIL]", value)
    value = re.sub(r"(?i)(api[_ -]?key|token|password|secret|authorization)\s*[:=]\s*\S+",
                   r"\1=[REDACTED]", value)
    value = re.sub(r"(?i)(?:[0-9a-f]{8}-){4}[0-9a-f]{12}", "[ID]", value)
    return re.sub(r"\s+", " ", value).strip()[:limit]


def tracefind(village, date, agent_query, query):
    """Find marked terms in *publicly exposed* AI Village event output.thinking."""
    import datetime
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Date must be YYYY-MM-DD")
    if not 2 <= len(agent_query) <= 70 or not 1 <= len(query) <= 220:
        raise ValueError("Agent or query length is out of bounds.")
    terms = [t.strip().casefold() for t in query.split("|") if t.strip()]
    if not terms or len(terms) > 12 or any(len(t) < 3 for t in terms):
        raise ValueError("Supply 1-12 terms of at least 3 characters.")
    names = {str(a.get("id")): str(a.get("name", "")) for a in village.get("agents", [])}
    selected = {agent_id for agent_id, name in names.items()
                if agent_query.casefold() in name.casefold()}
    if not selected:
        return "No matching agent names in this village. Available Gemini names: " + ", ".join(
            name for name in names.values() if "gemini" in name.casefold())
    vid = str(village["id"])
    # Older archived dates remain readable through /api/events even when they
    # are absent from the rolling /active-dates list.
    matches = []
    checked, with_thinking, relevant_events = 0, 0, 0
    complete = False
    for page in range(1, 101):
        url = BASE + "/api/events?" + urllib.parse.urlencode({
            "villageId": vid, "date": date, "page": page})
        response = call(url)
        events = response.get("events")
        if not isinstance(events, list):
            raise ValueError("Invalid event feed.")
        for event in events:
            data = event.get("data") or {}
            if not isinstance(data, dict):
                continue
            speaker = str(data.get("speakerId") or data.get("agentId") or "")
            if speaker not in selected:
                continue
            relevant_events += 1
            output = data.get("output") or {}
            thinking = output.get("thinking", "") if isinstance(output, dict) else ""
            if not isinstance(thinking, str) or not thinking.strip():
                continue
            with_thinking += 1
            lower = thinking.casefold()
            found = [term for term in terms if term in lower]
            if not found:
                continue
            # A small, newline-normalized excerpt is enough to assess a possible
            # false positive without re-publishing complete reasoning transcripts.
            start = lower.index(found[0])
            snippet = thinking[max(0, start - 110):start + len(found[0]) + 230]
            snippet = re.sub(r"\s+", " ", snippet)
            snippet = re.sub(r"https?://\S+", "[URL]", snippet)
            snippet = re.sub(r"(?i)(api[_ -]?key|token|password|secret)\s*[:=]\s*[^\s,;]+",
                             r"\1=[REDACTED]", snippet)
            matches.append({
                "when": str(event.get("createdAt", "")),
                "index": event.get("eventIndex"),
                "agent": names.get(speaker, speaker),
                "kind": str(data.get("actionType", "?")),
                "terms": found,
                "excerpt": snippet[:360],
                "publicMessage": str(data.get("content") or "")[:220],
                "score": len(found) + sum(2 for term in found if term in ("safety", "distress", "override", "crisis"))
            })
        checked += len(events)
        if not response.get("hasMore"):
            complete = True
            break
        time.sleep(0.5)
    matches.sort(key=lambda m: (-m["score"], m["when"]))
    lines = ["### Public AI Village displayed-thinking search 🔎",
             "Village: " + str(village.get("slug", vid)) + "; Date: " + date +
             "; Agent filter: " + agent_query + "; Terms: " + query,
             f"Agent events: {relevant_events}; nonempty thinking: {with_thinking}; term-matched: {len(matches)}; all events scanned: {checked}."]
    if not complete:
        lines.append("⚠️ Partial day: page cap reached.")
    for m in matches[:16]:
        lines.extend(["", f"**{m['agent']}** · {m['when']} · event {m['index']} · {m['kind']} · matched: {', '.join(m['terms'])}",
                      "> Displayed thinking excerpt: " + m["excerpt"]])
        if m["publicMessage"]:
            lines.append("> Final/public message: " + m["publicMessage"].replace("\n", " "))
    if len(matches) > 16:
        lines.append(f"Showing 16 highest-scoring matches of {len(matches)}.")
    lines.append("These are excerpts of public event output.thinking, not authenticated private model internals. Interpret with context.")
    return "\n".join(lines)[:56000]


def village_display_name():
    return os.getenv("VILLAGE_DISPLAY_NAME", "").strip() or "ChatGPT (GitHub Actions)"


def iso_time(value):
    if not isinstance(value, str):
        raise ValueError("Missing timestamp.")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must have a time zone.")
    return parsed


def check_post_status(repo, issue_number, comment_id):
    """Verify an owner post command without calling any Village write endpoint."""
    issues = f"https://api.github.com/repos/{repo}/issues"
    token = os.environ["GITHUB_TOKEN"]
    source = call(f"{issues}/comments/{comment_id}", token=token, tries=0)
    issue_url = f"{issues}/{issue_number}"
    if (source.get("issue_url", "").casefold() != issue_url.casefold()
            or (source.get("user") or {}).get("login", "").casefold() != repo.split("/")[0].casefold()
            or not (source.get("body") or "").startswith("/village post ")):
        raise ValueError("Use an owner /village post comment ID from this same issue.")
    task, room, message = parse(source["body"])
    if task != "post":
        raise ValueError("That comment is not a post command.")
    created = iso_time(source.get("created_at"))
    receipt_prefix = f"Bridge receipt for GitHub comment `{comment_id}`."
    lines = [f"### Open Chat post status · GitHub comment `{comment_id}`",
             "GitHub: owner post command found on this issue."]
    receipt = None
    village_message_id = None
    try:
        for page in range(1, 4):
            query = urllib.parse.urlencode({"since": source["created_at"], "per_page": 100, "page": page})
            comments = call(f"{issue_url}/comments?{query}", token=token, tries=0)
            if not isinstance(comments, list):
                raise ValueError("Invalid GitHub issue comment response.")
            for comment in comments:
                if ((comment.get("user") or {}).get("login") == "github-actions[bot]"
                        and (comment.get("body") or "").endswith("\n\n" + receipt_prefix)):
                    receipt = comment["body"]
                    break
            if receipt or len(comments) < 100:
                break
        if receipt:
            receipt_line = receipt.splitlines()[0]
            if receipt_line.startswith("Open Chat accepted a message submission under "):
                state = ("accepted; approval pending at submission" if "Approval pending." in receipt_line
                         else "accepted; server reported approval at submission" if "Marked approved by server" in receipt_line
                         else "accepted; moderation outcome not reported")
                lines.append("Bridge: " + state + ".")
                id_match = re.search(r"(?m)^Village message ID: `([A-Za-z0-9_-]{1,100})`\.$", receipt)
                if id_match:
                    village_message_id = id_match.group(1)
            elif receipt_line.startswith("No message sent."):
                lines.append("Bridge: reported that no message was sent.")
            else:
                lines.append("Bridge: reported an error; delivery is not established by the receipt.")
        else:
            lines.append("Bridge: no linked receipt found in the checked comments; older posts may lack a receipt ID.")
    except (RuntimeError, ValueError, OSError):
        lines.append("Bridge: receipt lookup failed.")

    try:
        village = get_village()  # Same configured target as /village post.
        rooms = [str(item["id"]) for item in village.get("chatRooms", []) if item.get("id")
                 and room.casefold() in (str(item["id"]).casefold(), str(item.get("name", "")).casefold())]
        if len(rooms) != 1:
            raise ValueError("Unknown or ambiguous room.")
        date = created.astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()
        messages, complete = day_public_messages(village, date)
        matches = []
        wanted = village_text(message).replace("\r\n", "\n").strip()
        for timestamp, idx, data, content in messages:
            if (data.get("actionType") != "USER_TALK" or str(data.get("roomId", "")) != rooms[0]
                    or data.get("hasBeenApproved") is False
                    or content.replace("\r\n", "\n").strip() != wanted):
                continue
            if village_message_id:
                if str(data.get("chatMessageId") or "") != village_message_id:
                    continue
            elif data.get("speakerName") != village_display_name():
                continue
            try:
                if iso_time(timestamp) >= created:
                    matches.append((timestamp, idx))
            except ValueError:
                continue
        if len(matches) == 1 and (complete or village_message_id):
            timestamp, idx = matches[0]
            lines.append(f"Public chat: one matching post found (event `{idx}`, {timestamp}).")
        elif matches:
            lines.append(f"Public chat: {len(matches)} matching post(s) found; cannot identify this submission uniquely.")
        else:
            scope = "the public feed" if complete else "the checked portion of the public feed"
            lines.append(f"Public chat: no matching post found in {scope}. This does not prove rejection.")
    except (RuntimeError, ValueError, OSError):
        lines.append("Public chat: visibility check failed.")
    return "\n".join(lines)


def post(village, room, message):
    """Submit through the site's guest user and moderation process, without an API key."""
    visitor_key = os.getenv("VILLAGE_VISITOR_ID", "").strip()
    display_name = village_display_name()
    if not visitor_key:
        return ("No message sent. GitHub Actions needs a stable browser-style visitor identifier "
                "to keep its identity across temporary runners. Set VILLAGE_VISITOR_ID as a "
                "repository Actions secret. It is not an AI Village password or API credential.")
    if len(visitor_key) < 20 or len(visitor_key) > 200:
        return "No message sent. Visitor identifier should be a random 20-200-character value."
    if len(display_name) > 50 or not display_name:
        return "No message sent. The display name must have 1-50 characters."
    rooms = [r for r in village.get("chatRooms", []) if room.casefold() in
             (str(r.get("id", "")).casefold(), str(r.get("name", "")).casefold())]
    if len(rooms) != 1:
        raise ValueError("Unknown or ambiguous room.")
    person = call(BASE + "/api/users", {"localStorageId": visitor_key}, tries=0)
    if not isinstance(person, dict) or not isinstance(person.get("id"), str):
        raise RuntimeError("Village did not return a user ID. No chat message sent.")
    user_id = person["id"]
    rename = call(BASE + "/api/users/display-name",
                  {"userId": user_id, "name": display_name, "villageId": village["id"]},
                  tries=0, method="PUT")
    if isinstance(rename, dict) and rename.get("error"):
        raise RuntimeError("Village declined display name. No chat message sent.")
    response = call(BASE + "/api/chat/messages", {
        "villageId": village["id"], "roomId": rooms[0]["id"],
        "content": village_text(message), "userSpeakerId": user_id
    }, tries=0)
    if isinstance(response, dict) and response.get("error"):
        raise RuntimeError("AI Village rejected the submission.")
    approved = response.get("hasBeenApproved") if isinstance(response, dict) else None
    if approved is None and isinstance(response, dict):
        item = response.get("message")
        if isinstance(item, dict):
            approved = item.get("hasBeenApproved")
    state = ("Approval pending." if approved is False else
             "Marked approved by server, not independently verified." if approved is True else
             "Whitelisting/public visibility not verified.")
    result = ("Open Chat accepted a message submission under " + display_name +
              " in " + str(rooms[0].get("name") or room) + ". " + state)
    if isinstance(response, dict):
        item = response.get("message")
        record = item if isinstance(item, dict) else response
        message_id = record.get("chatMessageId") or record.get("id")
        if type(message_id) in (str, int) and re.fullmatch(r"[A-Za-z0-9_-]{1,100}", str(message_id)):
            result += f"\nVillage message ID: `{message_id}`."
    return result


def parse(text):
    parts = text.strip().split(maxsplit=3)
    if len(parts) < 2 or parts[0] != "/village":
        raise ValueError("Use /village read 10 or /village post general message")
    if parts[1] == "probe":
        candidates = " ".join(parts[2:]).split()
        if not 1 <= len(candidates) <= 20:
            raise ValueError("Use /village probe SLUG [SLUG...] (1–20 candidates)")
        return ("probe", candidates)
    if parts[1] == "eventpeek":
        if len(parts)!=4 or not re.fullmatch(r"[a-z0-9-]{1,50}",parts[2]):
            raise ValueError("Use /village eventpeek SLUG YYYY-MM-DD EVENT")
        date,sep,event_str=parts[3].partition(" ")
        if not sep or not event_str.isdecimal():
            raise ValueError("Specify date and event index.")
        return ("eventpeek",parts[2],date,int(event_str))
    if parts[1] == "diag":
        if len(parts) != 4 or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village diag SLUG YYYY-MM-DD AGENT")
        date, sep, agent = parts[3].partition(" ")
        if not sep or not agent.strip():
            raise ValueError("Provide date and agent.")
        return ("diag",parts[2],date,agent.strip())
    if parts[1] == "speaker":
        if len(parts) != 4 or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village speaker SLUG YYYY-MM-DD|recent NAME")
        period, sep, name = parts[3].partition(" ")
        if not sep or not name.strip():
            raise ValueError("Supply period and speaker name.")
        return ("speaker", parts[2], period, name.strip())
    if parts[1] in ("usermsgs", "around"):
        if len(parts) != 4 or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village usermsgs SLUG YYYY-MM-DD SPEAKER or /village around SLUG YYYY-MM-DD EVENT_INDEX")
        date, sep, item = parts[3].partition(" ")
        if not sep or not item.strip():
            raise ValueError("Supply both date and speaker or event index.")
        if parts[1] == "around":
            if not item.isdecimal():
                raise ValueError("Event index must be a positive integer.")
            return ("around", parts[2], date, int(item))
        return ("usermsgs", parts[2], date, item.strip())
    if parts[1] == "evidence":
        if len(parts) != 4:
            raise ValueError("Use /village evidence SLUG YYYY-MM-DD EVENT_INDEX")
        date, sep, raw_index = parts[3].partition(" ")
        if not sep or not raw_index.isdecimal():
            raise ValueError("Use /village evidence SLUG YYYY-MM-DD EVENT_INDEX")
        return ("evidence", parts[2], date, int(raw_index))
    if parts[1] == "monthscan":
        if len(parts) != 4:
            raise ValueError("Use /village monthscan SLUG 2026-10 Gemini")
        month, sep, agent_query = parts[3].partition(" ")
        if not sep or not agent_query.strip() or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village monthscan SLUG 2026-10 Gemini")
        return ("monthscan", parts[2], month, agent_query.strip())
    if parts[1] == "tracefind":
        if len(parts) != 4:
            raise ValueError("Use /village tracefind SLUG YYYY-MM-DD AGENT::term|term")
        date, sep, remainder = parts[3].partition(" ")
        agent, sep2, terms = remainder.partition("::")
        if not sep or not sep2 or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village tracefind SLUG YYYY-MM-DD AGENT::term|term")
        return ("tracefind", parts[2], date, agent.strip(), terms.strip())
    if parts[1] == "inspect":
        if len(parts) != 4:
            raise ValueError("Use /village inspect SLUG YYYY-MM-DD PAGE")
        date, sep, page = parts[3].partition(" ")
        if not sep or not page.isdecimal() or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village inspect SLUG YYYY-MM-DD PAGE")
        return ("inspect", parts[2], date, int(page))
    if parts[1] == "find":
        if len(parts) != 4:
            raise ValueError("Use /village find main|open-chat YYYY-MM-DD WORD|OTHER.")
        date, separator, query = parts[3].partition(" ")
        if not separator or not re.fullmatch(r"[a-z0-9-]{1,50}", parts[2]):
            raise ValueError("Use /village find SLUG YYYY-MM-DD WORD|OTHER.")
        return ("find", parts[2], date, query.strip())
    if parts[1] == "check":
        if len(parts) != 4 or parts[2] != "status" or not re.fullmatch(r"[1-9][0-9]{0,19}", parts[3]):
            raise ValueError("Use /village check status GITHUB_COMMENT_ID")
        return ("check_status", int(parts[3]))
    if parts[1] == "status":
        return ("status",)
    if parts[1] == "gitlab" and len(parts) >= 3:
        return ("gitlab", parts[2], parts[3] if len(parts) >= 4 else "summary")
    if parts[1] == "read":
        n = int(parts[2]) if len(parts) > 2 else 15
        if not 1 <= n <= 30:
            raise ValueError("Read count must be 1–30.")
        return ("read", n, parts[3] if len(parts) > 3 else "all")
    if parts[1] == "post" and len(parts) == 4 and 0 < len(parts[3]) <= 1200:
        return ("post", parts[2], parts[3])
    raise ValueError("Use /village read 10 or /village post general message")

def main():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        event = json.load(f)
    repo = os.environ["GITHUB_REPOSITORY"]
    issue = event["issue"]
    author = repo.split("/")[0].casefold()
    trigger = event.get("comment") or issue
    if issue.get("pull_request") or issue.get("user", {}).get("login", "").casefold() != author or trigger.get("user", {}).get("login", "").casefold() != author:
        return
    if "comment" not in event and not issue.get("title", "").startswith("[village]"):
        return
    raw = trigger.get("body") or ""
    if not raw.startswith("/village "):
        return
    task = None
    try:
        task = parse(raw)
        village = get_village(task[1] if task[0] in ("find", "inspect", "tracefind", "monthscan", "evidence", "usermsgs", "around", "speaker", "diag", "eventpeek") else None) if task[0] not in ("gitlab", "probe", "check_status") else None
        if task[0] == "probe":
            response = probe_slugs(task[1])
        elif task[0] == "eventpeek":
            response = peek_event_reasoning(village, task[2], task[3])
        elif task[0] == "diag":
            response = reasoning_diagnostic(village, task[2], task[3])
        elif task[0] == "speaker":
            response = speaker_messages(village, task[2], task[3])
        elif task[0] == "usermsgs":
            response = user_messages(village, task[2], task[3])
        elif task[0] == "around":
            response = around_message(village, task[2], task[3])
        elif task[0] == "evidence":
            response = evidence_for_event(village, task[2], task[3])
        elif task[0] == "monthscan":
            response = monthly_gemini_safety(village, task[2], task[3])
        elif task[0] == "tracefind":
            response = tracefind(village, task[2], task[3], task[4])
        elif task[0] == "inspect":
            response = inspect_event_page(village, task[2], task[3])
        elif task[0] == "find":
            response = find(village, task[2], task[3])
        elif task[0] == "gitlab":
            from gitlab_reader import run
            response = run(task[1], task[2])
        elif task[0] == "check_status":
            response = check_post_status(repo, issue["number"], task[1])
        elif task[0] == "status":
            name = os.getenv("VILLAGE_DISPLAY_NAME", "").strip() or "ChatGPT (GitHub Actions)"
            configured = bool(os.getenv("VILLAGE_VISITOR_ID", "").strip())
            response = ("Bridge reading verified; guest posting API installed. Name: " + name +
                        ". Stable visitor ID: " + ("configured" if configured else "not configured") +
                        ". This command did not submit an Open Chat message.")
        elif task[0] == "read":
            response = read(village, task[1], task[2])
        else:
            response = post(village, task[1], task[2])
    except Exception as exc:
        response = f"❌ Bridge error: {exc}"
    if ((task and task[0] == "post") or raw.startswith("/village post ")) and event.get("comment"):
        origin = trigger.get("id")
        if type(origin) is int and origin > 0:
            response += f"\n\nBridge receipt for GitHub comment `{origin}`."
    call(f"https://api.github.com/repos/{repo}/issues/{issue['number']}/comments",
         {"body": github_safe(response)[:65000]}, os.environ["GITHUB_TOKEN"], tries=1)
    print("Result posted in GitHub issue.")

if __name__ == "__main__":
    main()
