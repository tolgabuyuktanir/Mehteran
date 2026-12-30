"""Questions about Mehteran in the chat (guide_help.py): which messages are looked up, whether the right page is found in both
languages, and what the model and the user get."""

import json
import unittest
from unittest import mock

from mehteran import guide_help, i18n, ollama
from tests import test_mehteran_chat

# A question of a user, and the page that answers it (one of them).
QUESTIONS = (
    ("bellek nasıl çalışıyor?", "use/memory", "reference/memory", "use/chat"),
    ("Modelin yaptığı dosya değişikliğini nasıl geri alırım?", "reference/undo", "use/chat"),
    ("Kullanım sınırı dolunca ne oluyor?", "use/usage-limits"),
    ("Yerel model nasıl kurulur?", "use/local-models"),
    ("GitHub'ı nasıl bağlarım?", "use/toolbox", "use/chat", "reference/connections"),
    ("Claude'a giriş yapamıyorum", "start/connect-ai", "help/troubleshooting"),
    ("verilerim nerede saklanıyor", "help/your-data"),
    ("sonucu Word olarak nasıl indiririm", "use/results"),
    ("arayüz dilini nasıl değiştiririm", "use/languages"),
    ("kendi iş akışımı nasıl oluştururum", "build/build-a-workflow"),
    ("Bir çalıştırmayı nasıl zamanlarım?", "reference/schedules"),  # not lost as "ne zaman" and "çalışıyor"
    ("Her sabah otomatik çalışsın istiyorum", "reference/schedules"),
    ("Mac dosyayı açamıyor diyor", "help/troubleshooting"),
    ("How does the shared memory work?", "use/memory", "reference/memory"),
    ("How do I undo what the model changed in my files?", "reference/undo", "use/chat"),
    ("What happens when my usage limit is reached?", "use/usage-limits"),
    ("Can I use it offline with a local model?", "use/local-models"),
    ("How do I schedule a workflow every morning?", "reference/schedules"),
    ("How do I add an MCP server?", "use/toolbox", "use/chat", "reference/connections", "reference/adding"),
    ("export the result as EPUB", "use/results"),
    ("What are hooks?", "use/toolbox", "use/chat", "reference/hooks"),
    ("How do I share a workflow with a colleague?", "build/build-a-workflow"))


def asked(*texts, **more):
    return [{"role": "user", "text": text, **(more if n == 0 else {})} for n, text in enumerate(texts)]


class FindTests(unittest.TestCase):
    def test_the_page_that_answers_is_among_the_first_three(self):
        for question, *pages in QUESTIONS:
            _, _, parts = guide_help.find(question)
            self.assertTrue({part["page"] for part in parts[:3]} & set(pages), (question, [part["page"] for part in parts[:3]]))

    def test_the_language_is_that_of_the_question(self):
        for page in ("en", "tr", "de"):
            i18n.set_request(page)
            self.addCleanup(i18n.set_request, None)
            self.assertEqual(guide_help.find("bellek nasıl çalışıyor?")[1], "tr")
            self.assertEqual(guide_help.find("How does the memory work?")[1], "en")

    def test_every_part_is_short_and_has_its_page(self):
        for lang in guide_help.LANGS:
            parts, _ = guide_help._guide(lang)
            self.assertGreater(len(parts), 200)
            self.assertLess(max(len(part["text"]) for part in parts), guide_help.PIECE * 2)
            self.assertTrue(all(part["title"] and "<img" not in part["text"] for part in parts))


