import subprocess
import sys
from unittest.mock import MagicMock

import pytest

from routly import __version__
from routly.cli import main
from routly.cli import commands


def test_cli_no_command_prints_help(capsys):
    exit_code = main([])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "usage: routly" in captured.out
    assert "create" in captured.out
    assert "runserver" in captured.out


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    captured = capsys.readouterr()
    assert exc_info.value.code == 0
    assert f"Routly {__version__}" in captured.out


def test_cli_secretkey(capsys):
    exit_code = main(["secretkey"])
    captured = capsys.readouterr()
    key = captured.out.strip()

    assert exit_code == 0
    assert len(key) >= 40


def test_cli_create_named_project(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    exit_code = main(["create", "myblog"])
    captured = capsys.readouterr()

    project_dir = tmp_path / "myblog"
    assert exit_code == 0
    assert (project_dir / "main.py").is_file()
    assert (project_dir / "settings.py").is_file()
    assert (project_dir / "templates" / "index.html").is_file()
    assert (project_dir / "static" / "css" / "styles.css").is_file()
    assert (project_dir / ".gitignore").is_file()
    assert "myblog" in (project_dir / "main.py").read_text(encoding="utf-8")
    settings_text = (project_dir / "settings.py").read_text(encoding="utf-8")
    assert "myblog" in settings_text
    assert "MEDIA_URL" in settings_text
    assert "MEDIA_ROOT" in settings_text
    assert "API_PREFIXES" in settings_text
    assert "ERROR_FORMAT" in settings_text
    assert "https://routly.readthedocs.io/" in settings_text
    assert "cd myblog" in captured.out


def test_cli_create_in_current_directory(tmp_path, monkeypatch, capsys):
    app_dir = tmp_path / "dotapp"
    app_dir.mkdir()
    monkeypatch.chdir(app_dir)

    exit_code = main(["create", "."])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert (app_dir / "main.py").is_file()
    assert (app_dir / "settings.py").is_file()
    assert (app_dir / "templates" / "index.html").is_file()
    assert (app_dir / "static" / "css" / "styles.css").is_file()
    assert "dotapp" in (app_dir / "settings.py").read_text(encoding="utf-8")
    assert "cd ." not in captured.out

    second_exit = main(["create", "."])
    second_captured = capsys.readouterr()
    assert second_exit == 1
    assert "already exists" in second_captured.err


def test_cli_create_invalid_and_existing_directory(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["create", "../escape"]) == 1
    assert "Invalid project name" in capsys.readouterr().err

    assert main(["create", "nested/name"]) == 1
    assert "Invalid project name" in capsys.readouterr().err

    (tmp_path / "existing").mkdir()
    assert main(["create", "existing"]) == 1
    assert "already exists" in capsys.readouterr().err


def test_cli_routes_displays_registered_routes(tmp_path, monkeypatch, capsys):
    module_file = tmp_path / "sample_cli_routes_app.py"
    module_file.write_text(
        "from routly import RoutlyApp\n"
        "app = RoutlyApp()\n"
        "@app.get('/ping')\n"
        "def ping(request):\n"
        "    return {'pong': True}\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    try:
        exit_code = main(["routes", "sample_cli_routes_app:app"])
    finally:
        sys.modules.pop("sample_cli_routes_app", None)

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "METHOD" in captured.out
    assert "GET" in captured.out
    assert "/ping" in captured.out
    assert "sample_cli_routes_app.ping" in captured.out


def test_cli_routes_empty_and_invalid_targets(tmp_path, monkeypatch, capsys):
    empty_file = tmp_path / "empty_cli_app.py"
    empty_file.write_text(
        "from routly import RoutlyApp\napp = RoutlyApp()\nno_routes = object()\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    try:
        assert main(["routes", "empty_cli_app:app"]) == 0
        assert "No routes registered." in capsys.readouterr().out

        assert main(["routes", "empty_cli_app:no_routes"]) == 1
        assert "does not expose" in capsys.readouterr().err
    finally:
        sys.modules.pop("empty_cli_app", None)

    assert main(["routes", "invalid_format"]) == 1
    assert "Invalid app target" in capsys.readouterr().err

    assert main(["routes", "missing_module_xyz:app"]) == 1
    assert "Error loading" in capsys.readouterr().err


def test_cli_runserver_invalid_target_returns_error(capsys):
    exit_code = main(["runserver", "missing_module_xyz:app"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error loading" in captured.err


def test_cli_runserver_starts_wsgi_server(tmp_path, monkeypatch, capsys):
    app_file = tmp_path / "sample_cli_server_app.py"
    app_file.write_text(
        "from routly import RoutlyApp\napp = RoutlyApp()\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    fake_server = MagicMock()
    fake_server.__enter__.return_value = fake_server
    fake_make_server = MagicMock(return_value=fake_server)
    monkeypatch.setattr(commands, "make_server", fake_make_server)

    try:
        exit_code = main(
            [
                "runserver",
                "sample_cli_server_app:app",
                "--host",
                "0.0.0.0",
                "--port",
                "9001",
            ]
        )
    finally:
        sys.modules.pop("sample_cli_server_app", None)

    captured = capsys.readouterr()
    assert exit_code == 0
    fake_make_server.assert_called_once()
    call_args = fake_make_server.call_args[0]
    assert call_args[0] == "0.0.0.0"
    assert call_args[1] == 9001
    fake_server.serve_forever.assert_called_once()
    assert "http://0.0.0.0:9001" in captured.out


def test_cli_watched_files_ignores_excluded_dirs(tmp_path):
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("ignored\n", encoding="utf-8")
    templates_dir = tmp_path / "templates"
    templates_dir.mkdir()
    (templates_dir / "index.html").write_text("<h1>Hi</h1>\n", encoding="utf-8")
    venv_dir = tmp_path / ".venv"
    venv_dir.mkdir()
    (venv_dir / "lib.py").write_text("y = 2\n", encoding="utf-8")

    watched = commands._iter_watched_files(tmp_path)

    assert tmp_path / "app.py" in watched
    assert templates_dir / "index.html" in watched
    assert tmp_path / "notes.txt" not in watched
    assert venv_dir / "lib.py" not in watched


def test_cli_created_project_loads_settings_and_renders_template(tmp_path):
    assert commands.cmd_create("webapp", target_dir=tmp_path) == 0

    project_dir = tmp_path / "webapp"
    script = (
        "import sys\n"
        f"sys.path = [p for p in sys.path if p not in ('', {str(project_dir)!r})]\n"
        "from webob import Request\n"
        "from routly.cli.commands import _load_app\n"
        "app = _load_app('main:app')\n"
        "res = Request.blank('/').get_response(app)\n"
        "assert res.status_code == 200\n"
        "assert 'Welcome to webapp!' in res.text\n"
        "assert '/static/css/styles.css' in res.text\n"
        "res_css = Request.blank('/static/css/styles.css').get_response(app)\n"
        "assert res_css.status_code == 200\n"
        "assert '--bg-color' in res_css.text\n"
        "res_health = Request.blank('/api/health').get_response(app)\n"
        "assert res_health.status_code == 200\n"
        "assert res_health.json == {'status': 'ok'}\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=project_dir,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_routly_settings_module_env_discovered_before_and_after_import(tmp_path):
    config_dir = tmp_path / "custom_conf"
    config_dir.mkdir()
    (config_dir / "__init__.py").write_text("", encoding="utf-8")
    (config_dir / "prod.py").write_text(
        "DEBUG = False\n"
        "SECRET_KEY = 'prod-secret-xyz'\n"
        f"TEMPLATES = [{{'DIRS': [{str(tmp_path)!r}]}}]\n",
        encoding="utf-8",
    )
    (tmp_path / "hello.html").write_text("<p>Prod OK</p>", encoding="utf-8")

    script = (
        "import os\n"
        "from webob import Request\n"
        "from routly import RoutlyApp\n"
        "os.environ['ROUTLY_SETTINGS_MODULE'] = 'custom_conf.prod'\n"
        "app = RoutlyApp()\n"
        "@app.get('/')\n"
        "def home(request):\n"
        "    return app.template('hello.html')\n"
        "res = Request.blank('/').get_response(app)\n"
        "assert res.status_code == 200\n"
        "assert '<p>Prod OK</p>' in res.text\n"
        "from routly.conf import settings\n"
        "assert settings.SECRET_KEY == 'prod-secret-xyz'\n"
        "assert settings.DEBUG is False\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_cli_routes_handles_callable_without_dunder_name(tmp_path, monkeypatch, capsys):
    module_file = tmp_path / "callable_routes_app.py"
    module_file.write_text(
        "import functools\n"
        "from routly import RoutlyApp\n"
        "app = RoutlyApp()\n"
        "def base(req, msg):\n"
        "    return msg\n"
        "app.add_route('/partial', functools.partial(base, msg='ok'))\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    try:
        exit_code = main(["routes", "callable_routes_app:app"])
    finally:
        sys.modules.pop("callable_routes_app", None)

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "/partial" in captured.out
    assert "partial" in captured.out


def test_cli_shell_preloads_context_and_runs_lifecycle(tmp_path, monkeypatch, capsys):
    import code as code_mod

    module_file = tmp_path / "sample_shell_app.py"
    module_file.write_text(
        "from routly import RoutlyApp\n"
        "events = []\n"
        "app = RoutlyApp()\n"
        "@app.on_startup\n"
        "def on_start():\n"
        "    events.append('started')\n"
        "@app.on_shutdown\n"
        "def on_stop():\n"
        "    events.append('stopped')\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    captured_calls = {}

    def fake_interact(banner=None, local=None, exitmsg=None):
        captured_calls["banner"] = banner
        captured_calls["local"] = local
        captured_calls["events_during"] = list(sys.modules["sample_shell_app"].events)

    monkeypatch.setattr(code_mod, "interact", fake_interact)

    try:
        exit_code = main(["shell", "sample_shell_app:app"])
        events_after = list(sys.modules["sample_shell_app"].events)
    finally:
        mod = sys.modules.pop("sample_shell_app", None)
        if mod is not None:
            import atexit

            atexit.unregister(mod.app.shutdown)

    assert exit_code == 0
    assert "sample_shell_app:app" in captured_calls["banner"]
    assert {"app", "settings", "Request", "TestClient"} <= set(captured_calls["local"])
    assert captured_calls["events_during"] == ["started"]
    assert events_after == ["started", "stopped"]

    bad_exit = main(["shell", "nonexistent_mod:app"])
    assert bad_exit == 1
    assert "Error loading" in capsys.readouterr().err
