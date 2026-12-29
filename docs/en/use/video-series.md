# Social video series

The **Social video series** template makes one narrated video per topic, with captions burned in, for Instagram, YouTube, TikTok or WhatsApp. Choose **Reels / Shorts / Status** for about 20 seconds or **Standard video** for about 40 seconds.

1. On the **Setup** tab, open **Image and video services** at the bottom of the page. Paste your OpenAI API key (scene images) and your ElevenLabs API key (narration). Optional: enter an ElevenLabs voice ID, for example a native narrator for the narration language.
2. Install FFmpeg and Pango on this computer. The first step of the workflow checks them before any model call.
3. Write up to 8 topics, one per line, and start the run.
4. Approve the script. Then listen to the first sentence and approve the voice. Only then are all the videos rendered.

> Claude Code writes the script (Opus by default). The image and voice requests go to OpenAI and ElevenLabs with your keys, and they may be charged. The keys stay on this computer; the page never shows a saved key. Without a saved key, Mehteran uses `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` from its startup environment.

```bash
./mehter run topic-video-series --input "topics=How does an olive tree grow?" --input language=en
./mehter approve <run> review
./mehter approve <run> listen
```
