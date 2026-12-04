---
description: Start the Sloperator playground server on a port (default 8080)
---

Start the Sloperator playground server.

Requested port: $ARGUMENTS
Use port 8080 when no port was provided above.

Currently listening TCP sockets:

!`lsof -nP -iTCP -sTCP:LISTEN`

Before starting anything:

1. Inspect the listeners above. For a listener on the requested port, check whether its process is this project's playground server, for example with `ps -p <pid> -o command=`.
2. If a Sloperator playground server is already listening, report its PID, port, and URL, and do not start another one.
3. Otherwise, start `uv run playground/server.py <requested port>` in the background so it keeps running, then confirm the server is listening and report its URL.
