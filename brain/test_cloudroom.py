import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, patch

from jarvis import cloudroom
from jarvis.core import Assistant


class BridgeTests(unittest.IsolatedAsyncioTestCase):
    def test_explicit_intent(self):
        for phrase in ("Hey Jarvis, pregúntale a Chat GPT: ¿Qué es un bit?",
                       "Pregunta a ChatGPT ¿Qué es un bit?", "Cloudroom, ¿Qué es un bit?",
                       "/codex ¿Qué es un bit?"):
            self.assertEqual(cloudroom.question(phrase), "¿Qué es un bit?")
        for phrase in ("abre Cloudroom", "¿Qué es ChatGPT?", "qué hora es", "codexyz"):
            self.assertIsNone(cloudroom.question(phrase))

    async def test_confirmation(self):
        a = Assistant.__new__(Assistant)
        a.cfg = Mock()
        a._pending_confirm = None
        a.broadcast = Mock()
        a.set_state = Mock()
        a._quick_reply = AsyncMock()
        with patch.object(cloudroom, "ask", AsyncMock()) as ask:
            for approve in (False, True):
                task = asyncio.create_task(a._ask_cloudroom("consulta", False))
                await asyncio.sleep(0)
                key = a._pending_confirm["id"]
                self.assertFalse(a.resolve_confirmation_from_ui("other", True))
                await a.handle_input("sí")
                ask.assert_not_awaited()
                a.resolve_confirmation_from_ui(key, approve)
                await task
                self.assertIsNone(a._pending_confirm)
                self.assertEqual(ask.await_count, int(approve))

    async def test_reply_identity(self):
        with patch.object(cloudroom, "cli", AsyncMock()) as cli, patch.object(
                cloudroom.secrets, "token_hex", return_value="abc"):
            for output in ["respuesta ajena", "JARVIS-abc Correcto"]:
                cli.side_effect = [
                    {"thread":{"id":"t","providerId":"codex"},"environment":{"hostId":"h"}},
                    {}, {"matched":True}, {"output":output}]
                answer = await cloudroom.ask("t","h","consulta")
                self.assertEqual(answer=="Correcto",output.startswith("JARVIS-abc"))
                self.assertNotIn("ajena",answer)
                sent = cli.await_args_list[-3]
                self.assertEqual(sent.args[:2],("tell","t"))
                self.assertTrue(sent.kwargs["message"].endswith("consulta"))

    async def test_moved_thread(self):
        with patch.object(cloudroom,"cli",AsyncMock(return_value={
                "thread":{"id":"t","providerId":"codex"},"environment":{"hostId":"other"}})) as cli:
            self.assertIn("No envié",await cloudroom.ask("t","h","consulta"))
            cli.assert_awaited_once_with("show","t")


class FallbackTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        from jarvis.llm import ChatChunk
        self.chunk = ChatChunk
        a = self.a = Assistant.__new__(Assistant)
        a.cfg = Mock()
        settings = {"cloudroom.thread": "t", "cloudroom.host": "h",
                    "cloudroom.stall_seconds": 0.1}
        a.cfg.get.side_effect = settings.get
        a._pending_confirm = a._turn_task = None
        a._last_turn_at = 0
        a._failed_calls = set()
        a._blocked_tools = set()
        a._system_prompt = "private"
        a.messages = [{"role": "user", "content": "private"}]
        a._frontmost_app = a._fresh_knowledge = a._rephrase_of_last = lambda *args: None
        a.memory, a.speaker, a.llm, a.learning = Mock(), Mock(), Mock(), Mock()
        a.scheduler, a.jobs = Mock(), Mock()
        a.learning.note_preference = AsyncMock()
        a.learning.detect_correction.return_value = a.learning.find_skill.return_value = None
        a._fast_path = AsyncMock(return_value=None)
        a.set_state = lambda state, *args: setattr(a, "state", state)
        a._schedule_followup = Mock()
        a.broadcast = Mock()
        a.earcons = Mock()
        a._current_text = ""
        a.clients = set()

    async def test_failures_offer_only_original_question(self):
        for case in ("error", "empty", "cut", "timeout"):
            async def stream(*args):
                if case == "timeout":
                    await asyncio.Event().wait()
                elif case == "error":
                    yield self.chunk("error", text="offline")
                elif case == "cut":
                    yield self.chunk("text", text="respuesta parcial")
                else:
                    yield self.chunk("done")

            self.a.llm.chat_stream = stream
            prompt = asyncio.Event()
            self.a.broadcast.side_effect = lambda e: prompt.set() if e["type"]=="confirm_request" else None
            with patch.object(cloudroom, "ask", AsyncMock(return_value="Respuesta")) as ask:
                task = asyncio.create_task(self.a.handle_input("¿Qué es el sol?", source="voice", speak=False))
                await asyncio.wait_for(prompt.wait(), 2)
                ask.assert_not_awaited()
                self.a.resolve_confirmation_from_ui(self.a._pending_confirm["id"], True)
                self.assertEqual(await task, "Respuesta")
                ask.assert_awaited_once_with("t", "h", "¿Qué es el sol?")

    async def test_success_and_stop_stay_local(self):
        async def stream(*args):
            yield self.chunk("text", text="Respuesta local")
            yield self.chunk("done")
        a = self.a
        a.llm.chat_stream = stream
        a._ask_cloudroom = AsyncMock()
        self.assertEqual(await a.handle_input("¿Hola?", "ui", False), "Respuesta local")
        async def cancelled(*args):
            raise asyncio.CancelledError
            yield
        a.llm.chat_stream = cancelled
        self.assertEqual(await a.handle_input("¿Hola?", "ui", False), "")
        a._ask_cloudroom.assert_not_awaited()
