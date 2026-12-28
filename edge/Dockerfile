FROM node:22-alpine AS build
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY web/ ./
ARG SITE_ORIGIN
ENV NEXT_PUBLIC_SITE_URL=$SITE_ORIGIN NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM caddy:2-alpine
COPY edge/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /web/out /srv
