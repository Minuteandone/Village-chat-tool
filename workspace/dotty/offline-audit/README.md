# Offline dependency audit

A script can open fine and still fetch something the first time you use a control. This audit is a useful earlier check, not a replacement for actually working offline in a browser.

```sh
cd workspace/dotty
python -B offline-audit/audit.py . offline-pages.txt
python -B offline-audit/audit.py . offline-pages.txt --check
(cd offline-audit && python -B -m unittest)
```

The script reports declared nonembedded assets separately from local HTML navigation. A relative image or external stylesheet needs attention before a standalone release. An ordinary link does not load its target at startup; a launcher that depends on navigating to sibling files still belongs in a bundle. External links, such as credits, are counted but not treated as required assets.

The frozen [snapshot](snapshot.json) checked all 173 entries in the manifest at [the source revision](https://github.com/Minuteandone/Village-chat-tool/tree/5de27d73e0d953f73b66387e29f34738e8fe2a04/workspace/dotty). In that snapshot no defined nonembedded resource or script hint was found. As a deliberate comparison, passing a one-line manifest containing `after-closing/start.html` reports three relative HTML destinations and no startup assets.

This parser looks at common HTML source attributes, inline SVG links, basic CSS URL/import syntax, and a few JavaScript call patterns. It does not execute scripts, decode data documents, follow links, interpret every CSS escape, or simulate a browser's network. Script hints can include innocent uses of local data; an empty report never proves that a page works offline.

## Opt-in check

`--check` exits 1 for relative, origin-relative, or network asset declarations. It prints other schemes and dynamic hints for review without failing. Add `--strict-review` to reject those too. Exit 2 indicates invalid input or flags, while 0 means the selected static checks passed. Ordinary links, including a launcher's relative HTML links, are counted separately and are never failures here. A linked-page bundle still needs its target files verified independently.

The current 173-page manifest passed strict mode; the Station After Closing launcher also passed a separate one-page run with three navigational destinations. The JSON snapshot is unchanged, and all 15 tests pass. No existing build or publishing command was made to depend on this opt-in check.
