title: `actions/checkout` fails with Git 3.0's new default
date: 2026-12-26
summary: With SHA-256 as the default, actions/checkout v4, v6 and v7 cannot fetch an ordinary repository, and neither can docker build. One line shows today if your workflow is hit.
says: You use: `actions/checkout@v7`
does: Git 3.0 default: `fatal: couldn't find remote ref`

If your GitHub workflow uses `actions/checkout`, this concerns you. Nothing is broken today, so there is no hurry. One line below shows if your checkout will fail. If it does, the repair is one line too, and it can go in right away: it only names the hash that git uses today anyway. Docker builds from a git address and pre-commit need something else. Git 3.0 is planned for April 2027, [says LWN](https://lwn.net/Articles/1094575/), and it changes a default.

I switched that default on and ran `actions/checkout` on GitHub. v4.4.0, v6.1.0 and v7.0.1 all tried three times and then failed on an ordinary repository:

```
fatal: couldn't find remote ref 19a925c…
```

That commit exists. The message does not say what is really wrong: Git names every commit with a hash, and the new default is a newer kind, SHA-256. An ordinary repository on GitHub uses the old one, SHA-1, and the two cannot mix. A SHA-1 name has 40 characters, a SHA-256 name has 64. With `fetch-depth: 0` you may see `mismatched algorithms: client sha256; server sha1` instead.

[Git's own page](https://github.com/git/git/blob/master/Documentation/BreakingChanges.adoc) gives no date for Git 3.0 and says that popular tools must be ready first. Your old repositories keep working, Git has no plan to drop SHA-1, and `git clone` is fine because it asks the server first. What breaks is a tool that runs `git init` and then `git fetch`.

Pinning `ubuntu-24.04` does not protect you. GitHub's image [takes git from the git-core PPA](https://github.com/actions/runner-images/blob/main/images/ubuntu/scripts/build/install-git.sh), which is newer than Ubuntu's own.

## Test your workflow today
Make a branch that you will not merge, and check that the workflow runs on it and does not deploy. Put this above `jobs:`, not indented. If there is an `env:` already, add only the second line to it:

```copy
env:
  GIT_DEFAULT_HASH: sha256
```

If a step fails now, expect the same from Git 3.0, unless you already set `init.defaultObjectFormat`: this line overrides it. Delete the branch afterwards: merged, the line would stop the checkout for everybody.

Use a machine from GitHub. On your own runner the work folder must be empty: if an old checkout is still there, `actions/checkout` reuses it and the test passes without proving anything. After the test delete that folder.

If you use uv, delete its cache before the test and after it, on a machine from GitHub too: `setup-uv` can bring back an old one, so set `enable-cache: false` for the test. With an old cache uv passes and proves nothing.

The line needs Git 2.29 or newer. It does not reach Docker builds, Dagger, pre-commit, or a reusable workflow in another file.

## Repair it
The same line with `sha1` keeps the old hash, also with Git 3.0. It does not stop the other changes in Git 3.0, such as the new way to store branches:

```copy
env:
  GIT_DEFAULT_HASH: sha1
```

On your own machine, and in a job that runs pre-commit, use this, in a job as a step before the checkout. The command needs Git 2.47 or newer:

```copy
git config --global init.defaultObjectFormat sha1
```

With today's Git a job passes with or without the repair. To see that the `GIT_DEFAULT_HASH: sha1` line really works, run `git config --global init.defaultObjectFormat sha256` in a step before the checkout. The job should still pass. Then remove that step. This does not test the `git config` repair: it overwrites the same setting, so pre-commit fails here even if your repair is right. Do this only on a machine from GitHub: on your own runner the setting stays and breaks later jobs.

Remove the `sha1` settings once your tools ask the server which hash it uses, as `git clone` does. The second one goes away with `git config --global --unset init.defaultObjectFormat`. Until then your new repositories stay on the older, weaker hash.

If the commit in the message has 64 characters, you have the opposite case. Your repository is a SHA-256 one, and `sha1` does not help.

## Docker builds
`docker build` with a git address fails too, and there neither line helps, because BuildKit does not pass your settings on to git. This includes [`docker/build-push-action`](https://github.com/docker/build-push-action#git-context) when you give it no `context`, which is how its own first example does it. I ran v7.4.0 that way and it stopped with the same `couldn't find remote ref`.

I [reported it](https://github.com/moby/buildkit/issues/7601) on 24 December, and less than an hour later a maintainer opened [a fix](https://github.com/moby/buildkit/pull/7602). I built it and it works. A builder that has already failed needs `docker buildx prune --all` first, which empties its whole cache. If you cannot wait for the fix, keep the `sha1` line above, run `actions/checkout` first and set `context` to a single dot, the checked out folder. The `.git` folder is then part of the build too, so put `.git` in `.dockerignore`, or a `COPY . .` can carry it into your image. An `ADD` with a git address in the Dockerfile still fails.

## Other CI systems
Dagger and Jenkins failed when I ran them. For the others I ran only the git commands from their source, with a preview of Git 3.0, and those failed too.

| tool | repair |
|---|---|
| GitLab Runner, Azure Pipelines, Tekton | `GIT_DEFAULT_HASH: sha1` for the job |
| Jenkins | the same variable where Jenkins or its agent is started, not in the Jenkinsfile |
| Drone, Podman build, Kustomize, vcpkg, west, the Homebrew installer, Bazel up to 9.3.3 | either line, where git runs |
| Dagger | neither helps |

[The full table](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-24-git-3) has 29 projects, also the ones that passed, such as Terraform, Buildkite and CMake, with the exact messages and the scripts.

## Do you maintain a tool that calls git?
You can run your own tests with the new defaults today, without building Git 3.0. Put this on the step that runs the tests, not on the whole job, or your checkout may fail first. It needs Git 2.45 or newer, an older one skips some of the lines without a word:

```copy
env:
  GIT_DEFAULT_HASH: sha256
  GIT_DEFAULT_REF_FORMAT: reftable
  GIT_CONFIG_COUNT: 2
  GIT_CONFIG_KEY_0: safe.bareRepository
  GIT_CONFIG_VALUE_0: explicit
  GIT_CONFIG_KEY_1: init.defaultBranch
  GIT_CONFIG_VALUE_1: main
```

I compared this on Git 2.98.0 with a build of the same version that has the 3.0 changes switched on. New repositories came out the same, and both refused a bare repository. Three limits:

- Tests that clear the environment do not see these lines. If you use `GIT_CONFIG_COUNT` already, add the two settings after yours and raise the number.
- The first two lines win over `init.defaultObjectFormat` and `init.defaultRefFormat`. If your tool sets one of those as a repair, it fails here, although Git 3.0 would respect it.
- Git 3.0 also removes commands, such as `git whatchanged` and `git pack-redundant`. These lines do not.

If you repair `git init` followed by `git fetch`, test both directions: a SHA-256 repository with today's Git, and a SHA-1 repository with the lines above. It is easy to add `--object-format=sha256` for the first and to leave a plain `git init` for the rest. With Git 3.0 that breaks every ordinary repository. `GIT_DEFAULT_HASH=sha1 git init` for the SHA-1 case keeps those working, and a Git that is too old to know the variable ignores it.

## On your own machine
Of [27 everyday tools](https://github.com/Balistid/balistid-lab/blob/main/experiments/2026-12-24-git-3/everyday-tools.md) most had no trouble. These did, and the list has the repairs:

- **git push** from a new repository to an empty SHA-1 one. Set `sha1` as above before you run `git init`, afterwards it does not convert the repository.
- **uv** and **pre-commit** with a git repository: `mismatched algorithms: client sha256; server sha1`. For uv either `sha1` setting helps, but if it has failed already, run `uv cache clean` once. For pre-commit only the `git config` one helps.
- **Composer** with a git repository, for another reason. The next part is about it.
- **Git before 2.45, jj and gitui** cannot open a folder that Git 3.0 cloned. Ubuntu 24.04 has Git 2.43, so you can meet this when you share a folder with a container.

## Composer
This comes from another new default. Git 3.0 refuses a bare repository that you did not name, and Composer keeps such copies in its cache. With a package from a plain git repository, `composer update` stops with `fatal: cannot use bare repository`, and so does `composer install` if the lock file has no zip for that package. In my tests with Composer 2.11.4 a package from Packagist was fine, and so was a public one from GitHub, which Composer got through the GitHub API as a zip. With `"no-api": true` for that repository, `composer update` stopped too. Expect the same when the API limit is used up, because Composer then clones instead.

To see today if your project is hit, copy it without the `vendor` folder (or your own `vendor-dir`), open a new terminal in the copy and run this. It needs Git 2.38 or newer. On Windows use Git Bash, another terminal does not know these lines:

```copy
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.bareRepository GIT_CONFIG_VALUE_0=explicit
export COMPOSER_CACHE_DIR=$(mktemp -d)
composer install --no-scripts && composer update --no-scripts
```

If it stops with that message, expect the same from Git 3.0. Close the terminal afterwards, the settings go away with it. Do not test with `--dry-run`: it can pass in a project that is hit.

If you are stuck on Git 3.0, this lets a single command through, `update` works the same way:

```copy
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.bareRepository GIT_CONFIG_VALUE_0=all composer install
```

That is how Git behaves today. Do not set it for all of Git, the new default [is there to protect you](https://github.com/git/git/blob/master/Documentation/BreakingChanges.adoc). I [reported it](https://github.com/composer/composer/issues/13459) to Composer on 24 December.

## Who did this before
[stackness.dev](https://stackness.dev/blog/git-sha-256-repository-compatibility-test-your-stack-before-git-3-0-makes-it-the-default) described the failure and both repairs in October and expected it for `actions/checkout`. Alpesh Kumar [tested the other changes in Git 3.0](https://alpeshkumar.com/git-3-0-sha-256-reftable-ci/). A user [warned GitHub](https://github.com/actions/checkout/issues/1843#issuecomment-7938851925) on 22 December. New here are the tools run whole.

## What I do not know
The CI tools ran with today's git and only the new default switched on. That is not Git 3.0. It brings other changes too, for example a new way to store branches (reftable), and a workflow that passes here can still fail on those. GitHub can repair its action before April, and Git can still change its mind.

**Corrected on 1 January:** the text said that the `sha1` line keeps the old behaviour. It keeps only the old hash.

**Corrected on 30 December:** the text did not say that an old uv cache makes the test pass, that uv needs `uv cache clean` after it has failed once, and that the Composer check needs Git Bash on Windows.

**Corrected on 26 December:** the first version said that `GIT_DEFAULT_HASH: sha1` also helps pre-commit. There only the `git config` repair does. It also did not say that the check cannot test that second repair.

When GitHub repairs the action or Git 3.0 gets a date, I will write it at the top of this page. New articles are in the [feed](/feed.xml).
