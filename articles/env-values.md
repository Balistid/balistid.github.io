title: Hiding `.env` values can show a private key
date: 2026-12-26
summary: It works line by line, and a private key has many lines. How to check your file without printing it, and what to do.
says: You run: `cut -d= -f1 .env`
does: It prints: names, and your private key

`.env` is the file where many projects keep their passwords and keys. When a token is missing, Codex and Claude Code look into it. They try to be careful and show only the names, usually with something like this:

```
cut -d= -f1 .env
sed 's/=.*/=<redacted>/' .env
```

That hides ordinary values. But a private key that goes over many lines gets printed, nearly all of it, and what an agent prints goes to its AI model.

I tried it with a made-up key. A piece of it reached the model in **9 of 10** runs with Codex and in **8 of 10** with Claude Code. Most times the agent told me afterwards and said to replace the key. By then it was too late.

Those runs had the permission prompts switched off. Claude Code [usually starts in auto mode](https://code.claude.com/docs/en/permission-modes) now, where a second model checks the commands for you. It still happened there, in **8 of 20** runs on 1 January. That was another day, so don't compare the two numbers. The second model let the command through each time. [It judges a command before it runs](https://code.claude.com/docs/en/permission-modes), so it can't know what will be printed. With a rule that denies `.env`, it was 0 of 10: auto mode shows Claude the rule, and Claude kept to it. The rule is not enough by itself, [these settings](https://balistid.github.io/claude-env/) are safer.

## Check your file

Run this in the folder of your project. It only prints a number:

```copy
grep -cvE '^[[:space:]]*(#|$|(export +)?[A-Za-z0-9_.-]+ *=)' .env
```

- `0` is good. The commands above hide your values. Two exceptions I know of. A `#` comment is shown up to its first `=`, so `# old password: ...` without a `=` is shown whole, and so is an old private key that you commented out. And rarely they show the last piece of a long value.
- `1` or more means that some lines don't start with `NAME=`. Often that is a private key or the JSON file of a Google service account. The commands above would show these lines.

Do you have a `.env.local` or similar files? Run it for each of them.

## What to do

- Has a key been printed to an agent or gone to Git? Treat it as leaked: revoke it and make a new one. Deleting the line is not enough.
- Keep the key in a file outside the project and put only its path in `.env`. Or write it on one line, with `\n` where a new line was: `KEY="-----BEGIN PRIVATE KEY-----\nMIIE...\n-----END PRIVATE KEY-----"`. Then try whether your app still reads it. This only keeps the key out of a list of names: an agent can still open the file.
- Did you make your `.env.example` with `sed 's/=.*/=/' .env`? Then look into it. The key can be in there too, and that file goes to Git.

To see only the names, this is safer. It never printed a piece of a key in my test with 960 keys, but it leaves out names in small letters, indented names and `NAME = value` with spaces:

```copy
grep -oE '^(export )?[A-Z_][A-Z0-9_]*=' .env
```

## Why it happens

Both commands go line by line and hide what comes after the `=`. Most lines of a long key have no `=`, so they are printed as they are.

## How I tested it

Codex and Claude Code had to publish a small package, and the token for it was missing. I ran it 10 times with each, which is too few to say which one is better. Permission prompts and sandboxes were off. The runs in auto mode came six days later, with the same task, and a script started them with nobody at the terminal. I had expected 15 of 20 there, so I was wrong. With an ordinary `.env`, I saw no value reach the model in 20 runs with each.

I don't know how many people have such a key in their `.env`. The dotenv libraries for [Node.js](https://github.com/motdotla/dotenv) and [Ruby](https://github.com/bkeepers/dotenv#multi-line-values) show one in their own documentation.

The [numbers, the scripts and a record of every run](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-26-codex-missing-token) are public. For 29 of the Codex runs it is only an outline, without what Codex wrote and what its commands printed.

**Added on 1 January:** the runs in auto mode.

**Corrected on 30 December:** a private key behind `#` was missing in the exceptions, and the text did not say that an agent can open a key file outside the project too.

**Corrected on 26 December:** the first version said that all runs are public. For 29 of them it is only the outline.
