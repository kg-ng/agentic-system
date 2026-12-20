# Gate text must not match itself

A gate that counts a marker or scans for a pattern must not find its own text, or the text of the files the change carries.

- A marker, and any credential-like pattern, that a gate counts or scans for is built at run time (a split literal), never written whole in the gate file, so the gate does not match its own scan.
- A pattern or count check reads only the target files, never the gate's own text. A gate that counts a marker expects the count the fixture holds, and the gate file adds none.
- Do this check before the first commit: grep the gate file and every file the change carries, prose lines included, for each pattern the gate asserts (read-only). List any hit and fix it before handoff.
- When two tasks carry text one pattern could catch, the orchestrator checks the carried files against that pattern before assuming a merge order between them.
