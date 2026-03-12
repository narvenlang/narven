import traceback

class NarvenError(Exception):
    def __init__(self, type_, line_preview, reason, line_num=None, col_num=None, module=None):
        self.type = type_
        self.line_preview = line_preview
        self.reason = reason
        self.line_num = line_num
        self.col_num = col_num
        self.module = module

KEYWORDS = {
    "md": "import",
    "function": "def",
    "println": "print"
}

def translate_line(line):
    for k, v in KEYWORDS.items():
        line = line.replace(k, v)
    return line

def run(code, allow_no_classes=False, filename="<main>", module=None):
    lines = code.split("\n")
    has_class_or_function = False
    translated_lines = []

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("class") or stripped.startswith("function") or stripped.startswith("def"):
            has_class_or_function = True
        try:
            translated_lines.append(translate_line(line))
        except Exception as e:
            col = line.find(stripped) + 1
            raise NarvenError(
                type_="TranslationError",
                line_preview=line,
                reason=str(e),
                line_num=idx + 1,
                col_num=col,
                module=module or filename
            )

    if not has_class_or_function and not allow_no_classes:
        raise NarvenError(
            type_="ExecutionError",
            line_preview=lines[0] if lines else "",
            reason="Narven files must have at least one class or function to execute",
            line_num=1,
            col_num=1,
            module=module or filename
        )

    code_str = "\n".join(translated_lines)
    namespace = {}

    try:
        exec(code_str, namespace)
    except SyntaxError as e:
        # Catch syntax errors explicitly
        raise NarvenError(
            type_="SyntaxError",
            line_preview=e.text.strip() if e.text else "",
            reason=str(e),
            line_num=e.lineno,
            col_num=e.offset,
            module=module or filename
        )
    except Exception as e:
        # Other runtime errors
        tb = traceback.extract_tb(e.__traceback__)
        frame = None
        for f in reversed(tb):
            if f.filename == "<string>":
                frame = f
                break
        if frame:
            line_num = frame.lineno
            line_preview = lines[line_num - 1] if line_num <= len(lines) else ""
            col_num = getattr(e, "offset", 1) if hasattr(e, "offset") else 1
        else:
            line_num = None
            line_preview = ""
            col_num = 1
        raise NarvenError(
            type_="RuntimeError",
            line_preview=line_preview,
            reason=str(e),
            line_num=line_num,
            col_num=col_num,
            module=module or filename
        )