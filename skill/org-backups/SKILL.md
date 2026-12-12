---
name: org-backups
description: Save Point, scheduled metadata backups of Salesforce orgs on this computer. Use when the user wants to set up org backups, add or remove an org from the backups, back up an org now (for example before a sandbox refresh), check backup status, health or run history, find out why a backup failed, or restore metadata (a component or a whole snapshot) from a backup.
---

# Save Point: org metadata backups

Save Point saves each Salesforce org's metadata into its own local Git history on this computer, on a schedule, with a copy of that history in the consultant's own Google Drive. You set it up and run it by calling the kit's scripts. Every step that must be right is a script, so call the script rather than doing the step by hand.

## Find the kit

When this skill folder is a link into the kit (installed with `install-skill.sh`), the kit is two folders above this skill's real path:

```bash
KIT="$(cd "$(dirname "$(readlink -f "<path of this SKILL.md>")")/../.." && pwd)"
```

When this skill came from the Save Point plugin (its path is under `~/.claude/plugins/`), the kit is `~/Save Point` instead. If that folder doesn't exist, ask, then clone it: `git clone https://github.com/bbold-bb/save-point.git "$HOME/Save Point"`. Never run scripts from the plugin's own folder: the schedule runs the kit's scripts, and the plugin's folder moves when the plugin updates.

Scripts are in `$KIT/bin/`. Every script prints its usage at the top of the file; read it when unsure.

## Rules

- **Read-only on every org.** Never deploy, never run `sf project deploy`, never run DML, Apex, or anything that changes an org, even when asked. A restore ends with files on the computer and the exact deploy command for the consultant to run themselves.
- **No passwords.** Never type, ask for, or handle a password, token, or verification code. Logins are `sf org login web`, finished by the consultant in the browser. Don't run `sf org list --json` or `sf org display --verbose` yourself: they show far more about each login than you need, and some Salesforce CLI versions have shown access tokens there. Use `list-orgs.sh`, which shows only alias, username, instance, kind and connection status.
- **Drive copies go only to a folder in the consultant's own My Drive.** `set-drive.sh` enforces it. Never suggest a shared drive or another place. A project whose contract keeps metadata off Google Drive gets `--no-drive`.
- **No Git remote** on any backup repo, and never push one anywhere.
- **Summaries before files.** Start from the scripts' output, commit messages, and `git show --stat`. Open whole metadata files only when the question needs them. Records are never in the backup.
- **Ask before installing anything** and before changing the schedule.
- **Talk to the person in front of you.** Setup and every later question are one-on-one. Say "you" and "your" ("your backups", "you'll sign in"), "I" for yourself, and plain words. This skill calls them "the consultant"; never say that to them.
- Each backup repo holds an `AGENTS.md` written by sfdx-hardis. Parts of it describe Hardis's hosted CI setup (one branch per org, pipelines, Grafana), which Save Point doesn't use. Its notes on reading the manifests and the history are right; where it disagrees with this skill, follow this skill.

## First launch or day to day?

Run `"$KIT/bin/doctor.sh"`. If it says no backup folder is set, run the setup wizard from the opening. Otherwise do what was asked.

**Picking up an unfinished setup.** A consultant can stop the wizard at any step and come back later. When there is a backup folder but setup isn't finished, say which steps are done and offer to continue from the first one that isn't. Work it out from `doctor.sh` and the backup folder:

| Not done yet | How it shows |
|---|---|
| 1. Dependencies | `doctor.sh` fails an item under Dependencies |
| 2. Drive folder | `doctor.sh` warns "no Drive folder set" and the consultant never chose `set-drive.sh off` |
| 3. Orgs | `orgs.csv` has no org rows |
| 4. Standard objects | The files can't show it. While picking up a setup, show each project's `objects.txt` and ask if it's right |
| 5. Schedule | `doctor.sh` fails Schedule: not installed or not loaded, or Full Disk Access missing |
| 6. First backup | `doctor.sh` warns "never backed up" for an org |

Every step's script is safe to run again, so when unsure, rerun the step's check.

## Setup wizard

