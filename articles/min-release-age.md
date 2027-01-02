title: Node 22's npm ignores `min-release-age`
date: 2026-12-26
summary: The setting needs npm 11.10, and Node 22 comes with npm 10. Two lines make an old npm stop instead of ignoring it.
says: You write: `min-release-age=7`
does: npm 10 does: nothing, and it does not tell you

`min-release-age=7` in `.npmrc` tells npm to skip versions younger than seven days. It is there because hijacked releases are mostly found quickly, [8 of 10 in one list](https://blog.yossarian.net/2025/11/21/We-should-all-be-using-dependency-cooldowns) within a week. The bad [axios versions of March 2026](https://github.com/axios/axios/issues/10636) were up for about three hours.

The setting needs npm 11.10.0. Node 22, supported until April 2027, still comes with npm 10, which ignores the line without a word. So does Node 20, which is past its end of life. To see which one you have, run this on your machine and in CI:

```copy
npm -v
```

Below 11.10 the line does nothing, and an update fixes that. You can keep your Node if it is 20.17 or a newer 20, or 22.9 or newer:

```copy
npm install -g npm@11
```

On Node 22.22.2 that stops with `Cannot find module 'promise-retry'`. There use `npx -y npm@11 install -g npm@11`, outside of any project.

<figure class="versions">
<ol>
<li><strong>npm 10</strong><span>ignores it and says nothing</span><small>Node 20 and 22</small></li>
<li><strong>npm 11.0 to 11.9</strong><span>ignores it, warns since 11.2</span><small>Node 24 before 24.14.1</small></li>
<li class="holds"><strong>npm 11.10 and newer</strong><span>obeys it when it picks a version</span><small>Node 24.14.1 and 26</small></li>
</ol>
</figure>

This is common. Of 2,203 public projects that set it and where I could tell the npm version, 697 use one that ignores it, in a build or with the Node version they name. In 477 of them the workflows install the project only with `npm ci`. That normally takes what the lockfile says and does not check the age, with any npm. There it matters which npm writes the lockfile, and I cannot see that.

npm 11.9 prints `Unknown project config "min-release-age"` and adds "This will stop working in the next major version of npm." That sounds as if it works today. It does not, npm 11.9 ignores the line. With the line in your home folder's `.npmrc`, it says `user config`. The update above fixes both.

To see which of your workflows and Dockerfiles install with an old npm, run [this check](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-23-release-age#check-your-own-project) on your project. It only reads files, and it needs Python with PyYAML:

```copy
git clone --depth 1 --filter=blob:none --sparse https://github.com/Balistid/balistid-lab
git -C balistid-lab sparse-checkout set experiments/2026-12-23-release-age
python3 balistid-lab/experiments/2026-12-23-release-age/check.py path/to/your/project
```

If it lists nothing, that is no proof. It doesn't see laptops, other CI systems, or what a script installs.

## Make an old npm stop
The update helps only on the machine where you ran it. The next lines make an old npm stop in this project on every other machine too, for example in CI or on the laptop of a colleague. You need both, one alone does not stop anything. In the `package.json` at the top of the project, with workspaces the root one, and if there is an `engines` already, put only the `npm` part into it:

```copy
"engines": { "npm": ">=11.10.0" }
```

And in the `.npmrc` next to it:

```copy
engine-strict=true
min-release-age=7
```

Now npm 10 stops with `EBADENGINE`, in `npm install` and in `npm ci`. It does not stop `npx`. The strict line also applies to your dependencies, so a package that does not allow your Node or npm version will stop the install too. Then take another version of the package, or update Node if yours is too old.

If one of your dependencies comes from a git address, write `>=11.15.0`. Before that, npm can stop with `--min-release-age cannot be provided when using --before`.

Leave the `engines` line out of a package that you publish. Your users would get the check too. There you can use [`devEngines`](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#devengines), which your users do not get: `"devEngines": { "packageManager": { "name": "npm", "version": ">=11.10.0" } }`. An old npm from 10.9 on stops there, in `npm run` and `npx` too. Without `version` it does nothing, and npm 10.8 from Node 20 ignores all of it.

If your CI has an old npm, it now needs `npm install -g npm@11` as a step before `npm ci`, or the build fails with `EBADENGINE`.

Do not check with `npm config get min-release-age`. npm 10.9.11, the newest npm 10, answers `7` and ignores it. npm 11.10.0 answers `null` and obeys it, 11.21.3 answers `7` and obeys it.

## If you have to stay on npm 10
npm 10 does not know the new setting, but it has an older one that takes a date. In bash or zsh, when npm picks a version, this skips anything younger than seven days, for the dependencies of your dependencies too:

```copy
npm install --before="$(node -p 'new Date(Date.now()-6048e5).toISOString().slice(0,10)')"
```

The part in the brackets prints the date, `6048e5` is seven days in milliseconds. With an empty date npm only prints a warning and takes the young version. In CI you can set `NPM_CONFIG_BEFORE` to the same date for the whole job. If that one is empty, npm doesn't even warn, so make the job fail if the date is empty. Don't write a fixed date into `.npmrc`, it gets older every day. It does not check what is already in the lockfile either, and if only young versions fit, npm stops with `ETARGET`. Leave out the `engines` and `engine-strict` lines from above, they would stop npm 10. I tried it on Linux with npm 10.8.2 and 10.9.9.

## Where a new npm still lets a young version in
- **The lockfile.** `npm ci` normally installs what the lockfile says and does not check the age. A plain `npm install` does the same with a version that is already in there. So look at lockfile changes in review. If a young version is already in there, `npm update` with the setting on took it back to an older one when I tried it. If your `package.json` asks for the young version, it stops with `ETARGET` instead. Then the older version has to go in there first.
- **Global installs.** `npm install -g` does not read the project's files, so the `engines` line does not help here and npm 10 stays silent. Update npm first, then put the setting in the `.npmrc` in your home folder too. In GitHub Actions, `setup-node` with `registry-url` makes npm read another file, so set `NPM_CONFIG_MIN_RELEASE_AGE: 7` under `env`.
- **Somebody else's project.** If the setting is only in your home folder, one line in the project's own `.npmrc`, `min-release-age=0`, switches it off there. I tried npm 11.21.3 and 12.2.3, and both took the young version. `NPM_CONFIG_MIN_RELEASE_AGE=7` in the environment beats that line, but not a `min-release-age-exclude[]` line in the project.
- **A private registry without dates.** If it sends no publish times, npm installs the young version and says nothing. `--before` on npm 10 does the same. `npm view some-package time` shows if you get them.
- **Update bots.** Hosted ones have their own setting: `cooldown` in Dependabot, `minimumReleaseAge` in Renovate.

## When you need a version today
The setting also holds back security fixes and your own company's packages. npm 11.17 can leave some out. This goes into `.npmrc`, with your own scope in place of `@yourcompany`:

```copy
min-release-age-exclude[]=@yourcompany/*
```

If you use this, write `>=11.17.0` in `engines`. On 11.10 npm only printed a warning and the exception did not work. `npx` [does not know the exception](https://github.com/npm/cli/issues/9765) in any version yet.

For one urgent fix, with npm 11.17 or newer, name the package and everything that comes with it in the same version. For `turbo` that is:

```sh
npm install --min-release-age-exclude=turbo --min-release-age-exclude='@turbo/*' turbo@2.11.19
npm ci
```

Many packages ship the actual program in a separate package for each system. If you don't name those, npm leaves them out and doesn't say so. I tried `oxlint`: the install ended without an error, and then `oxlint` did not start. `npm ci` notices it and stops with `EUSAGE`, so run it before you commit. Then add the names that it lists as `Missing` and run both commands again. The names can look quite different: for `workerd` it is `@cloudflare/workerd-*`.

Write the exact version. With a range or only a name, npm takes the newest one, even if it came out today. An exception for one version, like `name@version`, does not work.

On 11.10 to 11.16 only `npm install --min-release-age=0 name@version` works. It also lets in young versions of everything that this package needs, so look at the lockfile. Commit the lockfile in both cases. Without it, installs fail until that version is old enough.

Do not run `npm update` in those days. It stops with `ETARGET`, or, if `package.json` does not name the package, puts the old version back and does not say so. With npm 11.17 or newer, the same names as `min-release-age-exclude[]=` lines prevent that. Remove them again when the week is over.

## If you do not use npm
pnpm, Yarn and Bun ignore npm's line and do not say so. They have their own:

| | file | line for 7 days |
|---|---|---|
| pnpm <small>10.16+</small> | `pnpm-workspace.yaml` | `minimumReleaseAge: 10080` (minutes) |
| Yarn <small>4.10+</small> | `.yarnrc.yml` | `npmMinimalAgeGate: 7d` (on 4.10 write `10080`) |
| Bun <small>1.3+</small> | `bunfig.toml`, under `[install]` | `minimumReleaseAge = 604800` (seconds) |

**Old versions of pnpm and Bun ignore their own line too, and say nothing.** I tried pnpm 9.15.9 and 10.15.1, and Bun 1.2.23. pnpm 9 is only silent if the file also has `packages`. Yarn 4.9.4 stops with an error, but Yarn 1 doesn't read the file and says nothing.

With pnpm your own version can be new and it still happens: if `packageManager` in `package.json` names an old pnpm, a new one switches to it, and the setting is gone. pnpm 12.31.0 did that, and so did Corepack. It seems to be rare: of 677 public projects that set it and pin an exact pnpm, 17 pin one older than 10.16. If yours does, write a newer version there, and put this into the same `package.json`. If there is an `engines` already, add only the `pnpm` part to it. Then an old pnpm stops with `ERR_PNPM_UNSUPPORTED_ENGINE`:

```copy
"engines": { "pnpm": ">=10.16.0" }
```

pnpm 11 and newer wait one day by default, unless only a younger version fits. With `minimumReleaseAge` set, pnpm 11 and 12 also refuse a young version that is already in the lockfile, in CI too. For an urgent fix, name the package under `minimumReleaseAgeExclude` in pnpm, `npmPreapprovedPackages` in Yarn or `minimumReleaseAgeExcludes` in Bun. In Bun, also name the package for every system that your team and your CI use, such as `@oxlint/binding-linux-x64-gnu` and `@oxlint/binding-darwin-arm64`. A pattern like `@oxlint/*` does not work there. If one is missing, Bun says nothing and the program doesn't start on that system. Adding the name later is not enough: `bun remove` the package, then add it again. Yarn waits a day since 4.15. `bunx` does not read the project's file. For it the setting belongs in `~/.bunfig.toml`, and a version it already has in its cache runs even then.

## How I counted
I found 5,612 public repositories with the npm setting turned on.

- **The wrong setting:** 540 of them use pnpm, Yarn or Bun. In 241 of those I found no other age setting.
- **An old npm:** the 697 of 2,203 count one project per owner. For 1,096 more owners I could not tell the version. Had they all gone one way, the share would be between 21 and 54 percent. I cannot see the laptops.

[The data and the scripts, without project names](https://github.com/Balistid/balistid-lab/tree/main/experiments/2026-12-23-release-age). [Ravenstash](https://ravenstash.com/blog/minimum-release-age/) tested npm versions before me and has the settings for Python tools.

**New on 2 January:** a check that you can run on your own project.

**Corrected on 1 January:** the command for an urgent fix named only the package itself, and npm could then leave a part of it out. The date for `--before` did not work on Alpine. The note that most of the 697 projects run only `npm ci` moved up next to the number. New: why waiting helps, `devEngines`, what to do if you have to stay on npm 10, and old versions of pnpm and Bun. The title named npm 10.

**Corrected on 30 December:** for an urgent fix the text only had `--min-release-age=0`, which lets in more than the one package. It also did not mention workspaces, git dependencies, `npx` with an exception and Node 22.22.2.

**Corrected on 26 December:** the first version did not say that `npx` with an old npm is not stopped, and it gave 55 instead of 54 percent as the upper limit.
