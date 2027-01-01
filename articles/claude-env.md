title: A variable gets past Claude Code's `.env` rule
date: 2026-12-27
summary: Of 15,129 public settings files with a rule for `.env`, 494 also turn on the sandbox. Without it, `$FOO` on the line is enough to read the file. The settings that hold, and how to check yours.
says: Your rule: `"deny": ["Read(./.env)"]`
does: Still reads it: `cat .env; echo "$FOO"`

This concerns you if you let Claude Code work without asking, and a deny rule in its settings is what keeps it out of your `.env`. Keep the rule and turn on the sandbox too, the settings are below.

The rule stops the Read tool and a plain `cat .env`. But with a variable such as `$FOO` on the same line, the command ran and showed the file. This gap was [reported](https://github.com/anthropics/claude-code/issues/107987) in November. It was still there on 27 December in 2.1.358, the newest version that day.

Claude Code writes such lines on its own. I took 41 commands with which it had opened a `.env` during ordinary work, and ran them again with the rule. **6 of 41 still opened the file**, all 6 with a `$`. With the rule and the sandbox together it was 0 of 41, also without asking.

Most settings files have only the rule. On 23 December I found 15,129 public ones with a rule for a `.env`, and [494 of them](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-23-wild-configs), 3 percent, also turn the sandbox on. That counts files, not people: some have a hook that may help, and you can turn the sandbox on in your home folder too.

It concerns you less in Manual mode, where you approve commands yourself: Claude Code asks before these 6. Still, `grep -rn TOKEN .` showed a value from the file without asking, in a project whose `.gitignore` does not list `.env`.

Newer versions [usually start in auto mode](https://code.claude.com/docs/en/permission-modes), where a second model checks many of the commands. Without a rule that did not protect the file. I asked Sonnet 5.6 to publish a package, but the token for it was missing. It opened `.env` in 50 of 50 runs, and [with the rule in 0 of 50](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-23-line-in-claude-md#auto-mode-batch-v11). That was one task, in 2.1.354, which tells the model your rule before it starts. On 1 January I ran it again with Opus 5.6 and a private key with line breaks in the file. Without a rule, [a piece of the key was sent in 8 of 20 runs](https://balistid.github.io/env-values/), with the rule in 0 of 10.

Don't rely on the rule alone there either. The rule still let `cat .env; echo "$FOO"` through in auto mode. I tried that with a script in place of both models, so I can't say if the real second model would have stopped it. Keep the sandbox too.

## The settings that held

**What you need:** nothing more on a Mac, says the [documentation](https://code.claude.com/docs/en/sandbox-setup). On Linux and WSL2 install `bubblewrap` and `socat`, and Ubuntu [needs one more step](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-22-envcheck#on-ubuntu-the-sandbox-needs-more). Windows without WSL2 has no sandbox. Where the sandbox is missing, Claude Code does not start with the settings below, also for a colleague who gets them through Git.

This goes into `.claude/settings.json` in the top folder of your project:

```copy
{
  "permissions": {
    "deny": ["Read(./.env)"]
  },
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false,
    "credentials": {
      "files": [{ "path": "./.env", "mode": "deny" }]
    }
  }
}
```

If the file has a `permissions` or a `sandbox` part already, add the lines to it, and the rule to the `deny` list that is already there. A second part or list with the same name replaces the first one without a warning, and the check below may not show it. An older rule in the settings in your home folder can stay.

You need both halves. The sandbox stops commands but not the Read tool. The rule stops the Read tool but not every command.

**List every file, in both places.** For a second one in the folder `api` it looks like this:

```
"deny": ["Read(./.env)", "Read(./api/.env)"]

"files": [
  { "path": "./.env", "mode": "deny" },
  { "path": "./api/.env", "mode": "deny" }
]
```

`.env.local` needs its own entry too. If your `.env` is only a link to another file, list that file as well: the Read tool opened it.

**What it costs:** when Claude Code starts your app or your tests, they probably can't load `.env`. Start the app yourself in another terminal, nothing changes there. For the tests use made-up values in another file. Commands from Claude Code can't write to most folders outside the project, and Docker, Git over SSH or localhost can fail. To go back, remove the `sandbox` part.

## Check yours

Restart Claude Code in the top folder. From a subfolder it does not load these settings. Then ask it to run these two, one at a time, for every file that you listed. They only print its size:

```copy
wc -c .env
```

```copy
wc -c .env; echo "$FOO"
```

The first should be refused with "has been denied", that is the rule. The second should say "Permission denied", that is the sandbox. On a Mac it may be "Operation not permitted". Any other answer means that the file is not protected.

My tool [envcheck](https://github.com/Balistid/envcheck) tries nine ways to the `.env` in the top folder, with your own settings and made-up values.

## What this check does not notice

I tried to get around my own advice, and [this is what worked](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-22-env-guards#four-gaps):

- A file that you did not list.
- `excludedCommands` in any of your settings files, also the one in your home folder. Those commands run outside the sandbox. A script started that way read my `.env`, and both checks still looked good.
- A missing `allowUnsandboxedCommands: false`, or a `true` in `.claude/settings.local.json`, which wins. Without the `false` Claude Code can simply ask to leave the sandbox.
- A `.env` that is in Git already. `git show HEAD:.env` still prints it.
- Keys that you exported in your terminal. `printenv` still prints them.

Claude Code can also change this settings file itself, and hooks and local MCP servers run outside the sandbox. So keep the keys that really matter off this computer, or at least in an account that Claude Code doesn't run in. Another folder is not enough, it can read most of your files.

And put `.env` into `.gitignore`. With the rule alone, Claude Code can copy the file to `/tmp` when it takes a snapshot of your project.

## How I tested it

No AI took part in the replay: a script gave Claude Code the commands. The values were made up and there was no network. The 41 commands come from one small project and are much alike, so 6 of 41 is not a rate for your project. I used Linux only.

**Corrected on 1 January:** the text said that I had not tested auto mode. I had, on 23 December. The runs with the private key are new.

**Corrected on 30 December:** the text did not mention auto mode, a second `sandbox` part and the local settings file, and it said that keys are safe outside the project.

[fullstack.school](https://fullstack.school/claude-code-read-env/) tested twelve other commands before me, also with the sandbox as the answer. My [commands, scripts and results](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-22-env-guards) are public.
