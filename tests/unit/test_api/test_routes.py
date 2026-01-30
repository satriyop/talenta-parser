"""Tests for API routes using httpx AsyncClient."""


import pytest
from httpx import ASGITransport, AsyncClient

from talenta_parser.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


class TestHealthEndpoint:
    @pytest.mark.asyncio
    async def test_health(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data


class TestSyncParse:
    @pytest.mark.asyncio
    async def test_parse_pdf(self, client, simple_resume_bytes: bytes):
        response = await client.post(
            "/api/v1/parse",
            files={"file": ("resume.pdf", simple_resume_bytes, "application/pdf")},
        )
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert data["result"]["resume"]["contact"]["name"] == "John Doe"

    @pytest.mark.asyncio
    async def test_parse_rejects_non_pdf(self, client):
        response = await client.post(
            "/api/v1/parse",
            files={"file": ("resume.txt", b"not a pdf", "text/plain")},
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_parse_rejects_empty(self, client):
        response = await client.post(
            "/api/v1/parse",
            files={"file": ("resume.pdf", b"", "application/pdf")},
        )
        assert response.status_code == 400


class TestAsyncParse:
    @pytest.mark.asyncio
    async def test_create_async_job(self, client, simple_resume_bytes: bytes):
        response = await client.post(
            "/api/v1/parse/async",
            files={"file": ("resume.pdf", simple_resume_bytes, "application/pdf")},
        )
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] in ("pending", "processing")

    @pytest.mark.asyncio
    async def test_job_status_not_found(self, client):
        response = await client.get("/api/v1/parse/nonexistent/status")
        assert response.status_code == 404


class TestJobResult:
    @pytest.mark.asyncio
    async def test_result_not_found(self, client):
        response = await client.get("/api/v1/parse/nonexistent/result")
        assert response.status_code == 404
