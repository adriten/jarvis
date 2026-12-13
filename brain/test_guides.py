import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from jarvis import guides


class GuideSearch(unittest.TestCase):
    def test_nested_category(self):
        with TemporaryDirectory() as folder, patch.object(guides, "ROOT", Path(folder)):
            base = guides.ROOT / "biblioteca-skills"
            guide = base / "Diseño" / "Vídeo" / "montaje" / "SKILL.md"
            guide.parent.mkdir(parents=True)
            guide.write_text("Referencia")
            outside = guides.ROOT / "other"
            outside.write_text("Privado")
            (base / "SKILL.md").symlink_to(outside)
            self.assertEqual(list(guides.catalog()), [guide])
            self.assertEqual(guides.request("busca skills de diseño video"), "1 coincidencia. montaje.")
            self.assertEqual(guides.request("usa la skill montaje para editar"),
                             ("montaje", "Referencia", "editar"))
