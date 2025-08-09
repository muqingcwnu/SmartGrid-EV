# syntax=docker/dockerfile:1
FROM node:18-alpine AS build
WORKDIR /app
ARG API_BASE=http://localhost:5000
ENV VUE_APP_API_BASE=${API_BASE}
COPY backend/ev-grid-dashboard/package*.json ./
RUN npm ci
COPY backend/ev-grid-dashboard .
# Ensure Vue CLI picks up production env
RUN echo "VUE_APP_API_BASE=${VUE_APP_API_BASE}" > .env.production
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"] 