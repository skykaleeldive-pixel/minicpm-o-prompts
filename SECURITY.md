# Local operation and publication

Run as an ordinary user on a trusted single-user machine. The HTTP interface and WebSocket inference service bind to IPv4 loopback. The engine does not require a password. Other local processes may reach it. Do not expose either port through a tunnel, reverse proxy or network bind. Close untrusted web pages during sessions.

The native camera option uses local GStreamer. Browser capture uses the browser’s permission picker. Share only a non-sensitive source. End the session and stop the launcher after use. The model and operating system can create temporary files, logs and caches. Keep these private.

The repository uses a default-deny ignore list. Review git diff --cached before publishing. Never force-add weights, private keys, credentials, logs, captures, machine-specific documentation or environment directories. The model manifest contains upstream SHA-256 digests. Review changes to source URLs and digests together before downloading.

Report potential issues privately to the maintainer. Omit actual credentials and recordings from reports.
