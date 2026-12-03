# Releases

Install from GitHub with `npx skills add PyModel/spot-and-report --skill spot-and-report`. This works independently of npm publication. The npm package is named **spot-and-report**; its skill lives in `skills/spot-and-report/` and is discoverable with `npx skills sync`.

## What the bot does

A releasable Conventional Commit (for example, `feat:` or `fix:`) on public `main` opens or updates a release-please PR. **Merging that PR is the release decision.** The first public version is `0.1.0`. Each subsequent release increments the minor version: `0.2.0`, `0.3.0`, etc. Do not push the private development tag.

The same workflow creates the GitHub tag and Release, verifies the tagged commit with `make distribution`, attaches the skill ZIP, npm tarball and checksums, then publishes the tarball to npm. It does not rely on a second tag/release event from the bot. Only the npm job gets OIDC permission. No npm token or environment secret is needed.

## First npm publication (owner, once)

npm requires an existing package to configure a trusted publisher. If the name does not exist, the first workflow attaches the verified tarball to the GitHub release and reports **npm bootstrap required**; it has not published to npm. From an empty directory, using your authorized npm account with 2FA:

```sh
gh release download v0.1.0 -R PyModel/spot-and-report -p spot-and-report-0.1.0.tgz -p NPM-SHA256SUMS
shasum -a 256 -c NPM-SHA256SUMS && npm publish ./spot-and-report-0.1.0.tgz --registry=https://registry.npmjs.org/ --access public --ignore-scripts
```

On npmjs.com, open **spot-and-report → Settings → Trusted publishing → GitHub Actions**. Organization: **PyModel**; repository: **spot-and-report**; workflow filename: **release.yml**; environment: **leave blank**; allow direct **npm publish**. No dist-tag management permission is needed. Configure it shortly before the next publish: npm requires the first successful trusted publish within two days of setup. See [npm’s trusted publisher guide](https://docs.npmjs.com/trusted-publishers/).

## Verification and recovery

- Inspect a candidate locally in a clean checkout: `make distribution` (Make, Python 3.12+, Node 24 with npm). Outputs are under `dist/<commit>/`. An existing output is never overwritten.
- After publication, check `npm view spot-and-report version dist.integrity` and the assets on the [GitHub release](https://github.com/PyModel/spot-and-report/releases/latest).
- If distribution failed **after** the GitHub release was created, fix the external blocker, then run `gh workflow run release.yml -R PyModel/spot-and-report --ref v0.1.0` (replace the tag with the **latest public release**). This does not bump the version. It rebuilds and compares existing assets, refuses different bytes for an existing npm version, and publishes only if that version is absent. Run it **at the tag**, not at a newer main commit, so npm provenance names the correct source revision.
