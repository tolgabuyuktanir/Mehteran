# Social video series

The template **Social video series** makes one narrated video for each topic, with captions burned in, for Instagram, YouTube, TikTok or WhatsApp. It is experimental, and it uses paid services with your own API keys.

| Format | Length of a video |
|---|---|
| **Reels / Shorts / Status** | About 20 seconds |
| **Standard video** | About 40 seconds |

## Before you start

1. Open **Setup** → **Image and video services**.
2. Paste your OpenAI API key (pictures of the scenes) and your ElevenLabs API key (narration).
3. If you like, enter an ElevenLabs voice ID, for example a native narrator for the language of the narration.
4. Install FFmpeg and Pango on this computer. The first step of the workflow checks them before any model call.

## Make the videos

1. Open the template in the **Workflows** tab.
2. Write up to 8 topics, one per line. Choose the platform, the format and the language.
3. Start the run.
4. Read the script and approve it.
5. Listen to the first sentence and approve the voice. Only then are the videos made.

## What it costs and what leaves your computer

- **The script** is written by Claude Code, with Opus unless you choose another model.
- **The pictures and the narration** come from OpenAI and ElevenLabs. The requests go there with your keys, and they may be charged.
- **The keys** stay on this computer. The page never shows a saved key. Without a saved key, Mehteran uses `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` from its startup environment.

## On the command line

```bash
./mehter run topic-video-series --input "topics=How does an olive tree grow?" --input language=en
./mehter approve <run> review
./mehter approve <run> listen
```

## See also

- [Run a workflow](run-a-workflow.md)
- [Your own models (ComfyUI)](own-models.md): videos without a paid service
