import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from svgforge.build import shown


class ShownPathTest(unittest.TestCase):
    def test_a_path_outside_the_current_folder_does_not_name_the_home_folder(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp, "USERPROFILE": tmp}):
            self.assertEqual(shown(f"{tmp}/proj/figures"), "~/proj/figures")

    def test_a_link_or_a_step_up_from_outside_does_not_name_the_home_folder(self):
        self.addCleanup(os.chdir, os.getcwd())
        with tempfile.TemporaryDirectory() as tmp:
            home, disk = Path(tmp, "ann"), Path(tmp, "disk")
            (home / "proj").mkdir(parents=True)
            disk.mkdir()
            (home / "link").symlink_to(disk)
            with mock.patch.dict(os.environ, {"HOME": str(home), "USERPROFILE": str(home)}):
                for here, path, want in ((home, f"{home}/link/figures", "~/link/figures"),
                                         (tmp, "ann/figures", "~/figures"),
                                         (disk, "../ann/figures", "~/figures"),
                                         (home / "proj", "../figures", "../figures")):
                    os.chdir(here)
                    with self.subTest(path=path):
                        self.assertEqual(shown(path), want)

    def test_a_space_in_a_folder_name_is_quoted(self):
        self.assertEqual(shown("my figures"), "'my figures'")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp, "USERPROFILE": tmp}):
            self.assertEqual(shown(f"{tmp}/my figures"), "~/'my figures'")

    def test_other_paths_stay_as_they_were(self):
        self.assertEqual(shown(os.path.join(os.getcwd(), "figures")), "figures")
        self.assertEqual(shown("../elsewhere/figures"), "../elsewhere/figures")


if __name__ == "__main__":
    unittest.main()
