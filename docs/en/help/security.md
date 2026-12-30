# Privacy and security

- The interface listens only on `127.0.0.1`. Each start creates a new session key that every request must carry, so other web sites cannot send commands to it.
- A model call of a workflow runs in an empty temporary folder, asks the tool for no tools of its own, and gets the document text between data tags, marked as data.
- In a chat, where the tool works depends on the level you choose. "Chat only" works in the chat's empty folder. "Read a folder" and "Edit a folder" work in the folder you give, with your own tool configuration ([Chats](../reference/chat.md)).
- A model outside this computer can get: your message, the earlier messages of the chat, the text of attachments, the parts found in the shared memory and in project documents, and the files it reads at a folder level. To keep everything on this computer, turn on **Only models on this computer**.
- A `url` input reads only public addresses. Addresses of this computer and of the local network are refused, also after a redirect.
- Saving results to a folder never writes into a system folder or over an existing file. Deleting a run removes only its folder.
- The page sends a strict Content-Security-Policy and builds every result from text nodes, so a result cannot run code in your browser.
- Logs mask obvious secrets (`sk-…`, `Bearer …`, Google and GitHub keys).
