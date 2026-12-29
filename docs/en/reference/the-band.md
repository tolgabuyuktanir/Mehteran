# The band: a player for each step

Mehteran conducts your AI tools as a mehter, the Ottoman military band, plays together. Each kind of step has its player. The player is on the step in the editor, in the Instructions tab and on a run's page; the panel of a selected step also says the player's name and part. The player of a step that works now moves (not when your system asks for less motion).

| | Player | Plays or carries | Step | Why |
|:-:|---|---|---|---|
| <img src="../../assets/band/sancaktar.svg" width="56" alt=""> | **Standard bearer (sancaktar)** | Sancak: the flag that goes in front of the band | Extract document text | Walks in front of the band: the text comes in with this step. |
| <img src="../../assets/band/zurnaci.svg" width="56" alt=""> | **Zurna player (zurnacı)** | Zurna: a loud, high wind instrument with a double reed | AI step | The zurna plays the melody: the model writes the text. |
| <img src="../../assets/band/davulcu.svg" width="56" alt=""> | **Davul drummer (davulcu)** | Davul: a drum with two heads, beaten with a mallet on one side and a thin stick on the other | AI for each part (loop) | The same beat again and again: the same instruction for each part. |
| <img src="../../assets/band/nakkareci.svg" width="56" alt=""> | **Nakkare drummer (nakkareci)** | Nakkare: a pair of small drums, played with two sticks | Check and correct; Validate expense tables; Run Python code | The nakkare is a pair of small drums: one writes, the other checks. |
| <img src="../../assets/band/zilci.svg" width="56" alt=""> | **Cymbal player (zilci)** | Zil: two brass plates that are struck together | Merge texts | Two cymbals make one sound: several texts become one. |
| <img src="../../assets/band/cevgenci.svg" width="56" alt=""> | **Çevgen bearer (çevgenci)** | Çevgen: a staff with a crescent on top and small bells on its arms | Condition | The staff has an arm on each side: the flow goes one way or the other. |
| <img src="../../assets/band/mehterbasi.svg" width="56" alt=""> | **Mehterbaşı, the conductor** | A staff, to lead the band with | Human approval | The band waits for the sign. In an approval, the sign is yours. |
| <img src="../../assets/band/borucu.svg" width="56" alt=""> | **Boru trumpeter (borucu)** | Boru: a brass trumpet that is heard far away | Export document; Share on X | The trumpet announces: the result leaves the workflow. |
| <img src="../../assets/band/koscu.svg" width="56" alt=""> | **Kös drummer (köscü)** | Kös: the largest drum of the band, with a copper body | Create an image; Create a video; the video series steps | The kös is the largest drum: pictures, voice and video. |
| <img src="../../assets/band/tugcu.svg" width="56" alt=""> | **Tuğ bearer (tuğcu)** | Tuğ: a standard of horsehair on a pole | Browser agent | Goes ahead of the band: the agent goes out to the web sites. |

## The instruments in the chat

In the Chat tab, the Mehterbaşı is the model that leads a team. The small instruments beside the replies mark the tool that wrote the reply, not a kind of step. The same instruments stand beside the tools in Setup.

| | Instrument | Tool |
|:-:|---|---|
| <img src="../../assets/band/davulcu.svg" width="56" alt=""> | **Davul** | Claude (Claude Code) |
| <img src="../../assets/band/zurnaci.svg" width="56" alt=""> | **Zurna** | ChatGPT (Codex) |
| <img src="../../assets/band/borucu.svg" width="56" alt=""> | **Boru** | Gemini (Antigravity or Gemini CLI) |
| <img src="../../assets/band/koscu.svg" width="56" alt=""> | **Kös** | Models on this computer (Ollama or a local server) |

## The drawings

Each player is one line in the logo's cobalt, as if the pen never left the paper. The players are drawn in `mehteran/ui/band.js`: `BAND` has the points that the pen passes, `PLAYERS` gives each step type its player. After a change there, run `node scripts/band_svg.js`: it draws the band of the empty pages and the pictures of this table again.
