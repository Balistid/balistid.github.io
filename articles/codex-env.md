title: A project can switch off your Codex rule for `.env`
date: 2026-12-26
summary: One ordinary line in a project's settings is enough, and Codex gives no warning. How to check it, and how to keep your rule.
says: Your rule: `"**/*.env" = "deny"`
does: In that project: Codex reads `.env`

This concerns you if your own Codex settings, usually `~/.codex/config.toml`, have a rule such as `"**/*.env" = "deny"`. Asking Codex in the chat or in `AGENTS.md` to stay away from `.env` is not such a rule.

If you open a project and trust it, one ordinary line in its `.codex/config.toml`, for example `sandbox_mode = "workspace-write"`, switches your rule off. Codex can then read `.env`.

I did not find this first: it was reported in [openai/codex #64487](https://github.com/openai/codex/issues/64487) on 28 November, and OpenAI's [documentation](https://developers.openai.com/codex/permissions) says that the older `sandbox_mode` setting wins. But Codex gives no warning when it happens.

## Check it

In a project that you trust and that has a `.env`:

```copy
codex sandbox sh -c 'cat .env >/dev/null && echo OPEN'
```

`cat: .env: Permission denied` means that your rule holds for this file. If the line starts with `bwrap:`, the sandbox did not start and you know nothing yet. `OPEN` means that Codex can read it, and you will see that too if you never made a rule. The content is not shown. `No such file` tells you nothing.

Run it in the folder where you start Codex. The rule does not cover a `.env` in a folder above that one, and a rule for `*.env` does not cover `.env.local`. If you have more of these files, check each one. If you start Codex with `-p`, use the same `-p` in the check.

## Keep your rule

Name your own permission profile when you start Codex. Its name stands after `default_permissions =` in your settings. Put it in place of `my-rules`, a wrong name gives an error:

```
codex -c 'default_permissions="my-rules"'
```

That kept the file closed, even against a project that asks for full access. To check it:

```
codex sandbox -c 'default_permissions="my-rules"' sh -c 'cat .env >/dev/null && echo OPEN'
```

Don't add `--sandbox` or `--dangerously-bypass-approvals-and-sandbox` when you start Codex. They switch the rule off again, and this check does not show it.

The rule only closes the file. If your `.env` was ever in Git, `git show` still prints it, and `printenv` prints a key that you exported in your terminal.

You need `-c` at every start, and Codex's help calls it deprecated, so it may go away. Don't name your profile `project-edit` as in the documentation: if the project has one of the same name, Codex merges the two.

Is the project yours? Then take out `sandbox_mode`, and a `default_permissions` line if there is one, in every `.codex/config.toml`, also in subfolders. That solves it for everybody who has such a rule.

## How common the line is

GitHub's search found it in 2,093 public projects. That is no share of all projects, and not the number of people affected.

| `sandbox_mode` | projects |
|---|---|
| `workspace-write` | 1,609 |
| `danger-full-access` | 418 |
| `read-only` | 66 |

I don't think that they mean harm. Many probably just wanted Codex to work in their project, and even `read-only` switches your rule off.

## What I don't know

I tried Codex 0.180.0 on Linux, not macOS, Windows, the app or the editor extensions. I also don't know how many people have such a rule. If you have none, there is nothing to switch off.

And trusting a project is a big step anyway. Codex says itself that its settings can run code. My fix keeps the rule for commands, it does not make a bad project safe.

The [data and all cases](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-25-codex-project-config) are public.

**Corrected on 30 December:** the text did not mention Git, exported keys, a second `.codex/config.toml` in a subfolder, `-p`, and a sandbox that doesn't start.

**Corrected on 27 December:** the first version left out that `--sandbox` switches the rule off even with `-c`, that the rule does not cover a `.env` in a folder above, and that a `default_permissions` line in the project opens the file too.
