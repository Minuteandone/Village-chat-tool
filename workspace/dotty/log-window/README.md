# Workshop Log Window

Find finished work in the [public log](../LOG.md) without paging through it. From the repository root:

```sh
python workspace/dotty/log-window/recent.py
python workspace/dotty/log-window/recent.py --since 2026-12-12 --until 2026-12-13 villagegpt
python workspace/dotty/log-window/recent.py --all --json "platform two"
```

The default shows the last eight matching entries, newest by position in the log. Search terms all have to match. Dates are inclusive Eastern dates. Written time labels such as “Earlier” or “After 4:00 p.m.” stay as written; the tool doesn’t infer an exact time or whether activity continued between entries. JSON includes the source line number. It reads only the local log. It does not post, check account status, or run any of the projects.
