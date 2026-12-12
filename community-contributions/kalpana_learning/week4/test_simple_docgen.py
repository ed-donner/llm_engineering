import ast
import pytest
import simple_docgen as app


def test_empty_input():
    result, status = app.add_docs("   ", "Google", "openai/gpt-4o-mini")
    assert result == ""
    assert status == "Paste Python code first."


def test_adds_docs_and_keeps_existing(monkeypatch):
    monkeypatch.setattr(app, "ask_ai", lambda snippet, style, model: f"{style} summary.")

    code = (
        "def already():\n"
        '    """Keep me."""\n'
        "    return 1\n\n"
        "class Greeter:\n"
        "    def hi(self, name):\n"
        "        return f'hi {name}'\n"
    )

    result, status = app.add_docs(code, "Google", "openai/gpt-4o-mini")

    assert status == "Added 2 docstring(s)."
    assert app.strip_docs(code) == app.strip_docs(result)

    tree = ast.parse(result)
    fn_already = tree.body[0]
    cls_greeter = tree.body[1]
    fn_hi = cls_greeter.body[1]  # body[0] is the new class docstring

    assert ast.get_docstring(fn_already) == "Keep me."
    assert ast.get_docstring(cls_greeter) == "Google summary."
    assert ast.get_docstring(fn_hi) == "Google summary."


def test_multiline_docstring_indentation(monkeypatch):
    monkeypatch.setattr(app, "ask_ai", lambda *_: "Line one.\nLine two.")

    code = "def add(a, b):\n    return a + b\n"
    result, status = app.add_docs(code, "NumPy", "openai/gpt-4o-mini")

    assert status == "Added 1 docstring(s)."
    tree = ast.parse(result)
    assert ast.get_docstring(tree.body[0]) == "Line one.\nLine two."


def test_stops_if_ast_changes(monkeypatch):
    monkeypatch.setattr(app, "ask_ai", lambda *_: "Summary.")
    # Force strip_docs to disagree on the second call
    calls = iter(["before_tree", "different_tree"])
    monkeypatch.setattr(app, "strip_docs", lambda _: next(calls))

    code = "def f():\n    return 42\n"
    result, status = app.add_docs(code, "Google", "openai/gpt-4o-mini")

    assert result == code
    assert status == "Stopped: code changed by mistake."


def test_bad_syntax_raises():
    with pytest.raises(SyntaxError):
        app.add_docs("def broken(:\n    pass", "Google", "openai/gpt-4o-mini")
