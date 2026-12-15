# Keep esbuild's compiler behavior, but replace its vulnerable embedded Go runtime.
FROM golang:1.27.5-alpine3.24@sha256:73ccbb50bd7aee45389a12248d61e76f144a841429551fd6208201b535b09868 AS esbuild
WORKDIR /build
RUN apk add --no-cache zlib=1.4-r0 busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 \
    ssl_client=1.37.0-r32 libcrypto3=3.5.10-r0 libssl3=3.5.10-r0 \
    && go mod init gridfinity-esbuild \
    && go get github.com/evanw/esbuild@v0.25.12 golang.org/x/sys@v0.44.0 \
    && CGO_ENABLED=0 go build -o /out/esbuild github.com/evanw/esbuild/cmd/esbuild

# ── Build stage ──────────────────────────────────────────────────────────────
FROM node:24.24.0-alpine3.24@sha256:0a86784c21bbebb1d901d01fcfb06659da580c0d7e81a712d93e4fa2fb3a89f0 AS build

RUN apk add --no-cache zlib=1.4-r0 busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 \
    ssl_client=1.37.0-r32 libcrypto3=3.5.10-r0 libssl3=3.5.10-r0

COPY scripts/install-pnpm.mjs /opt/bootstrap/scripts/install-pnpm.mjs
COPY tooling/pnpm-bootstrap.json /opt/bootstrap/tooling/pnpm-bootstrap.json
RUN node /opt/bootstrap/scripts/install-pnpm.mjs /opt/pnpm \
    && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx \
    && rm -rf /opt/yarn-* /usr/local/bin/yarn /usr/local/bin/yarnpkg
ENV PATH="/opt/pnpm:${PATH}"

WORKDIR /docs

COPY docs/package.json docs/pnpm-lock.yaml docs/pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile --store-dir /tmp/pnpm-store \
    && rm -rf /tmp/pnpm-store

COPY --from=esbuild /out/esbuild /tmp/esbuild
RUN install -m 755 /tmp/esbuild "node_modules/@esbuild/linux-$(node -p 'process.arch')/bin/esbuild" \
    && install -m 755 /tmp/esbuild node_modules/esbuild/bin/esbuild \
    && rm /tmp/esbuild \
    && test "$(node_modules/.bin/esbuild --version)" = "0.25.12"

COPY docs/ ./
RUN pnpm exec vitepress build

# ── Serve stage: static files only ───────────────────────────────────────────
FROM nginx:1.30.9-alpine3.24-slim@sha256:2192246648c6f5e77d39051cc572201eca0eb006a4bad0347eeab4768415b682 AS runtime

# Apply fixed OS packages that are newer than the pinned base image.
RUN apk add --no-cache zlib=1.4-r0 busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 \
    ssl_client=1.37.0-r32 libcrypto3=3.5.10-r0 libssl3=3.5.10-r0

COPY docs/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /docs/.vitepress/dist /usr/share/nginx/html

EXPOSE 80
