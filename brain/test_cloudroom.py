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