An opening, then six steps, in order. Each step calls a script and checks the result before moving on. When a step fails, stop, explain it in plain words, and say what to do. Don't skip ahead. Full detail for each step is in `references/setup.md`; read it before starting.

0. **Opening.** Before running anything, orient the consultant: what Save Point does, what stays where, the six steps, the questions they'll answer, what they'll do themselves, and about how long it takes. Use the opening in `references/setup.md`. Then ask if they're ready to start, and wait for their yes.
1. **Dependencies.** `setup.sh --check --json`. For each item not ok, say what it is and ask before `setup.sh --install <item>`. Homebrew and the Xcode Command Line Tools need the consultant (a password or a dialog); Google Drive for desktop is a download. Check again until every item is ok.
2. **Folders.** Ask where the backup folder goes (default `~/Org Backups`), then `init.sh "<folder>"`. Ask for the Drive folder (default `~/Library/CloudStorage/GoogleDrive-<their account>/My Drive/Org Backups`), then `set-drive.sh "<folder>"`. If it's refused, explain why.
3. **Orgs.** `list-orgs.sh`. Show the logins and ask which orgs to back up and which project each belongs to. For an org not logged in, or expired, run `sf org login web --alias <alias>` (add `--instance-url <url>` for Government Cloud or a custom login domain) and let the consultant sign in. Ask whether each project's metadata may go to Google Drive. Then `add-org.sh "<project>" "<org>" "<alias>"`, with `--no-drive` where the answer was no.
4. **Standard objects.** For each new project, show `<Project>/objects.txt` and ask which standard objects the project uses. Edit the file to match.
5. **Schedule.** Ask for the times (default 03:00 and 18:00). `schedule.sh install --times HH:MM,HH:MM`. Walk the consultant through Full Disk Access for `/bin/bash` (steps in `references/setup.md`).
6. **First backup.** Start it as a scheduled run would: `launchctl kickstart "gui/$(id -u)/io.github.bbold-bb.save-point"`. It takes a few minutes per org. When it finishes, `schedule.sh show` (Full Disk Access ok?) and `backup-orgs.sh --status` (each org ok?). Then `doctor.sh`. Explain anything not ok. A `Sites` warning means an org's Aura sites' pages weren't sent; ask whether anyone builds those sites (`references/setup.md`, step 6). A run that writes to Drive (drive `written` or `up to date` in `run-history.csv`) shows the schedule can reach the protected folders; drive `blocked` means Full Disk Access is still missing.

## Day to day

| The consultant asks | Do |
|---|---|
| Is everything working? | `doctor.sh`, then explain each warn or fail with its fix |
| Back up now, or before a refresh | `backup-orgs.sh "<project>" "<org>"` (or a project, or nothing for all). Run it in the background; it can take several minutes |
| Status or history | `backup-orgs.sh --status`; `run-history.csv` in the backup folder; `git log` in the org's folder |
| What changed in an org | `git -C "<org folder>" log --format='%h %cd %s' --date=format:'%Y-%m-%d %H:%M'` then `git show --stat <snapshot>`; each snapshot's message lists the changed components |
| Add an org | Step 3 above for one org, then step 4 if the project is new |
| Remove an org | `remove-org.sh "<project>" "<org>"`. Its history stays; say so |
| Turn Drive off for a project | Set `drive=off` in `<Project>/project.conf`. Copies already in Drive stay until removed: ask the consultant before deleting `<Drive folder>/<Project>/` and `<Drive folder>/_setup/<Project> objects.txt`, then have them confirm in Drive. The next run takes the project out of `_setup/orgs.csv` |
| Change the times | `schedule.sh install --times HH:MM,HH:MM` |
| Why did a backup fail? | `references/troubleshooting.md`, the day's log in `logs/`, and `doctor.sh` |
| Restore | `references/restore.md` |
| What's in the backup? | `references/what-is-backed-up.md` |
| Update Save Point | `git -C "$KIT" pull`. The schedule uses the kit's script, so the next run uses the update |

The backup folder is in `~/.config/org-backups/backup-dir`. Every script also takes `--dir "<folder>"`.
