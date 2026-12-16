# Privacy and secret exposure audit

Audit date: 2026-12-07 (Asia/Hong_Kong).

**Later update:** This report records the original audit and proposed plan. The approved history rewrite was subsequently pushed. Sample notes, quiz questions, and benchmark cases were generated locally but are not tracked; they are not recovered originals. The current app is offline and session-only; the former online, cache, and SQLite behavior described below is historical. See README for current behavior.

## Scope and findings

- Audited all 20 initially tracked files and all reachable history: 3 commits and 22 unique file blobs. The remote advertised only `main` and no tags at audit time. Local refs were included as well. This is not an audit of inaccessible GitHub caches, deleted refs, forks, issues, Actions artifacts, releases, or previously exported presentations.
- Gitleaks 8.30.1 with default rules, full redaction, and inline allow comments disabled found no secrets in the tracked working files, reachable Git diffs, or a separate export of every reachable blob and commit object. The object export supplements diff scanning, including merge snapshots and commit messages/headers.
- Supplemental inspection checked team-name variants, email addresses, student-ID-like numbers, personal home-directory paths, credential assignments, provider-token formats, and private-key headers. No student IDs or private database/upload/log files were found in tracked files or reachable historical paths. All historical file blobs were UTF-8 text; no tracked binary documents or archives required extraction.
- Team real names were present in README and the archived presentation generator. They are replaced consistently with `Hubert0517`, `Team Member 2`, and `Team Member 3`, retaining each original module responsibility. No contributor's work was reassigned.
- Historical README/script blobs still contain the original names. Two historical commits contain personal email addresses in author and committer headers. An additional historical commit contains a real name in its identity metadata. These remain exposed until an approved history rewrite is completed.
- No application source was removed. README conflict markers were removed while retaining its full project documentation. The unsupported test-success claims were replaced with actual verification results.

## Local Git identity and ignore policy

The repository-local author name is `Hubert0517`; the email is `144768213+Hubert0517@users.noreply.github.com`. Its numeric ID and login were checked against GitHub's public account record, and the exact noreply address already appears in repository history. The private GitHub email-verification settings were not accessible; this confirms the account association, not a private email-settings flag. Global Git configuration and old commit identities were not changed. Environment variables or command-specific Git settings can override local configuration.

`.gitignore` now excludes environment variants, Streamlit secrets, common credential files/directories, private keys, database files and sidecars/exports, uploads, private-data directories, logs, and backups. The blank `.env.example`, source files, public knowledge notes, curated quiz bank, and benchmark fixtures remain eligible for tracking. Local ignored files were not deleted or committed. Ignore rules are preventive: they cannot sanitize existing Git history or guarantee safety for arbitrary filenames, and `git add -f` bypasses them.

## Verification

- Secret scanning: no Gitleaks findings in all three scan scopes described above. No secret values are included in this report.
- Supplemental current-file privacy checks: no remaining known team-name variants, personal emails, student-ID-like numbers, or personal home paths.
- `git ls-files -ci --exclude-standard`: no tracked files match the strengthened private-file rules.
- Ignore-policy checks: 17 representative private paths excluded; 6 representative legitimate source/template/data paths allowed.
- Python compilation of the app, backend package, scripts and tests passed at the time of this audit.
- `.venv/bin/python -m pytest -q`: **4 passed, 2 failed, 10 errors**. The failures/errors concern missing built-in knowledge notes and `data/quiz_bank.json`. A separate export of the pre-cleanup HEAD produced the same failing test cases and totals, confirming these are pre-existing.
- `.venv/bin/python scripts/evaluate_retrieval.py`: failed because `knowledge_base` has no study notes. The benchmark case file is also absent from tracked files. Neither datasets nor results were invented or substituted.
- The archived presentation script was syntax checked but not executed; it writes a presentation outside the repository. Previously generated decks are not sanitized by editing the generator.

Reproduce secret scanning with Gitleaks installed:

```sh
gitleaks git . --log-opts=--all --redact=100 --no-banner --ignore-gitleaks-allow
git ls-files -ci --exclude-standard
git diff --check
```

For a complete current-file scan, copy only paths from `git ls-files -z` into a temporary directory and run `gitleaks dir <temporary-directory> --redact=100 --ignore-gitleaks-allow`. For merge snapshots and metadata, export every unique blob/commit/tag from `git rev-list --objects --all` with `git cat-file` into a private temporary directory and scan it likewise. Never put unredacted scanner reports or private replacement maps into the repository.

## History-cleanup plan — approval required

No history rewrite or force push is authorized or performed by this cleanup.

1. Agree on a maintenance window and the exact branches/tags and identities to sanitize. Recheck remote refs and save their expected object IDs. Coordinate with collaborators so no new commits are lost.
2. Make a restricted, offline backup of the original history and create a fresh disposable mirror clone. Treat the backup as sensitive; it will still contain the removed identities. Keep the original checkout intact until verification and approval are complete.
3. Use `git-filter-repo` in that disposable clone with a private replacement map for real-name variants in README and the presentation generator. Use a private mailmap or commit callback to replace the confirmed author/committer names and personal emails with the appropriate contributor aliases. Use Hubert0517's account-linked noreply address for Hubert0517 only; use agreed anonymous identities for the other contributors, retaining their separate attribution. Inspect and sanitize commit/tag messages if needed. Do not publish the private mapping.
4. Cover all agreed reachable refs and any historical filenames discovered at execution time. If a future scan identifies a credential, revoke/rotate it before history cleanup; remove its historical values without changing legitimate application behavior. The present scan found no credential requiring rotation.
5. Re-run Gitleaks over rewritten diffs and every resulting blob/metadata object; recheck known private names/emails, tracked paths, and contribution attribution. Compare the final source tree with the sanitized normal-push tree; rerun tests and document the existing missing-asset failures separately. Review the old-to-new commit mapping privately.
6. Present the exact proposed ref changes, expected remote IDs, validation results, and rollback procedure for explicit approval. Only after approval, update each agreed ref with an explicit `--force-with-lease=<ref>:<expected-old-id>` safeguard. Stop if the remote advanced. Do not use an unconditional force push or indiscriminate mirror push.
7. Ask collaborators to re-clone or carefully migrate their work without merging old history back. Review forks, open pull requests, cached commit views, release assets, and exported decks. If needed, request GitHub assistance with cached views; deleting branch references alone does not guarantee old commits are inaccessible. Keep sensitive backups restricted and agree on their eventual disposal separately.

## Remaining risks

- A normal push removes names from the current tree but leaves earlier names and personal email metadata discoverable in old commits. GitHub profiles, existing forks/clones, external documents and screenshots can also identify contributors.
- Pattern scanning cannot prove absence of all secrets or arbitrary private data, identify every possible person name, or establish whether a credential was previously used. Obfuscated, unfamiliar, or never-committed local data is outside these guarantees.
- Online mode intentionally sends questions, recent chat context, retrieved excerpts, and source filenames to the configured LLM provider. Avoid uploading private student material without suitable consent and provider policies.
- Learner profiles and quiz responses are stored locally in SQLite without authentication. Streamlit caches parsed uploads at application level. Local disk access, shared deployments, cache retention, and provider request errors require a separate runtime privacy review; this change does not redesign storage, caching, or error handling.
- The original knowledge/quiz/benchmark assets remain unavailable; new sample replacements are not verified against the original course materials.
