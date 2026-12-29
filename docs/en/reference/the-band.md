# The band: a player for each step

Mehteran conducts your AI tools as a mehter, the Ottoman military band, plays together. Each kind of step has its player. The player is on the step in the editor, in the Instructions tab and on a run's page; the panel of a selected step also says the player's name and part. The player of a step that works now moves (not when your system asks for less motion).

| | Player | Step | Why |
|:-:|---|---|---|
| <img src="../../assets/band/sancaktar.svg" width="56" alt=""> | **Standard bearer (sancaktar)** | Extract document text | Walks in front of the band: the text comes in with this step. |
| <img src="../../assets/band/zurnaci.svg" width="56" alt=""> | **Zurna player (zurnacı)** | AI step | The zurna plays the melody: the model writes the text. |
| <img src="../../assets/band/davulcu.svg" width="56" alt=""> | **Davul drummer (davulcu)** | AI for each part (loop) | The same beat again and again: the same instruction for each part. |
| <img src="../../assets/band/nakkareci.svg" width="56" alt=""> | **Nakkare drummer (nakkareci)** | Check and correct; Validate expense tables | The nakkare is a pair of small drums: one writes, the other checks. |
| <img src="../../assets/band/zilci.svg" width="56" alt=""> | **Cymbal player (zilci)** | Merge texts | Two cymbals make one sound: several texts become one. |
| <img src="../../assets/band/cevgenci.svg" width="56" alt=""> | **Çevgen bearer (çevgenci)** | Condition | The staff has an arm on each side: the flow goes one way or the other. |
| <img src="../../assets/band/mehterbasi.svg" width="56" alt=""> | **Mehterbaşı, the conductor** | Human approval | The band waits for the sign. In an approval, the sign is yours. |
| <img src="../../assets/band/borucu.svg" width="56" alt=""> | **Boru trumpeter (borucu)** | Export document; Share on X | The trumpet announces: the result leaves the workflow. |
| <img src="../../assets/band/koscu.svg" width="56" alt=""> | **Kös drummer (köscü)** | Create an image; Create a video; the video series steps | The kös is the largest drum: pictures, voice and video. |
| <img src="../../assets/band/tugcu.svg" width="56" alt=""> | **Tuğ bearer (tuğcu)** | Browser agent | Goes ahead of the band: the agent goes out to the web sites. |

In the Chat tab, the Mehterbaşı is the model that leads a team. The small instruments there (davul, zurna, boru, kös) mark the tool that wrote a reply, not a kind of step.

Each player is one line in the logo's cobalt, as if the pen never left the paper. The players are drawn in `mehteran/ui/band.js`: `BAND` has the points that the pen passes, `PLAYERS` gives each step type its player. After a change there, run `node scripts/band_svg.js`: it draws the band of the empty pages and the pictures of this table again.
