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

WORKDIR /app

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile --store-dir /tmp/pnpm-store \
    && rm -rf /tmp/pnpm-store

COPY . .
RUN pnpm run build

# ── Serve stage: static files only, no Node runtime ─────────────────────────
FROM nginx:1.30.9-alpine3.24-slim@sha256:2192246648c6f5e77d39051cc572201eca0eb006a4bad0347eeab4768415b682 AS runtime

# Apply fixed OS packages that are newer than the pinned base image.
RUN apk add --no-cache zlib=1.4-r0 busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 \
    ssl_client=1.37.0-r32 libcrypto3=3.5.10-r0 libssl3=3.5.10-r0

COPY deploy/nginx-app.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
# Evicts stale dev-server service workers from clients (see file header)
COPY deploy/dev-sw-killswitch.js /usr/share/nginx/html/dev-sw.js

EXPOSE 80
