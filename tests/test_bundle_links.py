"""Check the links in the downloadable bundle."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROJECT = """<Project>
  <Target Name="Restore" />
  <Target Name="Publish">
    <MakeDir Directories="$(PublishDir)" />
    <Copy SourceFiles="$(MSBuildToolsPath)/MSBuild.dll"
          DestinationFiles="$(PublishDir)/Alarm.exe" />
    <WriteLinesToFile File="$(PublishDir)/Alarm.dll" Lines="fixture" />
  </Target>
</Project>
"""


class BundleLinks(unittest.TestCase):
    """Exercise the assembler with tiny publish targets."""

    def test_generated_documents(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            shutil.copy(ROOT / "global.json", repo)
            script = shutil.copy(ROOT / "scripts/AssembleBundle.cs", repo)
            for name in ("Alarm.Presentation", "Alarm.Launcher"):
                project = repo / "src" / name / f"{name}.csproj"
                project.parent.mkdir(parents=True)
                project.write_text(PROJECT, encoding="utf-8")

            dotnet = shutil.which("dotnet")
            if dotnet is None:
                self.fail("The .NET SDK is required to assemble a test bundle.")
            subprocess.run(
                [dotnet, "run", "--file", script],
                cwd=repo,
                check=True,
                capture_output=True,
                timeout=120,
            )
            bundle = repo / "publish/dist/Alarm"
            links = {}
            for name in ("README.txt", "BUILDINFO.txt"):
                body = (bundle / name).read_text(encoding="utf-8-sig")
                links[name] = [
                    s for s in body.splitlines() if s.startswith("https://github.com/")
                ]
            expected = "https://github.com/34dipity/windows-loud-alarm"
            self.assertEqual(
                links, {"README.txt": [expected], "BUILDINFO.txt": [expected]}
            )
