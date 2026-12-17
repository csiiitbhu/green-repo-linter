from greenlint.rules.d4_careless_apt import CarelessAptGet


def make_dockerfile(tmp_path, content):
    (tmp_path / "Dockerfile").write_text(content, encoding="utf-8")
    return tmp_path


def test_flags_missing_no_install_recommends(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*\n"
    )
    findings = CarelessAptGet().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1
    assert findings[0].file == "Dockerfile"
    assert findings[0].line == 2


def test_flags_missing_list_cleanup(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y --no-install-recommends curl\n"
    )
    findings = CarelessAptGet().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1
    assert findings[0].line == 2


def test_flags_cleanup_in_separate_run(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y --no-install-recommends curl\n"
        "RUN rm -rf /var/lib/apt/lists/*\n"
    )
    findings = CarelessAptGet().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1
    assert findings[0].line == 2


def test_passes_good_single_line_apt_get(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*\n"
    )
    assert CarelessAptGet().check(make_dockerfile(tmp_path, content)) == []


def test_passes_good_multiline_apt_get(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && \\\n"
        "    apt-get install -y --no-install-recommends curl && \\\n"
        "    rm -rf /var/lib/apt/lists/*\n"
    )
    assert CarelessAptGet().check(make_dockerfile(tmp_path, content)) == []


def test_ignores_apt_get_update_without_apt_install(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && pip install flask\n"
    )
    assert CarelessAptGet().check(make_dockerfile(tmp_path, content)) == []


def test_ignores_comments(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "# RUN apt-get install -y curl\n"
    )
    assert CarelessAptGet().check(make_dockerfile(tmp_path, content)) == []


def test_does_not_apply_without_dockerfile(tmp_path):
    assert CarelessAptGet().applies(tmp_path) is False