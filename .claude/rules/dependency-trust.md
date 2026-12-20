# Dependency trust

A new package is a trust decision a human can see. A package name an agent made up must never enter the repo unnoticed.

- An agent that wants to add a package stops and asks the orchestrator; the orchestrator asks a human. No package is added before the human's answer is recorded in the brief.
- The ask names the package, the registry it comes from, its age on that registry, its maintainer, and who else uses it (download count or dependents).
- The orchestrator checks that the name exists on the registry before asking. A name that does not resolve is refused: no ask, no install, report it as a likely invented name.
- Prefer what the existing toolkit already does (`anti-bloat.md`). Say in the ask why it cannot.
- A version bump, and any pip, npx or global install, counts as adding a package.
- The brief carries the approval as a line: package, version, date, who approved. The line names the human, and the implementer copies it into the pull request body.
- The ask records that the name resolved on the registry.
- Adding a package means a manifest change and a lockfile change in the same commit. Nothing else may touch them, except a security fix, which may touch the manifest and lockfile with its own approval line.
- Whoever reviews the change before the pull request reads the lockfile and manifest first and blocks any added package with no approval reference. If no agent is set up to do this, the human does it. The orchestrator puts the approval line in the reviewer's brief, and the reviewer checks it against the copy in the pull request body (or the drafted body), not the brief alone.
