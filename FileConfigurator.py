import re
from typing import Protocol


class FileConfigurator(Protocol):
    def configure(self, content: str, replacements: dict) -> str: pass

class YamlConfigurator(FileConfigurator):
    def configure(self, content: str, replacements: dict) -> str:
        for key, value in replacements.items():
            content = content.replace(key, value)
        return content

class DoxyfileConfigurator(FileConfigurator):
    def configure(self, content: str, replacements: dict) -> str:
        for key, value in replacements.items():
            content = re.sub(
                rf'^{key}\s*=.*$',
                f'{key} = "{value}"',
                content,
                flags=re.MULTILINE
            )
        return content