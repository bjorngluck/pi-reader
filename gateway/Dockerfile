FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/gateway

RUN groupadd --gid 10001 gateway \
    && useradd --uid 10001 --gid 10001 --home-dir /data --shell /usr/sbin/nologin --no-create-home gateway \
    && mkdir -p /opt/gateway/gateway /opt/gateway/payload /data /releases /certs \
    && chown 10001:10001 /data /releases

WORKDIR /opt/gateway

COPY gateway/requirements-render.txt /opt/gateway/
RUN pip install --no-cache-dir --root-user-action=ignore --only-binary=:all: -r /opt/gateway/requirements-render.txt

COPY gateway/__init__.py gateway/__main__.py gateway/books.py gateway/cli.py gateway/config.py gateway/jobs.py gateway/library.py gateway/server.py gateway/sign.py gateway/store.py gateway/web.py /opt/gateway/gateway/
COPY renderer/render.py renderer/bookfmt.py /opt/gateway/renderer/
COPY renderer/fonts/DejaVuSerif.ttf renderer/fonts/DejaVuSerif-Bold.ttf /opt/gateway/renderer/fonts/

USER 10001:10001
EXPOSE 10443
ENTRYPOINT ["python", "-m", "gateway"]
CMD ["serve"]
