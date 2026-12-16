# Security scope

The observer is a local, read-only viewer for a public tape. Listening posts restrict what the scheduler supplies to each role. They are not access controls for the owner of the file. Do not include private material in shared recordings.

The local model adapter is opt-in. It sends a prompt to a fixed loopback endpoint. Its output is parsed as text, checked at the event boundary and escaped during export. A model never receives a tool interface. The rendered HTML contains executable viewer code: use copies from a source you trust.

A post-quantum signature checks an export against a pinned registry. It does not certify the machine operator, the observer or the truth of a claim. Keep the expected pin outside the archive if replacement is in scope. See [the archive guide](docs/ARCHIVE.md).

For a security report, use GitHub's private vulnerability reporting feature if enabled. Include the release, minimal local reproduction and affected boundary. Remove credentials, private prompts and personal data. Do not publish sensitive details in a public issue.
