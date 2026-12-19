FROM node:22-alpine AS frontend
WORKDIR /app
RUN corepack enable
COPY package.json pnpm-lock.yaml* ./
RUN pnpm install --frozen-lockfile
COPY index.html vite.config.ts tsconfig.json tsconfig.app.json tsconfig.node.json ./
COPY src ./src
COPY public ./public
RUN pnpm build

FROM python:3.12-slim AS app
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY data ./data
COPY --from=frontend /app/dist ./dist
ENV PORT=3000
ENV DATABASE_URL=/var/data/roadsense.db
EXPOSE 3000
CMD ["sh", "-c", "uvicorn backend.app.production:app --host 0.0.0.0 --port ${PORT:-3000}"]
