# ── Build stage ────────────────────────────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /app

# Dependencies
COPY package.json package-lock.json* ./
RUN npm ci --legacy-peer-deps

# Build args
ARG VITE_API_URL=http://localhost:8000/api/v1
ENV VITE_API_URL=$VITE_API_URL

# Source
COPY . .
RUN npm run build

# ── Production stage ────────────────────────────────────────────────────────
FROM nginx:alpine AS production

# Nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Built files
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
