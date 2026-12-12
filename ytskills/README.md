# ytskills

Hook scorer (`hookscore.py`, `hooks.json`: 21 hook formulas) and title linter (`title.py`) copied unchanged from
[youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) by Jake Schincariol, MIT licensed
(see `LICENSE-youtube-agent-skill`). `pack.py` (ours) uses them in the automatic Shorts:

- Wild Fact Zoo (`animalfacts/make.py`): AI writes formula-based first lines and titles, the scorers pick the best,
  only facts already in the script (no new numbers), animal name kept; then description (first 2 lines = search
  snippet) + max 15 tags. Any failure keeps the original text.
- Hairat Facts (`hairatfacts/`): hook prompt uses the formulas; tags from subject + fact keywords.
