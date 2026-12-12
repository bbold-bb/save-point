---
description: Set up Save Point org backups on this computer, or pick up a setup left unfinished: gets the kit, installs what's missing, picks orgs, schedules the backups and runs the first one
---

Set up Save Point org backups by following the `org-backups` skill from this plugin (`${CLAUDE_PLUGIN_ROOT}/skill/org-backups/SKILL.md`), with these differences, since it was started from the plugin:

- The kit is `~/Save Point`. If that folder doesn't exist, ask, then clone it there: `git clone https://github.com/bbold-bb/save-point.git "$HOME/Save Point"`. Run every script from that folder, never from the plugin's own folder: the schedule runs the kit's scripts, and the plugin's folder moves when the plugin updates.
- Don't run `bin/install-skill.sh`. The plugin already gives Claude Code the skill, and a second copy would show up twice.

$ARGUMENTS
