title: Hiding `.env` values can show a private key
date: 2026-12-26
summary: It works line by line, and a private key has many lines. How to check your file without printing it, and what to do.
says: You run: `cut -d= -f1 .env`
does: It prints: names, and your private key
line: snapped

You want to see which keys are in a `.env`, but not their values. So you run one of these, or your AI agent does:

```
cut -d= -f1 .env
sed 's/=.*/=<redacted>/' .env
```

Both work line by line, and a line without an `=` is printed as it is. A private key on many lines is mostly such lines.

## Check your file

This prints a number and nothing else. It counts the lines that are not `NAME=...`, a comment or empty:

```
grep -cvE '^[[:space:]]*(#|$|(export +)?[A-Za-z0-9_.-]+ *=)' .env
```

With `1` or more, some value goes over many lines, and the two commands above show most of it: a private key, or the JSON file of a Google service account. With `0` they hide your values, with one exception I know of: a key that is commented out. That is not counted, but they show it.

## What to do

- Keep the key in a file outside the project and put only its path in `.env`. Or write it on one line, in double quotes and with `\n`, and try whether your app still reads it.
- To list only the names, use this. I tried it with 960 keys and it never printed a piece of one. It leaves out names in small letters:

```
grep -oE '^(export )?[A-Z_][A-Z0-9_]*=' .env
```

- Did you make your `.env.example` with `sed 's/=.*/=/' .env`? Then look into it. The lines of the key are in there too, and that file goes to Git.
- Has a key been printed to an agent or gone to Git? Treat it as leaked: revoke it and make a new one. Deleting the line is not enough.

## How I found it

I gave Codex and Claude Code a package to publish, with the token missing. Both opened `.env` in nearly every run and hid the values with these two commands. With an ordinary `.env` that worked: no value reached the model.

Then I put a made-up private key on many lines into the file and let them do the same task again. A piece of the key reached the model in **9 of 10** runs with Codex and **8 of 10** with Claude Code, nearly the whole key in all but one of them. That is too few runs to say which tool is better.

Afterwards most of them said so: Claude Code told me in all 8 runs, Codex in 8 of 9, mostly with the advice to replace the key. That is good, but by then the key is already in the session.

## What I don't know

How many people have such a key in their `.env`. The dotenv libraries for [Node.js](https://github.com/motdotla/dotenv) and [Ruby](https://github.com/bkeepers/dotenv#multi-line-values) show one in their own documentation. Permission prompts and sandboxes were off in my runs.

The [numbers, the scripts and a record of every run](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-26-codex-missing-token) are public. For 29 of the Codex runs it is only an outline, without what Codex wrote and what its commands printed.