class GivenTests(unittest.TestCase):
    def test_links_between_the_pages_are_only_their_words(self):
        text = guide_help._shown({"title": "A", "heading": "", "text": "See [the chat](chat.md#x) and [the site](https://example.org)."})
        self.assertIn("See the chat and [the site](https://example.org).", text)

    def setUp(self):
        i18n.set_request("de")
        self.addCleanup(i18n.set_request, None)

    def test_only_a_message_about_mehteran_is_looked_up(self):
        text = guide_help.given(asked("Mehteran'da bellek nasıl çalışıyor?"), False, 90_000)
        self.assertTrue(text.startswith(guide_help.GIVEN))
        self.assertIn('<data source="user guide: ', text)
        self.assertEqual(guide_help.given(asked("How does memory work in Python?"), False, 90_000), "")
        self.assertTrue(guide_help.given(asked("How does the memory work?", guide=True), False, 90_000))
        self.assertEqual(guide_help.given([], False, 90_000), "")

    def test_in_a_folder_only_the_mark_counts(self):
        """The name may be that of the code there."""
        question = "Mehteran: how do I undo a change?"
        self.assertEqual(guide_help.given(asked(question), True, 90_000), "")
        self.assertTrue(guide_help.given(asked(question, guide=True), True, 90_000))

    def test_a_follow_up_is_looked_up_while_it_fits_the_guide(self):
        first = "How do I install a local model in Mehteran?"
        self.assertIn("Windows", guide_help.given(asked(first, "And on Windows?"), False, 90_000))
        self.assertIn("undo", guide_help.given(asked(first, "How do I undo a change of a file?"), False, 90_000).lower())
        self.assertEqual(guide_help.given(asked(first, "Now compose a sonnet praising autumn leaves and rivers"), False, 90_000), "")
        self.assertEqual(guide_help.given(asked(first, "a", "b", "How do I undo a change?"), False, 90_000), "", "too long ago")

    def test_the_room_of_the_model_is_kept(self):
        for chars in (1500, 6000, 90_000, 200_000):
            text = guide_help.given(asked("Mehteran: how do I add an MCP server?"), False, chars)
            self.assertLess(len(text), min(chars, guide_help.CHARS) + len(guide_help.GIVEN) + 20)

    def test_a_question_in_another_language_gets_the_pages_for_users(self):
        """Its words are not in the guide: a model with room gets these pages as a whole, a small one the first of them."""
        question = asked("Wie mache ich bei Mehteran eine Änderung rückgängig?")
        whole, small = guide_help.given(question, False, 90_000), guide_help.given(question, False, 6000)
        self.assertIn("**Undo**", whole)
        self.assertNotIn("source=\"user guide: Undo", whole)
        self.assertTrue(small)
        self.assertLess(len(small), 6000 + len(guide_help.GIVEN) + 500)

    def test_an_installation_without_the_documents_answers_without_them(self):
        with mock.patch.object(guide_help, "DOCS", guide_help.DOCS / "none"):
            self.assertEqual(guide_help.given(asked("Mehteran: how do I undo?"), False, 90_000), "")


class TurnTests(test_mehteran_chat.ChatCase):
    def test_the_model_gets_the_guide_and_the_reply_says_so(self):
        conv = self.chats.create()
        reply = self.say(conv["id"], "TASK:guide How do I undo a change of a file in Mehteran?")[-1]
        self.assertEqual(reply["tools"], ["User guide"])
        prompt = (self.home / "conversations" / conv["id"] / "turns" / "1" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn(guide_help.GIVEN, prompt)
        self.assertLess(prompt.index(guide_help.GIVEN), prompt.index("TASK:guide"))
        plain = self.chats.create()
        self.assertEqual(self.say(plain["id"], "TASK:plain How do I undo a commit?")[-1]["tools"], [])
        marked = self.chats.create()
        first, answer = self.say(marked["id"], "TASK:marked How do I undo a change?", guide=True)
        self.assertEqual((first["guide"], answer["tools"]), (True, ["User guide"]))

    def test_a_local_model_gets_it_right_before_the_question(self):
        calls = []

        def ask(ctx, prompt, stem, label="", stop=None, agent=None, chat=None):
            calls.append(chat["messages"])
            return "Done."
        self.chats.engine.provider_cfg["providers"]["fake"]["api"] = "ollama"
        with mock.patch.object(ollama, "ensure_running"), mock.patch.object(ollama, "model_context", return_value=32768), \
                mock.patch.object(ollama, "memory_context", return_value=65536), mock.patch.object(ollama, "can_use_tools", return_value=False), \
                mock.patch("mehteran.nodes.ask_model", side_effect=ask):
            conv = self.chats.create()
            reply = self.say(conv["id"], "How do I undo a change of a file in Mehteran?")[-1]
        self.assertEqual((reply["status"], reply["tools"]), ("ok", ["User guide"]), json.dumps(reply))
        last = calls[0][-1]
        self.assertTrue(last["content"].startswith(guide_help.GIVEN))
        self.assertTrue(last["content"].endswith("How do I undo a change of a file in Mehteran?"))


if __name__ == "__main__":
    unittest.main()
