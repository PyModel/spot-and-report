# Releases

Install from GitHub with `npx skills add PyModel/spot-and-report --skill spot-and-report`. This works independently of npm publication. The npm package is named **@pymodel/spot-and-report**; its skill lives in `skills/spot-and-report/` and is discoverable with `npx skills sync`.

## What the bot does

A releasable Conventional Commit (for example, `feat:` or `fix:`) on public `main` opens or updates a release-please PR. **Merging that PR is the release decision.** The first public version is `0.1.0`. Each subsequent release increments the minor version: `0.2.0`, `0.3.0`, etc. Do not push the private development tag.

### Updating the skill through a PR

1. Branch from the current public `main`. For changes under `skills/spot-and-report/`, title the PR `feat(skill): …` or `fix(skill): …`. Leave version fields alone. For repository-only changes, a title such as `docs: clarify installation` is enough.
2. Get the PR up to date, pass `verify` and `pr-policy`, and resolve review threads. Squash-merge using the PR title. Direct pushes, force pushes and deletion of `main` are blocked. No second person is required to approve.
3. The bot batches unreleased changes in one release PR. Only that PR may advance the version, exactly one minor. The npm manifest, release-please manifest and skill frontmatter must agree. For example, two fixes merged after `0.1.0` can ship together as `0.2.0`; the next release is `0.3.0`, not `0.2.1`. If GitHub holds the bot PR’s workflows for approval, inspect its diff and approve the runs on the PR before merging.

The same workflow creates the GitHub tag and Release, verifies the tagged commit with `make distribution`, attaches the skill ZIP, npm tarball and checksums, then publishes the tarball to npm. It does not rely on a second tag/release event from the bot. Only the npm job gets OIDC permission. No npm token or environment secret is needed.

## First npm publication (owner, once)

npm requires an existing package to configure a trusted publisher. The GitHub `v0.1.0` tag predates the npm scope. Its release has a separate **pymodel-spot-and-report-0.1.0.tgz** bootstrap asset with the scoped package name and corrected README install command. Its three installed skill documents are byte-identical to the original ZIP. Do not publish the unscoped tarball or rerun the old tag's workflow. From an empty directory, using an npm account authorized to create packages in **@pymodel**, with 2FA:

```sh
gh release download v0.1.0 -R PyModel/spot-and-report -p pymodel-spot-and-report-0.1.0.tgz -p PYMODEL-NPM-SHA256SUMS
shasum -a 256 -c PYMODEL-NPM-SHA256SUMS && npm publish ./pymodel-spot-and-report-0.1.0.tgz --registry=https://registry.npmjs.org/ --access public --ignore-scripts
```

On npmjs.com, open **@pymodel/spot-and-report → Settings → Trusted publishing → GitHub Actions**. Organization: **PyModel**; repository: **spot-and-report**; workflow filename: **release.yml**; environment: **leave blank**; allow direct **npm publish**. No dist-tag management permission is needed. Configure it shortly before the next publish: npm requires the first successful trusted publish within two days of setup. See [npm’s trusted publisher guide](https://docs.npmjs.com/trusted-publishers/).

## Verification and recovery

- Inspect a candidate locally in a clean checkout: `make distribution` (Make, Python 3.12+, Node 24 with npm). Outputs are under `dist/<commit>/`. An existing output is never overwritten.
- After publication, check `npm view @pymodel/spot-and-report version dist.integrity` and the assets on the [GitHub release](https://github.com/PyModel/spot-and-report/releases/latest).
- If distribution failed **after** the GitHub release was created, fix the external blocker, then run `gh workflow run release.yml -R PyModel/spot-and-report --ref v0.2.0` (replace the tag with the **latest scoped release**, v0.2.0 or later). This does not bump the version. It rebuilds and compares existing assets, refuses different bytes for an existing npm version, and publishes only if that version is absent. Run it **at the tag**, not at a newer main commit, so npm provenance names the correct source revision.
