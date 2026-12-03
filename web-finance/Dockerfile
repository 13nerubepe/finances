# 1. Compilation de l'interface Angular
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
# En ligne, l'interface et l'API sont servies par le même domaine : l'API est sous /api.
RUN sed -i "s#apiUrl: '[^']*'#apiUrl: '/api'#" src/environments/environment.ts \
    && grep -q "apiUrl: '/api'" src/environments/environment.ts \
    && npx ng build --configuration production

# 2. Serveur web Caddy (HTTPS automatique) avec l'interface compilée
FROM caddy:2-alpine
COPY --from=build /app/dist/sakai-ng/browser /srv/web
