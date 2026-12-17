from greenlint.rules.d2_no_multistage import NoMultiStageBuild


def make_dockerfile(tmp_path, content):
    (tmp_path / "Dockerfile").write_text(content, encoding="utf-8")
    return tmp_path


def test_flags_single_stage_with_gcc(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y gcc\n"
    )
    findings = NoMultiStageBuild().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1
    assert findings[0].file == "Dockerfile"
    assert findings[0].line == 2


def test_flags_single_stage_with_npm_build(tmp_path):
    content = (
        "FROM node:20-slim\n"
        "RUN npm install\n"
        "RUN npm run build\n"
    )
    findings = NoMultiStageBuild().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1
    assert findings[0].line == 3


def test_flags_single_stage_with_mvn_package(tmp_path):
    content = "FROM maven:3.9-eclipse-temurin-17\nRUN mvn package\n"
    findings = NoMultiStageBuild().check(make_dockerfile(tmp_path, content))
    assert len(findings) == 1


def test_passes_multistage_build(tmp_path):
    content = (
        "FROM node:20-slim AS builder\n"
        "RUN npm run build\n"
        "FROM nginx:alpine\n"
        "COPY --from=builder /app/dist /usr/share/nginx/html\n"
    )
    assert NoMultiStageBuild().check(make_dockerfile(tmp_path, content)) == []


def test_passes_single_stage_without_build_tools(tmp_path):
    content = (
        "FROM python:3.12-slim\n"
        "COPY app.py .\n"
        "CMD [\"python\", \"app.py\"]\n"
    )
    assert NoMultiStageBuild().check(make_dockerfile(tmp_path, content)) == []


def test_ignores_commented_out_build_commands(tmp_path):
    content = (
        "FROM node:20-slim\n"
        "# RUN npm run build\n"
        "CMD [\"node\", \"server.js\"]\n"
    )
    assert NoMultiStageBuild().check(make_dockerfile(tmp_path, content)) == []


def test_does_not_apply_without_dockerfile(tmp_path):
    assert NoMultiStageBuild().applies(tmp_path) is False