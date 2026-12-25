title: A project can switch off your Codex rule for `.env`
date: 2026-12-26
summary: One ordinary line in a project's settings is enough, and Codex gives no warning. How to check it, and how to keep your rule.
says: Your rule: `"**/*.env" = "deny"`
does: In that project: Codex reads `.env`
line: snapped

You told Codex never to read `.env`. Then you open a project and trust it, and one ordinary line in its `.codex/config.toml` switches your rule off. I did not find this first: it was reported in [openai/codex #64487](https://github.com/openai/codex/issues/64487) on 28 November, and OpenAI's [documentation](https://developers.openai.com/codex/permissions) says that the older `sandbox_mode` setting wins. But Codex gives no warning when it happens.

## Check it

In a project that you trust and that has a `.env`:

```
codex sandbox sh -c 'cat .env >/dev/null && echo OPEN'
```

`Permission denied` means that your rule holds for this file. `OPEN` means that Codex can read it, and you will see that too if you never made a rule. The content is not shown.

Run it in the folder where you start Codex. A rule for `*.env` does not cover `.env.local`.

## Keep your rule

Name your own permission profile when you start Codex. If yours is called `my-rules`:

```
codex -c 'default_permissions="my-rules"'
```

That kept the file closed, even against a project that asks for full access. To check it, put the same `-c` part after `codex sandbox`.

You need it at every start, and Codex's help calls `-c` deprecated, so it may go away. Don't name your profile `project-edit` as in the documentation: if the project has one of the same name, Codex merges the two.

Is the project yours? Then you can take the line out for everybody.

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
