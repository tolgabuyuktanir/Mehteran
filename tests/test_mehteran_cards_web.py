"""The routes of the user's cards (web.py, card_trial.py) with the fake ComfyUI of test_mehteran_comfyui: what the page gets before a card is
added, the trial that asks before it may cost money, and where a workflow says that a card is missing."""

import json
import sys
import threading
import time
import unittest
import unittest.mock
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_mehteran_comfyui as fake  # noqa: E402
from mehteran_support import workflow  # noqa: E402

from mehteran import card_trial, sharing, web  # noqa: E402
from mehteran.web import App, make_handler  # noqa: E402

FILM = '  - {id: film, type: video.generate, config: {card: "card:film", prompt: A boat}}\n'


class CardsWebTests(fake.ComfyCase):
    def setUp(self):
        super().setUp()
        self.app = App(self.engine())
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), None)
        self.port = self.http.server_address[1]
        self.http.RequestHandlerClass = make_handler(self.app, self.port)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)
        self.addCleanup(self.ended)

    def call(self, method, path, body=None, token=True, host=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=json.dumps(body).encode() if body is not None else None, method=method)
        if token:
            req.add_header("X-Token", self.app.token)
        if host:
            req.add_header("Host", host)
        req.add_header("X-Lang", "en")
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return res.status, res.read(), res.headers
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read(), e.headers

    def json(self, *args, **kwargs):
        status, body, _ = self.call(*args, **kwargs)
        return status, json.loads(body)

    def ok(self, *args, **kwargs):
        status, data = self.json(*args, **kwargs)
        self.assertEqual(status, 200, data)
        return data

    def add(self, name="My model", flow=fake.PICTURE, **changes):
        found = self.ok("POST", "/api/cards/propose", {"url": self.comfy.url, "workflow": flow})
        return self.json("POST", "/api/cards", {"name": name, "url": self.comfy.url, "workflow": flow, "provides": found["provides"],
                                                "inputs": found["inputs"], **changes})

    def ended(self, seconds=20):
        """Waits for the trial; gives its last state."""
        self.comfy.go.set()
        end = time.monotonic() + seconds
        while self.app.trial.running() and time.monotonic() < end:
            time.sleep(0.02)
        self.assertFalse(self.app.trial.running())
        return self.app.trial.info()

    def card(self, card_id):
        return next(entry for entry in self.ok("GET", "/api/cards")["cards"] if entry["id"] == card_id)

    def test_the_routes_want_the_token_and_this_host(self):
        for method, path in (("GET", "/api/cards"), ("POST", "/api/cards"), ("POST", "/api/cards/propose"), ("GET", "/api/cards/trial"),
                             ("POST", "/api/cards/trial/cancel"), ("PUT", "/api/cards/mine"), ("PUT", "/api/cards/mine/on"),
                             ("DELETE", "/api/cards/mine"), ("POST", "/api/cards/mine/trial")):
            body = None if method in ("GET", "DELETE") else {}
            self.assertEqual(self.call(method, path, body, token=False)[0], 403, path)
            self.assertEqual(self.call(method, path, body, host="evil.example:80")[0], 403, path)
        self.assertEqual(self.ok("GET", "/api/cards"), {"cards": [], "trial": {}})
        for wrong in ("Mine", "..%2Fx", "a" * 41):
            self.assertEqual(self.call("DELETE", f"/api/cards/{wrong}")[0], 404, wrong)

    def test_what_the_page_gets_before_a_card_is_added(self):
        found = self.ok("POST", "/api/cards/propose", {"url": self.comfy.url, "workflow": fake.PICTURE})
        self.assertEqual((found["provides"], found["inputs"]["prompt"]), ("image.generate", [["6", "text"]]))
        self.assertEqual(found["places"]["prompt"], [{"node": "6", "input": "text", "title": "Positive", "value": "a girl"}])
        self.assertEqual([(one["node"], one["value"]) for one in found["places"]["texts"]], [("6", "a girl"), ("7", "bad hands"), ("9", "ComfyUI")])
        self.assertEqual({key: found["look"][key] for key in ("version", "runs", "cost", "missing")}, {"version": "0.50.0", "runs": "local", "cost": "free", "missing": []})
        self.assertEqual(self.ok("GET", "/api/cards")["cards"], [])  # nothing is saved

        film = self.ok("POST", "/api/cards/propose", {"url": self.comfy.url, "workflow": fake.VIDEO})
        self.assertEqual((film["provides"], film["places"]["picture"][0]["value"]), ("video.generate", "example.png"))

        self.comfy.server.shutdown()  # ComfyUI is not started: the workflow is read all the same
        self.comfy.server.server_close()
        gone = self.ok("POST", "/api/cards/propose", {"url": self.comfy.url, "workflow": fake.PICTURE})
        self.assertEqual(list(gone["look"]), ["problem"])
        self.assertTrue(gone["places"]["prompt"])

    def test_a_bad_file_and_an_address_that_is_not_this_computer(self):
        def refused(body, path="/api/cards/propose"):
            status, data = self.json("POST", path, body)
            self.assertEqual(status, 400, data)
            return data["error"]
        asked = len(self.comfy.asked)
        for url in ("http://example.com:8188", "http://192.168.1.5:8188", "file:///etc/passwd", "", "http://127.0.0.1:8188@example.com"):
            self.assertEqual(refused({"url": url, "workflow": fake.PICTURE}), web.t("comfy_bad_url"), url)
            self.assertEqual(self.json("POST", "/api/cards", {"name": "X", "url": url, "workflow": fake.PICTURE, "provides": "image.generate",
                                                              "inputs": {"prompt": [["6", "text"]]}})[0], 400, url)
        size = web.t("card_workflow_bad", size=1024)
        for flow in (None, "C:/models/flow.json", ["6"], {"1": {"class_type": "CLIPTextEncode", "inputs": {"text": "x" * web.CARD_WORKFLOW_LIMIT}}}):
            self.assertEqual(refused({"url": self.comfy.url, "workflow": flow}), size)
            self.assertEqual(refused({"name": "X", "url": self.comfy.url, "workflow": flow}, "/api/cards"), size)
        many = {str(n): {"class_type": f"Kind{n}", "inputs": {}} for n in range(web.CARD_NODE_KINDS + 1)}
        self.assertEqual(refused({"url": self.comfy.url, "workflow": {**fake.PICTURE, **many}}), size)
        self.assertEqual(refused({"url": self.comfy.url, "workflow": {"nodes": [], "links": []}}), web.t("comfy_not_api"))  # the file of "Save"
        self.assertEqual((len(self.comfy.asked), self.ok("GET", "/api/cards")["cards"]), (asked, []))

    def test_add_change_switch_and_remove(self):
        status, entry = self.add("  My   Model: Flux/Dev!  ")
        self.assertEqual((status, entry["id"], entry["name"], entry["trust"], entry["on"]), (200, "my-model-flux-dev", "My Model: Flux/Dev!", "unverified", True))
        self.assertNotIn("workflow", entry["connect"])
        self.assertEqual([self.add("My model: flux dev")[1]["id"], self.add("Ünlü")[1]["id"], self.add("модель")[1]["id"], self.add("модель")[1]["id"]],
                         ["my-model-flux-dev-2", "nl", "model", "model-2"])
        self.assertEqual(sorted(path.name for path in (self.home / "configurations" / "cards").iterdir() if path.name.startswith("nl")), ["nl.json", "nl.workflow.json"])
        status, data = self.add("X", inputs={"prompt": [["99", "text"]]})  # the page cannot name an input that the file does not have
        self.assertEqual(status, 400, data)
        self.assertEqual(self.add("X", provides="speech.make")[0], 400)
        self.assertEqual(self.add("")[0], 400)

        changed = self.ok("PUT", "/api/cards/nl", {"name": "Still"})
        self.assertEqual((changed["name"], changed["connect"]["url"], changed["connect"]["inputs"]), ("Still", self.comfy.url, entry["connect"]["inputs"]))
        self.assertEqual(self.json("PUT", "/api/cards/nl", {"url": "http://example.com"})[0], 400)
        self.assertEqual(self.json("PUT", "/api/cards/none", {"name": "x"})[0], 404)
        self.assertEqual(self.ok("PUT", "/api/cards/nl/on", {"on": False})["on"], False)
        self.assertEqual(self.json("PUT", "/api/cards/nl/on", {"on": "no"})[0], 400)
        self.assertEqual(self.ok("PUT", "/api/cards/nl/on", {"on": True})["on"], True)
        self.assertEqual(self.ok("DELETE", "/api/cards/nl"), {"removed": True})
        self.assertNotIn("nl", [one["id"] for one in self.ok("GET", "/api/cards")["cards"]])

    def test_a_broken_card_is_shown_and_can_only_go(self):
        folder = self.files("good")
        (folder / "bad.json").write_text("{", encoding="utf-8")
        found = {one["id"]: one for one in self.ok("GET", "/api/cards")["cards"]}
        self.assertEqual((found["good"]["problem"], found["bad"]["provides"]), (None, ""))
        self.assertTrue(found["bad"]["problem"])
        for method, path, body in (("PUT", "/api/cards/bad", {"name": "x"}), ("POST", "/api/cards/bad/trial", {})):
            status, data = self.json(method, path, body)
            self.assertEqual((status, data["error"]), (400, found["bad"]["problem"]))
        self.assertEqual(self.ok("DELETE", "/api/cards/bad"), {"removed": True})

    def test_a_file_with_any_name_can_be_removed_and_nothing_outside_the_folder(self):
        folder = self.files("mine")
        (folder / "My Model.json").write_text("{", encoding="utf-8")
        outside = self.home / "configurations" / "keep.json"
        outside.write_text("{}", encoding="utf-8")
        self.assertIn("My Model", [entry["id"] for entry in self.ok("GET", "/api/cards")["cards"]])
        for wrong in ("..%2Fkeep", "%2E%2E%2Fkeep", "nobody"):
            self.assertEqual(self.call("DELETE", f"/api/cards/{wrong}")[0], 404, wrong)
        self.assertTrue(outside.exists())
        self.assertEqual(self.ok("DELETE", "/api/cards/My%20Model"), {"removed": True})
        self.assertEqual(sorted(path.name for path in folder.iterdir()), ["mine.json", "mine.workflow.json"])

    def test_a_name_that_windows_keeps_for_a_device_gets_another_id(self):
        status, entry = self.add("Con")
        self.assertEqual((status, entry["id"], entry["name"]), (200, "con-2", "Con"))

    def test_the_size_of_a_workflow_is_counted_as_in_its_file(self):
        flow = json.loads(json.dumps(fake.PICTURE))
        flow["6"]["inputs"]["text"] = "\u753b" * 300_000  # 900 KB in the file, 1800 KB with \\u escapes
        self.ok("POST", "/api/cards/propose", {"url": self.comfy.url, "workflow": flow})

    def test_a_card_stays_as_it_is_during_its_trial_and_a_new_one_has_no_old_error(self):
        self.add("One")
        self.comfy.go.clear()
        self.ok("POST", "/api/cards/one/trial", {})
        change = {"name": "Other", "url": self.comfy.url}
        self.assertEqual(self.json("PUT", "/api/cards/one", change)[0], 409)
        self.ended()
        self.comfy.reject = {"error": {"message": "no", "details": ""}, "node_errors": {}}
        self.ok("POST", "/api/cards/one/trial", {})
        self.assertTrue(self.ended()["error"])
        self.ok("PUT", "/api/cards/one", change)
        self.assertEqual(self.ok("GET", "/api/cards")["trial"], {})

    def test_a_free_local_card_is_tried_without_a_question(self):
        self.add("Mine")
        self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {}), {"started": True})
        state = self.ended()
        self.assertEqual((state["id"], state["name"], state["done"], state["error"], state["cancelled"]), ("mine", "Mine", True, None, False))
        entry = self.card("mine")
        self.assertEqual((entry["trust"], entry["runs"], entry["cost"]), ("verified", "local", "free"))
        self.assertTrue(entry["verified"])
        self.assertEqual(self.ok("GET", "/api/cards/trial")["running"], False)

    def test_a_trial_that_may_cost_starts_only_after_a_yes_to_exactly_that(self):
        self.add("Mine")
        self.comfy.module["KSampler"] = "comfy_api_nodes.nodes_x"
        with unittest.mock.patch.object(card_trial.sockets, "verify", wraps=card_trial.sockets.verify) as verify:
            for body in ({}, {"allow": True}, {"allow": "local"}, {"allow": "unknown"}, {"allow": ["cloud"]}):
                asked = self.ok("POST", "/api/cards/mine/trial", body)
                self.assertEqual((asked["started"], asked["ask"]["runs"], asked["ask"]["cloud"]), (False, "cloud", ["KSampler"]), body)
            self.assertEqual((verify.call_count, self.comfy.sent, self.ok("GET", "/api/cards/trial")), (0, [], {}))
            self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {"allow": "cloud"}), {"started": True})
            self.assertEqual((self.ended()["error"], verify.call_args.args[4]), (None, True))
        entry = self.card("mine")
        self.assertEqual((entry["trust"], entry["runs"], entry["cost"]), ("verified", "cloud", "paid"))

    def test_a_node_that_nobody_knows_asks_too_and_a_free_card_never_gets_the_yes(self):
        self.add("Mine")
        self.comfy.module["KSampler"] = "custom_nodes.some_pack"
        asked = self.ok("POST", "/api/cards/mine/trial", {})
        self.assertEqual((asked["started"], asked["ask"]["runs"], asked["ask"]["unknown"]), (False, "unknown", ["KSampler"]))
        self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {"allow": "cloud"})["started"], False)  # the yes was to another state
        self.comfy.module.clear()
        with unittest.mock.patch.object(card_trial.sockets, "verify", wraps=card_trial.sockets.verify) as verify:
            self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {"allow": "cloud"}), {"started": True})
            self.ended()
            self.assertIs(verify.call_args.args[4], False)

    def test_one_trial_at_a_time_and_a_stop(self):
        self.add("Mine")
        self.add("Other")
        self.comfy.go.clear()
        self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {}), {"started": True})
        status, data = self.json("POST", "/api/cards/other/trial", {})
        self.assertEqual((status, data["error"]), (400, web.t("card_trial_running", name="Mine")))
        status, data = self.json("DELETE", "/api/cards/mine")
        self.assertEqual((status, data["error"]), (409, web.t("card_trial_running", name="Mine")))
        self.assertEqual(self.json("POST", "/api/restart", {})[0], 409)
        self.assertEqual(self.ok("GET", "/api/cards")["trial"]["running"], True)
        end = time.monotonic() + 10
        while not self.app.trial.info()["lines"] and time.monotonic() < end:
            time.sleep(0.02)
        self.assertEqual((len(self.comfy.sent), self.ok("GET", "/api/cards/trial")["lines"][0]), (1, web.t("comfy_working", name="Mine")))
        self.assertEqual(self.ok("POST", "/api/cards/trial/cancel", {}), {"cancelled": True})
        end = time.monotonic() + 10
        while self.app.trial.running() and time.monotonic() < end:
            time.sleep(0.02)
        state = self.ok("GET", "/api/cards/trial")
        self.assertEqual((state["running"], state["done"], state["cancelled"], state["error"]), (False, True, True, None))
        self.assertEqual(self.card("mine")["trust"], "unverified")
        self.assertEqual(self.ok("POST", "/api/cards/trial/cancel", {}), {"cancelled": False})
        self.assertEqual(self.ok("DELETE", "/api/cards/mine"), {"removed": True})

    def test_a_trial_that_cannot_start_or_fails_says_why(self):
        self.add("Mine")
        self.comfy.module["KSampler"] = ""
        status, data = self.json("POST", "/api/cards/mine/trial", {})
        self.assertEqual((status, data["error"]), (400, web.t("comfy_nodes_missing", name="Mine", nodes="KSampler")))
        self.comfy.module.clear()
        self.comfy.status = {"status_str": "error", "completed": False, "messages": []}
        self.assertEqual(self.ok("POST", "/api/cards/mine/trial", {}), {"started": True})
        state = self.ended()
        self.assertTrue(state["error"])
        self.assertEqual((state["cancelled"], self.card("mine")["trust"]), (False, "unverified"))
        self.comfy.server.shutdown()
        self.comfy.server.server_close()
        self.assertEqual(self.json("POST", "/api/cards/mine/trial", {})[0], 400)  # nothing answers at the card's address
        self.assertEqual(self.json("POST", "/api/cards/none/trial", {})[0], 404)

    def test_a_workflow_says_which_card_is_missing(self):
        text = workflow(FILM, [])
        data = self.ok("POST", "/api/templates/import", {"yaml": text})
        found = self.ok("POST", "/api/needs", {"template": data["ref"]})["cards"]
        self.assertEqual(found, [{"step": "film", "problem": web.t("card_missing", name="film")}])
        self.assertEqual(sharing.preview(text, self.home, self.app.engine.provider_cfg)["cards"], [web.t("card_missing", name="film")])
        self.files("film", fake.VIDEO)
        self.assertEqual(self.ok("POST", "/api/needs", {"template": data["ref"]})["cards"], [])
        self.assertEqual(sharing.preview(text, self.home, self.app.engine.provider_cfg)["cards"], [])

    def test_the_editor_knows_which_fields_list_cards(self):
        types = self.ok("GET", "/api/node-types")
        marked = {(kind, name): spec["cards"] for one in types for spec in one["config"] if spec.get("cards") for kind, name in [(one["type"], spec["name"])]}
        self.assertEqual(marked, {("image.generate", "source"): "image.generate", ("video.generate", "card"): "video.generate"})

    def test_webm_is_played_and_mov_is_a_download(self):
        self.files("film", fake.VIDEO)
        self.files("still")
        still = '  - {id: pic, type: image.generate, config: {source: "card:still", prompt: A boat}}\n'
        self.comfy.files["ComfyUI_00001_.mp4"] = fake.WEBM
        engine = self.app.engine
        run_id = engine.start(workflow(still + FILM, [("pic", "film")]))
        engine.wait(run_id, 30)
        node = engine.get(run_id)["nodes"]["film"]
        self.assertEqual(node["status"], "succeeded", node.get("error"))
        rel = node["outputs"]["video"]
        self.assertTrue(rel.endswith(".webm"), rel)
        status, body, headers = self.call("GET", f"/api/runs/{run_id}/files/{rel}")
        self.assertEqual((status, headers["Content-Type"].partition(";")[0], headers["Accept-Ranges"], body), (200, "video/webm", "bytes", fake.WEBM))
        path = engine.run_dir(run_id) / rel
        path.write_bytes(b"<html>" + fake.WEBM)  # not what its name says
        self.assertIn("attachment", self.call("GET", f"/api/runs/{run_id}/files/{rel}")[2]["Content-Disposition"])
        path.with_suffix(".mov").write_bytes(b"\x00\x00\x00\x14ftypqt  " + b"\x00" * 32)
        status, _, headers = self.call("GET", f"/api/runs/{run_id}/files/{rel[:-5]}.mov")
        self.assertEqual((status, headers["Content-Type"].partition(";")[0]), (200, "application/octet-stream"))
        self.assertIn("attachment", headers["Content-Disposition"])


class PlacesTests(unittest.TestCase):
    def test_long_values_and_many_texts_are_cut(self):
        flow = {str(n): {"class_type": "CLIPTextEncode", "inputs": {"text": "word " * 200}} for n in range(60)}
        found = card_trial.places(flow, {"prompt": [["7", "text"]]})
        self.assertEqual((len(found["texts"]), found["texts"][0]["node"], len(found["texts"][0]["value"])), (card_trial.TEXT_CHOICES, "7", card_trial.VALUE_CHARS))
        self.assertEqual(found["prompt"][0]["title"], "CLIPTextEncode")


if __name__ == "__main__":
    unittest.main()
