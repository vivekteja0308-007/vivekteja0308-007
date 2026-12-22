# Profile upgrade and recovery

The supplied original repository archive was checked successfully. Before applying any upgrade, record the current remote main commit and make a remote backup branch pointing to that exact commit. Keep this branch indefinitely unless the owner explicitly asks to remove it. The legacy contribution output branch remains untouched.

A fresh clone should be used for the update. Apply only the replacement package files and remove only the six superseded workflow filenames listed in SETUP.md. Commit normally and push without force. The current main branch must not have changed between backup and publication. If it does, stop and inspect the differences.

To revert the whole profile, create a fresh clone, create a new backup branch of the current state, use the recorded legacy backup branch as the desired tree, and commit that tree as a new commit on main. Push normally without rewriting Git history or deleting either backup branch. Check the profile and workflows after restoration.

The supplied archive is a separate offline recovery copy, but the remote backup branch must be created from the actual current remote state at deployment time. Never use the offline archive to replace unrelated changes made after it was downloaded without checking the new repository state.

The new profile carries forward original projects, about/focus, learning and collaboration, all 22 technology badges, certification categories, highlights, analytics, contribution graphs, goals, philosophy, verified contact links, and the animated role list. Unpopulated original social URLs and the example email are omitted until the owner supplies real public links. Goal completion is not asserted without evidence.
