# Codex CLI with Git Bash for Windows x64

面向 Windows x64 的 Codex CLI 非官方构建，默认使用 Git Bash。

每天检查官方稳定版，发现新版本后自动构建并发布到 GitHub Releases。

Install Git for Windows in its default location, then use the release files. In Git Bash, run `sha256sum -c SHA256SUMS` in the directory containing all five downloaded files. Run `./codex.exe --version` to check the CLI version. These builds are unsigned.

The local change prefers `C:\Program Files\Git\bin\bash.exe` for default shell discovery and Bash requests. A valid, explicitly configured Desktop PowerShell path takes precedence. If Git Bash is absent, upstream shell discovery applies. This patch does not configure accounts, credentials or model providers.

The public workflow checks the latest official stable release of [OpenAI Codex](https://github.com/openai/codex) daily at 21:27 UTC. To build a particular stable version, run **Windows Git Bash release** on `main` and enter a version such as `0.178.0`. Existing releases are skipped. The workflow stops when the patch anchors or third-party dependency locks change. The publish job has write access and does not execute the downloaded binary.

The CLI is based on the Apache-2.0 licensed Codex source. Each release includes upstream LICENSE and NOTICE, the exact upstream and build commits, and SHA-256 checksums.
