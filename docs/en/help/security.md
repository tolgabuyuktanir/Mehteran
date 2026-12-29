# Privacy and security

- The interface listens only on `127.0.0.1`. Each start creates a new session key that every request must carry, so other web sites cannot send commands to it.
- Each model call runs in an empty temporary folder, asks the tool for no tools of its own, and gets the document text between data tags, marked as data.
- A `url` input reads only public addresses. Addresses of this computer and of the local network are refused, also after a redirect.
- Saving results to a folder never writes into a system folder or over an existing file. Deleting a run removes only its folder.
- The page sends a strict Content-Security-Policy and builds every result from text nodes, so a result cannot run code in your browser.
- Logs mask obvious secrets (`sk-…`, `Bearer …`, Google and GitHub keys).
